"""
Agent Monitor — Real-time Dashboard Updates

Pushes real-time agent status, pipeline progress, and findings
to WebSocket-connected dashboard clients.
"""

import asyncio
import json
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Optional

import redis.asyncio as redis

from app.core.logging import get_logger
from app.agents.correlation import CorrelationContext, correlation_context, get_correlation_id
from app.agents.registry import AgentRegistry, AgentInfo, AgentStatus, AgentCapability
from app.agents.message_bus import MessageBus, Message, AgentMessageBus

logger = get_logger("services.agent_monitor")


@dataclass
class AgentStatusUpdate:
    """Real-time agent status update for dashboard."""
    agent_id: str
    agent_type: str
    name: str
    status: AgentStatus
    load: int
    max_concurrent_tasks: int
    capabilities: list[str]
    last_heartbeat: Optional[datetime] = None
    current_task: Optional[str] = None
    metrics: dict[str, Any] = field(default_factory=dict)


@dataclass
class PipelineProgressUpdate:
    """Real-time pipeline progress update."""
    pipeline_id: str
    stage: str
    status: str  # pending, running, completed, failed
    progress_percent: float
    message: str
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    agent_id: Optional[str] = None
    correlation_id: Optional[str] = None


@dataclass
class FindingAlert:
    """Real-time finding alert for dashboard."""
    alert_id: str
    pipeline_id: str
    finding_type: str  # vulnerability, attestation, evidence, investigation
    severity: str
    title: str
    description: str
    target: str
    confidence: float
    timestamp: datetime
    metadata: dict[str, Any] = field(default_factory=dict)


class AgentMonitor:
    """
    Monitors agent runtime and pushes real-time updates to WebSocket clients.

    Integrates with:
    - AgentRegistry for agent status
    - MessageBus for agent messages
    - WebSocket ConnectionManager for client delivery
    """

    def __init__(
        self,
        message_bus: MessageBus,
        agent_registry: AgentRegistry,
        redis_client: redis.Redis,
        connection_manager=None,  # WebSocket ConnectionManager
    ):
        self._message_bus = message_bus
        self._agent_registry = agent_registry
        self._redis = redis_client
        self._connection_manager = connection_manager
        self._running = False
        self._monitor_task: Optional[asyncio.Task] = None
        self._status_check_interval = 10  # seconds
        self._agent_status_cache: dict[str, AgentStatusUpdate] = {}

    async def start(self) -> None:
        """Start the monitor loop."""
        if self._running:
            return
        self._running = True
        self._monitor_task = asyncio.create_task(self._monitor_loop())
        logger.info("AgentMonitor started")

    async def stop(self) -> None:
        """Stop the monitor loop."""
        self._running = False
        if self._monitor_task:
            self._monitor_task.cancel()
            try:
                await self._monitor_task
            except asyncio.CancelledError:
                pass
        logger.info("AgentMonitor stopped")

    def set_connection_manager(self, connection_manager) -> None:
        """Set WebSocket connection manager (can be set after initialization)."""
        self._connection_manager = connection_manager

    async def _monitor_loop(self) -> None:
        """Main monitoring loop."""
        while self._running:
            try:
                await self._check_agent_statuses()
                await self._process_agent_messages()
            except Exception as e:
                logger.error("Monitor loop error", error=str(e))
            await asyncio.sleep(self._status_check_interval)

    async def _check_agent_statuses(self) -> None:
        """Check all agent statuses and push updates if changed."""
        agents = await self._agent_registry.list_agents()

        for agent_info in agents:
            update = AgentStatusUpdate(
                agent_id=agent_info.config.agent_id,
                agent_type=agent_info.config.agent_type,
                name=agent_info.config.name,
                status=agent_info.status,
                load=agent_info.current_load,
                max_concurrent_tasks=agent_info.config.max_concurrent_tasks,
                capabilities=[c.value for c in agent_info.config.capabilities],
                last_heartbeat=agent_info.last_heartbeat,
                metrics={
                    "total_tasks": agent_info.total_tasks_processed,
                    "failed_tasks": agent_info.failed_tasks,
                    "success_rate": (
                        (agent_info.total_tasks_processed - agent_info.failed_tasks) /
                        max(agent_info.total_tasks_processed, 1)
                    ) * 100,
                },
            )

            # Check if status changed
            cache_key = agent_info.config.agent_id
            cached = self._agent_status_cache.get(cache_key)

            if not cached or self._status_changed(cached, update):
                self._agent_status_cache[cache_key] = update
                await self._broadcast_agent_status(update)

    def _status_changed(self, old: AgentStatusUpdate, new: AgentStatusUpdate) -> bool:
        """Check if agent status has meaningfully changed."""
        return (
            old.status != new.status or
            old.load != new.load or
            old.current_task != new.current_task or
            (old.last_heartbeat != new.last_heartbeat)
        )

    async def _broadcast_agent_status(self, update: AgentStatusUpdate) -> None:
        """Broadcast agent status update to WebSocket clients."""
        if not self._connection_manager:
            return

        message = {
            "type": "agent_status",
            "timestamp": datetime.utcnow().isoformat(),
            "data": {
                "agent_id": update.agent_id,
                "agent_type": update.agent_type,
                "name": update.name,
                "status": update.status.value,
                "load": update.load,
                "max_concurrent_tasks": update.max_concurrent_tasks,
                "capabilities": update.capabilities,
                "last_heartbeat": update.last_heartbeat.isoformat() if update.last_heartbeat else None,
                "current_task": update.current_task,
                "metrics": update.metrics,
            },
        }

        await self._connection_manager.broadcast_to_all(message)
        logger.debug("Broadcast agent status", agent_id=update.agent_id, status=update.status.value)

    async def _process_agent_messages(self) -> None:
        """Process messages from agent message bus for real-time updates."""
        # This would subscribe to specific topics in the message bus
        # For now, we'll rely on explicit calls from agents
        pass

    # Public methods for agents to push updates

    async def report_pipeline_progress(self, update: PipelineProgressUpdate) -> None:
        """Report pipeline progress from ChiefAgent or specialist agents."""
        if not self._connection_manager:
            return

        message = {
            "type": "pipeline_progress",
            "timestamp": datetime.utcnow().isoformat(),
            "data": {
                "pipeline_id": update.pipeline_id,
                "stage": update.stage,
                "status": update.status,
                "progress_percent": update.progress_percent,
                "message": update.message,
                "started_at": update.started_at.isoformat() if update.started_at else None,
                "completed_at": update.completed_at.isoformat() if update.completed_at else None,
                "agent_id": update.agent_id,
                "correlation_id": update.correlation_id,
            },
        }

        await self._connection_manager.broadcast_to_all(message)
        logger.info(
            "Pipeline progress",
            pipeline_id=update.pipeline_id,
            stage=update.stage,
            status=update.status,
            progress=update.progress_percent,
        )

    async def report_finding(self, alert: FindingAlert) -> None:
        """Report a new finding (vulnerability, attestation, etc.)."""
        if not self._connection_manager:
            return

        message = {
            "type": "finding_alert",
            "timestamp": datetime.utcnow().isoformat(),
            "data": {
                "alert_id": alert.alert_id,
                "pipeline_id": alert.pipeline_id,
                "finding_type": alert.finding_type,
                "severity": alert.severity,
                "title": alert.title,
                "description": alert.description,
                "target": alert.target,
                "confidence": alert.confidence,
                "metadata": alert.metadata,
            },
        }

        await self._connection_manager.broadcast_to_all(message)
        logger.warning(
            "Finding alert",
            alert_id=alert.alert_id,
            type=alert.finding_type,
            severity=alert.severity,
            target=alert.target,
        )

    async def report_task_completion(
        self,
        agent_id: str,
        task_type: str,
        success: bool,
        result_summary: str,
        correlation_id: Optional[str] = None,
    ) -> None:
        """Report task completion from an agent."""
        if not self._connection_manager:
            return

        message = {
            "type": "task_completion",
            "timestamp": datetime.utcnow().isoformat(),
            "data": {
                "agent_id": agent_id,
                "task_type": task_type,
                "success": success,
                "result_summary": result_summary,
                "correlation_id": correlation_id,
            },
        }

        await self._connection_manager.broadcast_to_all(message)
        logger.info("Task completion", agent_id=agent_id, task=task_type, success=success)

    async def report_boardroom_event(
        self,
        event_type: str,
        session_id: str,
        details: dict[str, Any],
    ) -> None:
        """Report boardroom events (sessions, votes, decisions)."""
        if not self._connection_manager:
            return

        message = {
            "type": "boardroom_event",
            "timestamp": datetime.utcnow().isoformat(),
            "data": {
                "event_type": event_type,
                "session_id": session_id,
                "details": details,
            },
        }

        await self._connection_manager.broadcast_to_all(message)
        logger.info("Boardroom event", event_type=event_type, session_id=session_id)


