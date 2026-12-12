"""
Message Bus with Redis Streams persistence for TrustGuard AI.
Provides real-time agent communication with durable message history.
"""
import asyncio
import json
import time
import uuid
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Optional

import redis.asyncio as redis
from fastapi import WebSocket

from app.core.logging import get_logger, get_correlation_id, set_correlation_id


class MessageType(str, Enum):
    """Message types for inter-agent communication."""
    TASK_START = "task_start"
    TASK_COMPLETE = "task_complete"
    TASK_FAILED = "task_failed"
    TASK_CANCEL = "task_cancel"
    HEARTBEAT = "heartbeat"
    METRIC_UPDATE = "metric_update"
    EVIDENCE_LOG = "evidence_log"
    ATTESTATION_ISSUED = "attestation_issued"
    REDTEAM_RESULT = "redteam_result"
    AGENT_STATUS = "agent_status"
    SKILL_EVENT = "skill_event"
    INVESTIGATION_UPDATE = "investigation_update"
    MARKETING_EVENT = "marketing_event"
    BOARDROOM_EVENT = "boardroom_event"
    SYSTEM_ALERT = "system_alert"


@dataclass
class Message:
    """Message for agent communication."""
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:12])
    type: MessageType = MessageType.HEARTBEAT
    from_agent: str = ""
    to_agent: str = "broadcast"
    payload: dict = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)
    trace_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    correlation_id: str = ""

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "type": self.type.value,
            "from": self.from_agent,
            "to": self.to_agent,
            "payload": self.payload,
            "ts": self.timestamp,
            "trace_id": self.trace_id,
            "correlation_id": self.correlation_id,
        }

    def to_redis_stream(self) -> dict:
        """Convert to Redis Stream entry format."""
        data = self.to_dict()
        # Convert all values to strings for Redis
        return {k: json.dumps(v) if not isinstance(v, str) else v for k, v in data.items()}

    @classmethod
    def from_redis_stream(cls, data: dict) -> "Message":
        """Create Message from Redis Stream entry."""
        return cls(
            id=data.get("id", ""),
            type=MessageType(data.get("type", "heartbeat")),
            from_agent=data.get("from", ""),
            to_agent=data.get("to", "broadcast"),
            payload=json.loads(data.get("payload", "{}")),
            timestamp=float(data.get("ts", time.time())),
            trace_id=data.get("trace_id", ""),
            correlation_id=data.get("correlation_id", ""),
        )


