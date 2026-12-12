"""
BaseAgent - Abstract Base Class for All Agents

Provides the foundation for all DEMON GROUP agents with:
- Lifecycle management (start, stop, health checks)
- MessageBus integration for communication
- Correlation context propagation
- Structured logging with agent context
- Task processing with retry logic
- Metrics collection

Called by:
- backend/app/agents/specialists/c2pa_verifier.py (C2PAVerifierAgent) - inherits from VerificationAgent
- backend/app/agents/specialists/ensemble_detector.py (EnsembleDetectorAgent) - inherits from DetectionAgent
- backend/app/agents/specialists/evidence_chain.py (EvidenceChainAgent) - inherits from AnalysisAgent
- backend/app/agents/specialists/attestor.py (AttestorAgent) - inherits from VerificationAgent
- backend/app/agents/specialists/red_team.py (RedTeamAgent) - inherits from AnalysisAgent
- backend/app/agents/specialists/investigation.py (InvestigationAgent) - inherits from AnalysisAgent
- backend/app/agents/specialists/marketing.py (MarketingAgent) - inherits from BaseAgent
- backend/app/agents/specialists/boardroom.py (BoardroomAgent) - inherits from BaseAgent
- backend/app/agents/chief.py (ChiefAgent) - inherits from BaseAgent

No existing file serves this purpose - this is the first implementation of the base agent class.

Data schemas read/written:
- Reads: AgentConfig from registry, Message from MessageBus, CorrelationContext from headers
- Writes: Task status updates to registry, metrics to logging, heartbeats to registry
- Serializes: Task results, health check data, metrics dictionaries

User's verbatim instruction: "MASTER PROMPT: Build a DEMON GROUP Autonomous AI Bug Bounty Division... Part 14: Produce DEPENDENCY-AUDIT.md per MASTER PROMPT Part 14" and "continue no stop" to implement the agent runtime.
"""

import asyncio
import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Optional
from enum import Enum

from app.agents.message_bus import MessageBus, Message, MessagePriority, AgentMessageBus
from app.agents.registry import AgentRegistry, AgentConfig, AgentCapability, AgentStatus
from app.agents.correlation import CorrelationContext, correlation_context, get_correlation_id
from app.core.logging import get_logger

logger = get_logger("agents.base")