# Convenience functions for agents to use
_monitor_instance: Optional[AgentMonitor] = None


def get_agent_monitor() -> Optional[AgentMonitor]:
    """Get global agent monitor instance."""
    return _monitor_instance


def set_agent_monitor(monitor: AgentMonitor) -> None:
    """Set global agent monitor instance."""
    global _monitor_instance
    _monitor_instance = monitor


async def report_pipeline_progress(
    pipeline_id: str,
    stage: str,
    status: str,
    progress_percent: float,
    message: str,
    agent_id: Optional[str] = None,
    correlation_id: Optional[str] = None,
) -> None:
    """Convenience function to report pipeline progress."""
    monitor = get_agent_monitor()
    if monitor:
        update = PipelineProgressUpdate(
            pipeline_id=pipeline_id,
            stage=stage,
            status=status,
            progress_percent=progress_percent,
            message=message,
            agent_id=agent_id,
            correlation_id=correlation_id,
        )
        await monitor.report_pipeline_progress(update)


async def report_finding(
    pipeline_id: str,
    finding_type: str,
    severity: str,
    title: str,
    description: str,
    target: str,
    confidence: float,
    metadata: Optional[dict[str, Any]] = None,
) -> None:
    """Convenience function to report a finding."""
    monitor = get_agent_monitor()
    if monitor:
        alert = FindingAlert(
            alert_id=str(uuid.uuid4()),
            pipeline_id=pipeline_id,
            finding_type=finding_type,
            severity=severity,
            title=title,
            description=description,
            target=target,
            confidence=confidence,
            timestamp=datetime.utcnow(),
            metadata=metadata or {},
        )
        await monitor.report_finding(alert)


async def report_task_completion(
    agent_id: str,
    task_type: str,
    success: bool,
    result_summary: str,
    correlation_id: Optional[str] = None,
) -> None:
    """Convenience function to report task completion."""
    monitor = get_agent_monitor()
    if monitor:
        await monitor.report_task_completion(agent_id, task_type, success, result_summary, correlation_id)


async def report_boardroom_event(
    event_type: str,
    session_id: str,
    details: dict[str, Any],
) -> None:
    """Convenience function to report boardroom event."""
    monitor = get_agent_monitor()
    if monitor:
        await monitor.report_boardroom_event(event_type, session_id, details)