class MessageBus:
    """
    Message bus with Redis Streams persistence and WebSocket broadcasting.

    Features:
    - In-memory message history (deque) for fast access
    - Redis Streams for durable persistence
    - WebSocket connection management
    - Agent subscription model
    - Message filtering and routing
    - Correlation ID propagation
    """

    def __init__(
        self,
        redis_client: redis.Redis,
        stream_key: str = "trustguard:messages",
        max_history: int = 1000,
        stream_max_len: int = 10000,
    ):
        self.redis = redis_client
        self.stream_key = stream_key
        self.stream_max_len = stream_max_len

        # In-memory structures for fast access
        self.subscribers: dict[str, list[Callable]] = {}
        self.history: deque = deque(maxlen=max_history)
        self.ws_connections: list[WebSocket] = []
        self.agent_ws_map: dict[str, list[WebSocket]] = {}  # agent_id -> WebSockets

        # Background tasks
        self._consumer_task: Optional[asyncio.Task] = None
        self._running = False

        # Logger
        self.logger = get_logger("message_bus")

    async def start(self):
        """Start the message bus consumer."""
        if self._running:
            return
        self._running = True
        self._consumer_task = asyncio.create_task(self._consume_stream())

        # Create consumer group if not exists
        try:
            await self.redis.xgroup_create(
                self.stream_key,
                "message_bus_group",
                id="0",
                mkstream=True
            )
        except redis.ResponseError as e:
            if "BUSYGROUP" not in str(e):
                raise

        self.logger.info("Message bus started", extra={"stream_key": self.stream_key})

    async def stop(self):
        """Stop the message bus consumer."""
        self._running = False
        if self._consumer_task:
            self._consumer_task.cancel()
            try:
                await self._consumer_task
            except asyncio.CancelledError:
                pass

        self.logger.info("Message bus stopped")

    async def _consume_stream(self):
        """Consume messages from Redis Stream and dispatch to subscribers."""
        while self._running:
            try:
                # Read new messages from stream
                results = await self.redis.xreadgroup(
                    "message_bus_group",
                    "consumer_1",
                    {self.stream_key: ">"},
                    count=100,
                    block=5000,
                )

                for stream, messages in results:
                    for msg_id, data in messages:
                        message = Message.from_redis_stream(data)
                        # Set correlation ID in context for logging
                        if message.correlation_id:
                            set_correlation_id(message.correlation_id)
                        await self._dispatch_to_subscribers(message)
                        # Acknowledge processed message
                        await self.redis.xack(self.stream_key, "message_bus_group", msg_id)

            except asyncio.CancelledError:
                break
            except Exception as e:
                # Log error but continue consuming
                self.logger.error(f"Message bus consumer error: {e}", exc_info=True)
                await asyncio.sleep(1)

    async def publish(self, message: Message) -> str:
        """
        Publish a message to the bus.
        Returns the Redis Stream entry ID.
        """
        # Ensure correlation ID is set - generate if not provided
        if not message.correlation_id:
            message.correlation_id = get_correlation_id() or str(uuid.uuid4())[:12]

        # Add to Redis Stream for persistence
        entry_id = await self.redis.xadd(
            self.stream_key,
            message.to_redis_stream(),
            maxlen=self.stream_max_len,
            approximate=True,
        )

        # Add to in-memory history
        self.history.append(message.to_dict())

        # Set correlation ID in context for local dispatch
        set_correlation_id(message.correlation_id)

        # Dispatch to local subscribers immediately
        await self._dispatch_to_subscribers(message)

        # Push to WebSocket connections
        self._push_ws(message.to_dict())

        self.logger.debug(
            "Message published",
            extra={
                "message_id": message.id,
                "type": message.type.value,
                "from_agent": message.from_agent,
                "to_agent": message.to_agent,
                "correlation_id": message.correlation_id,
            }
        )

        return entry_id

    async def _dispatch_to_subscribers(self, message: Message):
        """Dispatch message to registered subscribers."""
        tasks = []

        # Direct subscribers
        if message.to_agent in self.subscribers:
            for cb in self.subscribers[message.to_agent]:
                try:
                    result = cb(message)
                    if asyncio.iscoroutine(result):
                        tasks.append(result)
                except Exception as e:
                    self.logger.error(
                        f"Subscriber error for {message.to_agent}",
                        extra={"error": str(e), "message_id": message.id},
                        exc_info=True
                    )

        # Broadcast subscribers
        if message.to_agent == "broadcast":
            for callbacks in self.subscribers.values():
                for cb in callbacks:
                    try:
                        result = cb(message)
                        if asyncio.iscoroutine(result):
                            tasks.append(result)
                    except Exception as e:
                        self.logger.error(
                            "Broadcast subscriber error",
                            extra={"error": str(e), "message_id": message.id},
                            exc_info=True
                        )

        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)

    def subscribe(self, agent_id: str, callback: Callable):
        """Subscribe an agent to receive messages."""
        if agent_id not in self.subscribers:
            self.subscribers[agent_id] = []
        self.subscribers[agent_id].append(callback)
        self.logger.debug(f"Agent subscribed", extra={"agent_id": agent_id})

    def unsubscribe(self, agent_id: str, callback: Callable):
        """Unsubscribe an agent."""
        if agent_id in self.subscribers:
            try:
                self.subscribers[agent_id].remove(callback)
                self.logger.debug(f"Agent unsubscribed", extra={"agent_id": agent_id})
            except ValueError:
                pass

    def _push_ws(self, data: dict):
        """Push message to all WebSocket connections."""
        dead = []
        for ws in self.ws_connections:
            try:
                asyncio.create_task(ws.send_json(data))
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.ws_connections.remove(ws)

    def add_ws(self, ws: WebSocket, agent_id: Optional[str] = None):
        """Add a WebSocket connection."""
        self.ws_connections.append(ws)
        if agent_id:
            if agent_id not in self.agent_ws_map:
                self.agent_ws_map[agent_id] = []
            self.agent_ws_map[agent_id].append(ws)

    def remove_ws(self, ws: WebSocket, agent_id: Optional[str] = None):
        """Remove a WebSocket connection."""
        if ws in self.ws_connections:
            self.ws_connections.remove(ws)
        if agent_id and agent_id in self.agent_ws_map:
            try:
                self.agent_ws_map[agent_id].remove(ws)
            except ValueError:
                pass

    def get_history(self, limit: int = 100, message_type: Optional[MessageType] = None) -> list:
        """Get message history from in-memory buffer."""
        history = list(self.history)[-limit:]
        if message_type:
            history = [m for m in history if m.get("type") == message_type.value]
        return history

    async def get_stream_history(
        self,
        limit: int = 100,
        start_id: str = "-",
        end_id: str = "+",
    ) -> list:
        """Get message history from Redis Stream."""
        results = await self.redis.xrange(
            self.stream_key,
            min=start_id,
            max=end_id,
            count=limit,
        )
        return [Message.from_redis_stream(data).to_dict() for _, data in results]

    async def get_agent_messages(
        self,
        agent_id: str,
        limit: int = 100,
    ) -> list:
        """Get messages for a specific agent from Redis Stream."""
        # Use XREAD with filter - we'll filter in memory for now
        # In production, could use Redis Streams consumer groups per agent
        results = await self.redis.xrange(
            self.stream_key,
            min="-",
            max="+",
            count=limit * 2,  # Fetch more to filter
        )
        messages = []
        for _, data in results:
            msg = Message.from_redis_stream(data)
            if msg.to_agent == agent_id or msg.from_agent == agent_id or msg.to_agent == "broadcast":
                messages.append(msg.to_dict())
                if len(messages) >= limit:
                    break
        return messages

    async def get_stream_info(self) -> dict:
        """Get Redis Stream information."""
        try:
            info = await self.redis.xinfo_stream(self.stream_key)
            return {
                "length": info.get("length", 0),
                "first_entry": info.get("first-entry"),
                "last_entry": info.get("last-entry"),
                "groups": info.get("groups", 0),
            }
        except redis.ResponseError:
            return {"length": 0, "groups": 0}


# Global message bus instance (initialized in main.py lifespan)
message_bus: Optional[MessageBus] = None


async def get_message_bus() -> MessageBus:
    """Get the global message bus instance."""
    if message_bus is None:
        raise RuntimeError("Message bus not initialized")
    return message_bus