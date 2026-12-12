"""
MessageBus - Redis Streams-based Message Bus with Consumer Groups

Provides reliable, ordered message delivery between agents with:
- Consumer groups for load balancing and fault tolerance
- Message acknowledgment and retry logic
- Dead letter queue for failed messages
- Correlation ID propagation
- Structured logging integration
"""

import asyncio
import json
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Callable, Optional
from enum import Enum

import redis.asyncio as redis
from redis.asyncio import Redis

from app.agents.correlation import CorrelationContext, get_correlation_id, set_correlation_id
from app.core.logging import get_logger

logger = get_logger("agents.message_bus")


class MessagePriority(Enum):
    """Message priority levels."""
    LOW = 0
    NORMAL = 50
    HIGH = 100
    CRITICAL = 200


@dataclass
class StreamConfig:
    """Configuration for a Redis Stream."""
    name: str
    consumer_group: str
    consumer_name: str
    max_length: int = 10000
    block_ms: int = 5000
    claim_min_idle_ms: int = 30000


@dataclass
class Message:
    """Structured message for agent communication."""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    type: str = ""
    payload: dict[str, Any] = field(default_factory=dict)
    correlation_context: Optional[CorrelationContext] = None
    priority: MessagePriority = MessagePriority.NORMAL
    timestamp: datetime = field(default_factory=datetime.utcnow)
    source_agent: Optional[str] = None
    target_agent: Optional[str] = None
    reply_to: Optional[str] = None
    ttl_seconds: int = 3600
    retry_count: int = 0
    max_retries: int = 3

    def to_stream_entry(self) -> dict[str, str]:
        """Convert to Redis stream entry format."""
        entry = {
            "id": self.id,
            "type": self.type,
            "payload": json.dumps(self.payload),
            "priority": str(self.priority.value),
            "timestamp": self.timestamp.isoformat(),
            "source_agent": self.source_agent or "",
            "target_agent": self.target_agent or "",
            "reply_to": self.reply_to or "",
            "ttl_seconds": str(self.ttl_seconds),
            "retry_count": str(self.retry_count),
            "max_retries": str(self.max_retries),
        }
        if self.correlation_context:
            entry["correlation_context"] = json.dumps(self.correlation_context.to_dict())
        return entry

    @classmethod
    def from_stream_entry(cls, entry_id: str, data: dict[str, str]) -> "Message":
        """Create Message from Redis stream entry."""
        correlation_context = None
        if "correlation_context" in data:
            correlation_context = CorrelationContext.from_dict(json.loads(data["correlation_context"]))

        return cls(
            id=entry_id,
            type=data.get("type", ""),
            payload=json.loads(data.get("payload", "{}")),
            correlation_context=correlation_context,
            priority=MessagePriority(int(data.get("priority", "50"))),
            timestamp=datetime.fromisoformat(data.get("timestamp", datetime.utcnow().isoformat())),
            source_agent=data.get("source_agent") or None,
            target_agent=data.get("target_agent") or None,
            reply_to=data.get("reply_to") or None,
            ttl_seconds=int(data.get("ttl_seconds", "3600")),
            retry_count=int(data.get("retry_count", "0")),
            max_retries=int(data.get("max_retries", "3")),
        )