class TaskStatus(Enum):
    """Task execution status."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    RETRYING = "retrying"


@dataclass
class Task:
    """Task representation for agent processing."""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    type: str = ""
    payload: dict[str, Any] = field(default_factory=dict)
    correlation_context: Optional[CorrelationContext] = None
    priority: MessagePriority = MessagePriority.NORMAL
    created_at: datetime = field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    status: TaskStatus = TaskStatus.PENDING
    result: Optional[dict[str, Any]] = None
    error: Optional[str] = None
    retry_count: int = 0
    max_retries: int = 3


class BaseAgent(ABC):
    """
    Abstract base class for all agents.

    Subclasses must implement:
    - handle_task: Process incoming tasks
    - get_capabilities: Return list of capabilities this agent provides

    Optional overrides:
    - on_start: Custom startup logic
    - on_stop: Custom shutdown logic
    - on_health_check: Custom health check logic
    """

    def __init__(
        self,
        config: AgentConfig,
        message_bus: AgentMessageBus,
        registry: AgentRegistry,
    ):
        self.config = config
        self.message_bus = message_bus
        self.registry = registry
        self.agent_id = config.agent_id
        self._running = False
        self._tasks: dict[str, Task] = {}
        self._task_lock = asyncio.Lock()
        self._consumer_task: Optional[asyncio.Task] = None
        self._heartbeat_task: Optional[asyncio.Task] = None
        self._metrics = {
            "tasks_processed": 0,
            "tasks_succeeded": 0,
            "tasks_failed": 0,
            "total_processing_time": 0.0,
        }

    @abstractmethod
    async def handle_task(self, task: Task) -> dict[str, Any]:
        """
        Process a task and return result.

        Args:
            task: Task to process

        Returns:
            Result dictionary

        Raises:
            Exception: On processing failure (will trigger retry)
        """
        pass

    @abstractmethod
    def get_capabilities(self) -> list[AgentCapability]:
        """Return list of capabilities this agent provides."""
        pass

    async def on_start(self) -> None:
        """Called when agent starts. Override for custom startup logic."""
        pass

    async def on_stop(self) -> None:
        """Called when agent stops. Override for custom shutdown logic."""
        pass

    async def on_health_check(self) -> dict[str, Any]:
        """Called for health check. Override for custom health logic."""
        return {"status": "healthy"}

    async def start(self) -> None:
        """Start the agent."""
        if self._running:
            return

        self._running = True

        # Register with registry
        await self.registry.register(self.config)

        # Register message handlers
        self.message_bus.register_handler(f"task:{self.agent_id}", self._handle_message)
        self.message_bus.register_handler(f"broadcast", self._handle_broadcast)

        # Start message consumption
        await self.message_bus.start_consuming()

        # Start heartbeat
        self._heartbeat_task = asyncio.create_task(self._heartbeat_loop())

        # Custom startup
        await self.on_start()

        # Update status to healthy
        await self.registry.heartbeat(self.agent_id, AgentStatus.HEALTHY, 0)

        logger.info("Agent started", agent_id=self.agent_id, name=self.config.name)

    async def stop(self) -> None:
        """Stop the agent."""
        if not self._running:
            return

        self._running = False

        # Update status
        await self.registry.heartbeat(self.agent_id, AgentStatus.STOPPING, 0)

        # Stop heartbeat
        if self._heartbeat_task:
            self._heartbeat_task.cancel()
            try:
                await self._heartbeat_task
            except asyncio.CancelledError:
                pass

        # Stop message consumption
        await self.message_bus.stop_consuming()

        # Custom shutdown
        await self.on_stop()

        # Deregister
        await self.registry.deregister(self.agent_id)

        logger.info("Agent stopped", agent_id=self.agent_id)

    async def _heartbeat_loop(self) -> None:
        """Send periodic heartbeats."""
        while self._running:
            try:
                # Get current load
                async with self._task_lock:
                    current_load = len([t for t in self._tasks.values() if t.status == TaskStatus.RUNNING])

                # Custom health check
                health_data = await self.on_health_check()
                status = AgentStatus.HEALTHY
                if health_data.get("status") == "degraded":
                    status = AgentStatus.DEGRADED
                elif health_data.get("status") == "unhealthy":
                    status = AgentStatus.UNHEALTHY

                await self.registry.heartbeat(self.agent_id, status, current_load)

            except Exception as e:
                logger.error("Heartbeat error", agent_id=self.agent_id, error=str(e))

            await asyncio.sleep(self.config.heartbeat_interval)

    async def _handle_message(self, message: Message) -> None:
        """Handle incoming task message."""
        # Create task from message
        task = Task(
            id=message.id,
            type=message.type,
            payload=message.payload,
            correlation_context=message.correlation_context,
            priority=message.priority,
        )

        # Process task with correlation context
        if task.correlation_context:
            with task.correlation_context:
                await self._process_task(task)
        else:
            await self._process_task(task)

    async def _handle_broadcast(self, message: Message) -> None:
        """Handle broadcast message."""
        # Check if this agent should handle the broadcast
        if message.target_agent and message.target_agent != self.agent_id:
            return

        await self._handle_message(message)

    async def _process_task(self, task: Task) -> None:
        """Process a task with retry logic."""
        async with self._task_lock:
            self._tasks[task.id] = task

        task.status = TaskStatus.RUNNING
        task.started_at = datetime.utcnow()

        # Record task start for load tracking
        await self.registry.record_task_start(self.agent_id)

        start_time = asyncio.get_event_loop().time()

        try:
            logger.info(
                "Task started",
                agent_id=self.agent_id,
                task_id=task.id,
                task_type=task.type,
                correlation_id=task.correlation_context.correlation_id if task.correlation_context else None,
            )

            # Execute task
            result = await self.handle_task(task)

            task.result = result
            task.status = TaskStatus.COMPLETED
            task.completed_at = datetime.utcnow()

            # Send response if reply_to is set
            if task.correlation_context and hasattr(task, 'reply_to') and task.reply_to:
                # Note: We'd need the original message for reply_to
                pass

            # Update metrics
            self._metrics["tasks_processed"] += 1
            self._metrics["tasks_succeeded"] += 1
            self._metrics["total_processing_time"] += asyncio.get_event_loop().time() - start_time

            logger.info(
                "Task completed",
                agent_id=self.agent_id,
                task_id=task.id,
                task_type=task.type,
                duration_ms=(task.completed_at - task.started_at).total_seconds() * 1000,
            )

        except Exception as e:
            task.error = str(e)
            task.retry_count += 1

            if task.retry_count < task.max_retries:
                task.status = TaskStatus.RETRYING
                logger.warning(
                    "Task failed, retrying",
                    agent_id=self.agent_id,
                    task_id=task.id,
                    task_type=task.type,
                    retry_count=task.retry_count,
                    error=str(e),
                )
                # Requeue task
                await asyncio.sleep(min(2 ** task.retry_count, 30))
                await self._process_task(task)
            else:
                task.status = TaskStatus.FAILED
                task.completed_at = datetime.utcnow()

                # Update metrics
                self._metrics["tasks_processed"] += 1
                self._metrics["tasks_failed"] += 1
                self._metrics["total_processing_time"] += asyncio.get_event_loop().time() - start_time

                logger.error(
                    "Task failed permanently",
                    agent_id=self.agent_id,
                    task_id=task.id,
                    task_type=task.type,
                    error=str(e),
                )

        finally:
            # Record task completion
            success = task.status == TaskStatus.COMPLETED
            await self.registry.record_task_complete(self.agent_id, success)

            async with self._task_lock:
                self._tasks.pop(task.id, None)

    async def send_task(
        self,
        target_agent: str,
        task_type: str,
        payload: dict[str, Any],
        correlation_context: Optional[CorrelationContext] = None,
        priority: MessagePriority = MessagePriority.NORMAL,
    ) -> str:
        """Send a task to another agent."""
        return await self.message_bus.send_task(
            target_agent=target_agent,
            task_type=task_type,
            payload=payload,
            correlation_context=correlation_context,
            priority=priority,
        )

    async def broadcast(
        self,
        message_type: str,
        payload: dict[str, Any],
        correlation_context: Optional[CorrelationContext] = None,
        priority: MessagePriority = MessagePriority.NORMAL,
    ) -> list[str]:
        """Broadcast a message to all agents."""
        return await self.message_bus.broadcast(
            message_type=message_type,
            payload=payload,
            correlation_context=correlation_context,
            priority=priority,
        )

    def get_metrics(self) -> dict[str, Any]:
        """Get agent metrics."""
        avg_time = 0.0
        if self._metrics["tasks_processed"] > 0:
            avg_time = self._metrics["total_processing_time"] / self._metrics["tasks_processed"]

        return {
            "agent_id": self.agent_id,
            "agent_name": self.config.name,
            "tasks_processed": self._metrics["tasks_processed"],
            "tasks_succeeded": self._metrics["tasks_succeeded"],
            "tasks_failed": self._metrics["tasks_failed"],
            "success_rate": (
                self._metrics["tasks_succeeded"] / self._metrics["tasks_processed"]
                if self._metrics["tasks_processed"] > 0 else 1.0
            ),
            "avg_processing_time_ms": avg_time * 1000,
            "current_load": len([
                t for t in self._tasks.values()
                if t.status == TaskStatus.RUNNING
            ]),
            "max_concurrent_tasks": self.config.max_concurrent_tasks,
        }

    @property
    def is_running(self) -> bool:
        """Check if agent is running."""
        return self._running


# Specialized base classes for different agent types

class VerificationAgent(BaseAgent):
    """Base class for verification pipeline agents."""

    async def handle_task(self, task: Task) -> dict[str, Any]:
        """Process verification task."""
        return await self.verify(task.payload)

    @abstractmethod
    async def verify(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Perform verification. Must be implemented by subclass."""
        pass


class DetectionAgent(BaseAgent):
    """Base class for detection agents."""

    async def handle_task(self, task: Task) -> dict[str, Any]:
        """Process detection task."""
        return await self.detect(task.payload)

    @abstractmethod
    async def detect(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Perform detection. Must be implemented by subclass."""
        pass


class AnalysisAgent(BaseAgent):
    """Base class for analysis agents."""

    async def handle_task(self, task: Task) -> dict[str, Any]:
        """Process analysis task."""
        return await self.analyze(task.payload)

    @abstractmethod
    async def analyze(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Perform analysis. Must be implemented by subclass."""
        pass