class MessageBus:
    """
    Redis Streams-based message bus for agent communication.

    Features:
    - Consumer groups for horizontal scaling
    - Automatic message acknowledgment
    - Retry with exponential backoff
    - Dead letter queue for failed messages
    - Priority-based message ordering
    - Correlation ID propagation
    """

    def __init__(
        self,
        redis_client: Redis,
        default_stream: str = "agents:messages",
        default_consumer_group: str = "agents",
        consumer_name: Optional[str] = None,
    ):
        self.redis = redis_client
        self.default_stream = default_stream
        self.default_consumer_group = default_consumer_group
        self.consumer_name = consumer_name or f"consumer-{uuid.uuid4().hex[:8]}"
        self._handlers: dict[str, Callable[[Message], Any]] = {}
        self._running = False
        self._consumer_task: Optional[asyncio.Task] = None
        self._stream_configs: dict[str, StreamConfig] = {}
        self._dlq_stream = f"{default_stream}:dlq"

    async def initialize(self) -> None:
        """Initialize consumer groups for all registered streams."""
        for stream_name, config in self._stream_configs.items():
            await self._ensure_consumer_group(stream_name, config)
        # Also ensure default stream
        if self.default_stream not in self._stream_configs:
            await self._ensure_consumer_group(
                self.default_stream,
                StreamConfig(
                    name=self.default_stream,
                    consumer_group=self.default_consumer_group,
                    consumer_name=self.consumer_name,
                ),
            )
        logger.info("MessageBus initialized", consumer_name=self.consumer_name)

    async def _ensure_consumer_group(self, stream_name: str, config: StreamConfig) -> None:
        """Ensure consumer group exists for stream."""
        try:
            await self.redis.xgroup_create(
                stream_name,
                config.consumer_group,
                id="0",
                mkstream=True,
            )
            logger.info("Created consumer group", stream=stream_name, group=config.consumer_group)
        except redis.ResponseError as e:
            if "BUSYGROUP" not in str(e):
                raise
            logger.debug("Consumer group already exists", stream=stream_name, group=config.consumer_group)

    def register_stream(self, config: StreamConfig) -> None:
        """Register a stream configuration."""
        self._stream_configs[config.name] = config

    def register_handler(self, message_type: str, handler: Callable[[Message], Any]) -> None:
        """Register a handler for a message type."""
        self._handlers[message_type] = handler
        logger.debug("Registered handler", message_type=message_type)

    async def publish(
        self,
        message: Message,
        stream: Optional[str] = None,
    ) -> str:
        """
        Publish a message to a stream.

        Args:
            message: Message to publish
            stream: Target stream (uses default if None)

        Returns:
            Message ID assigned by Redis
        """
        target_stream = stream or self.default_stream

        # Inject correlation context if not set
        if message.correlation_context is None:
            correlation_id = get_correlation_id()
            agent_id = message.source_agent
            if correlation_id or agent_id:
                message.correlation_context = CorrelationContext(
                    correlation_id=correlation_id or str(uuid.uuid4()),
                    agent_id=agent_id,
                )

        # Set source agent if not set
        if message.source_agent is None:
            message.source_agent = self.consumer_name

        entry_id = await self.redis.xadd(
            target_stream,
            message.to_stream_entry(),
            maxlen=self._stream_configs.get(target_stream, StreamConfig("", "", "")).max_length,
        )

        logger.debug(
            "Message published",
            message_id=entry_id,
            message_type=message.type,
            stream=target_stream,
            correlation_id=message.correlation_context.correlation_id if message.correlation_context else None,
        )
        return entry_id

    async def publish_and_wait(
        self,
        message: Message,
        stream: Optional[str] = None,
        timeout: float = 30.0,
    ) -> Optional[Message]:
        """
        Publish a message and wait for a reply.

        Args:
            message: Message to publish (reply_to will be set)
            stream: Target stream
            timeout: Timeout in seconds

        Returns:
            Reply message or None if timeout
        """
        reply_stream = f"{self.default_stream}:replies:{uuid.uuid4().hex[:8]}"
        message.reply_to = reply_stream

        # Register temporary handler for reply
        reply_future: asyncio.Future = asyncio.get_event_loop().create_future()

        async def reply_handler(msg: Message):
            if not reply_future.done():
                reply_future.set_result(msg)

        self.register_handler(f"reply:{reply_stream}", reply_handler)

        try:
            await self.publish(message, stream)
            reply = await asyncio.wait_for(reply_future, timeout=timeout)
            return reply
        except asyncio.TimeoutError:
            logger.warning("Reply timeout", message_id=message.id, reply_stream=reply_stream)
            return None
        finally:
            self._handlers.pop(f"reply:{reply_stream}", None)

    async def start_consuming(self) -> None:
        """Start consuming messages from all registered streams."""
        if self._running:
            return

        self._running = True
        self._consumer_task = asyncio.create_task(self._consume_loop())
        logger.info("MessageBus started consuming", consumer=self.consumer_name)

    async def stop_consuming(self) -> None:
        """Stop consuming messages."""
        self._running = False
        if self._consumer_task:
            self._consumer_task.cancel()
            try:
                await self._consumer_task
            except asyncio.CancelledError:
                pass
        logger.info("MessageBus stopped consuming", consumer=self.consumer_name)

    async def _consume_loop(self) -> None:
        """Main consumer loop."""
        streams = {config.name: ">" for config in self._stream_configs.values()}
        # Add default stream if not in configs
        if self.default_stream not in streams:
            streams[self.default_stream] = ">"

        while self._running:
            try:
                # Read from all streams with consumer group
                results = await self.redis.xreadgroup(
                    groupname=self.default_consumer_group,
                    consumername=self.consumer_name,
                    streams=streams,
                    count=10,
                    block=self._stream_configs.get(
                        self.default_stream, StreamConfig("", "", "")
                    ).block_ms,
                )

                for stream_name, entries in results:
                    for entry_id, data in entries:
                        await self._process_entry(stream_name, entry_id, data)

            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error("Consumer loop error", error=str(e))
                await asyncio.sleep(1)

    async def _process_entry(self, stream_name: str, entry_id: str, data: dict[str, str]) -> None:
        """Process a single stream entry."""
        message = Message.from_stream_entry(entry_id, data)

        # Set correlation context for this message
        if message.correlation_context:
            with message.correlation_context:
                await self._handle_message(message)
        else:
            await self._handle_message(message)

        # Acknowledge message
        await self.redis.xack(stream_name, self.default_consumer_group, entry_id)

    async def _handle_message(self, message: Message) -> None:
        """Handle a message by calling registered handler."""
        handler = self._handlers.get(message.type)
        if not handler:
            logger.warning("No handler for message type", message_type=message.type, message_id=message.id)
            return

        try:
            logger.debug(
                "Handling message",
                message_id=message.id,
                message_type=message.type,
                correlation_id=message.correlation_context.correlation_id if message.correlation_context else None,
            )
            await handler(message)
        except Exception as e:
            logger.error(
                "Handler error",
                message_id=message.id,
                message_type=message.type,
                error=str(e),
            )
            await self._handle_failure(message, str(e))

    async def _handle_failure(self, message: Message, error: str) -> None:
        """Handle message processing failure with retry logic."""
        message.retry_count += 1

        if message.retry_count >= message.max_retries:
            # Move to dead letter queue
            await self._send_to_dlq(message, error)
        else:
            # Requeue with delay (exponential backoff)
            delay = min(2 ** message.retry_count, 60)  # Max 60 seconds
            logger.info(
                "Message requeued",
                message_id=message.id,
                retry_count=message.retry_count,
                delay_seconds=delay,
            )
            await asyncio.sleep(delay)
            await self.publish(message)

    async def _send_to_dlq(self, message: Message, error: str) -> None:
        """Send failed message to dead letter queue."""
        dlq_entry = message.to_stream_entry()
        dlq_entry["dlq_error"] = error
        dlq_entry["dlq_timestamp"] = datetime.utcnow().isoformat()

        await self.redis.xadd(self._dlq_stream, dlq_entry, maxlen=1000)
        logger.error(
            "Message sent to DLQ",
            message_id=message.id,
            message_type=message.type,
            error=error,
            retry_count=message.retry_count,
        )

    async def claim_stale_messages(self, stream: Optional[str] = None) -> int:
        """Claim stale messages from other consumers."""
        target_stream = stream or self.default_stream
        config = self._stream_configs.get(target_stream)
        if not config:
            return 0

        claimed = await self.redis.xautoclaim(
            target_stream,
            config.consumer_group,
            self.consumer_name,
            min_idle_time=config.claim_min_idle_ms,
            start_id="0",
            count=100,
        )

        count = 0
        for entry_id, data in claimed[1]:
            message = Message.from_stream_entry(entry_id, data)
            await self._handle_message(message)
            await self.redis.xack(target_stream, config.consumer_group, entry_id)
            count += 1

        if count > 0:
            logger.info("Claimed stale messages", stream=target_stream, count=count)
        return count

    async def get_stream_info(self, stream: Optional[str] = None) -> dict[str, Any]:
        """Get stream information."""
        target_stream = stream or self.default_stream
        info = await self.redis.xinfo_stream(target_stream)
        groups = await self.redis.xinfo_groups(target_stream)
        return {
            "stream": target_stream,
            "length": info.get("length", 0),
            "first_entry": info.get("first-entry"),
            "last_entry": info.get("last-entry"),
            "consumer_groups": groups,
        }

    async def get_dlq_messages(self, count: int = 100) -> list[Message]:
        """Get messages from dead letter queue."""
        entries = await self.redis.xrange(self._dlq_stream, count=count)
        return [Message.from_stream_entry(eid, data) for eid, data in entries]

    async def replay_dlq_message(self, message: Message, stream: Optional[str] = None) -> str:
        """Replay a message from DLQ."""
        message.retry_count = 0
        return await self.publish(message, stream)


class AgentMessageBus(MessageBus):
    """
    Extended MessageBus with agent-specific conveniences.
    """

    async def send_task(
        self,
        target_agent: str,
        task_type: str,
        payload: dict[str, Any],
        correlation_context: Optional[CorrelationContext] = None,
        priority: MessagePriority = MessagePriority.NORMAL,
    ) -> str:
        """Send a task to a specific agent."""
        message = Message(
            type=task_type,
            payload=payload,
            target_agent=target_agent,
            correlation_context=correlation_context,
            priority=priority,
        )
        return await self.publish(message)

    async def send_response(
        self,
        original_message: Message,
        response_payload: dict[str, Any],
        response_type: str = "response",
    ) -> str:
        """Send a response to the original message's reply_to stream."""
        if not original_message.reply_to:
            raise ValueError("Original message has no reply_to stream")

        response = Message(
            type=response_type,
            payload=response_payload,
            correlation_context=original_message.correlation_context,
            source_agent=self.consumer_name,
            target_agent=original_message.source_agent,
        )
        return await self.publish(response, stream=original_message.reply_to)

    async def broadcast(
        self,
        message_type: str,
        payload: dict[str, Any],
        correlation_context: Optional[CorrelationContext] = None,
        priority: MessagePriority = MessagePriority.NORMAL,
    ) -> list[str]:
        """Broadcast a message to all agents (fan-out)."""
        # For now, publish to default stream - agents filter by target_agent
        message = Message(
            type=message_type,
            payload=payload,
            correlation_context=correlation_context,
            priority=priority,
        )
        entry_id = await self.publish(message)
        return [entry_id]