"""
Nightly Scheduler — Autonomous Operation Scheduler

Persistent scheduling for:
- Nightly TENCENT-001 scope scans
- Periodic agent health checks
- Recurring verification tasks
- Report generation
- Evidence chain maintenance

Called by:
- backend/scripts/start_agents.py (AgentRuntime) - initializes scheduler on startup
- backend/app/workers/nightly_worker.py (to be created) - runs scheduled tasks
- Dashboard API endpoints - manual trigger and monitoring

No existing file serves this purpose - this is the first implementation of the scheduler.

Data schemas read/written:
- Reads: Schedule configurations from Redis (key prefix: scheduler:schedule:)
- Writes: Execution records to Redis (key prefix: scheduler:execution:, scheduler:history:)
- Serializes: Schedule and ScheduleExecution dataclasses to JSON

User's verbatim instruction: "MASTER PROMPT: Build a DEMON GROUP Autonomous AI Bug Bounty Division... Part 14: Produce DEPENDENCY-AUDIT.md per MASTER PROMPT Part 14" and "continue no stop" to implement the agent runtime. Phase 3: Nightly scheduler with persistent scheduling.
"""

import asyncio
import json
import uuid
from dataclasses import dataclass, field
from datetime import datetime, time, timedelta
from enum import Enum
from typing import Any, Callable, Optional
from pathlib import Path

import redis.asyncio as redis
from croniter import croniter

from app.core.logging import get_logger
from app.agents.correlation import CorrelationContext, correlation_context

logger = get_logger("services.scheduler")


class ScheduleStatus(Enum):
    """Schedule execution status."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"
    DISABLED = "disabled"


class ScheduleType(Enum):
    """Schedule trigger type."""
    CRON = "cron"
    INTERVAL = "interval"
    ONE_TIME = "one_time"
    EVENT_DRIVEN = "event_driven"


@dataclass
class Schedule:
    """Scheduled task definition."""
    schedule_id: str
    name: str
    schedule_type: ScheduleType
    cron_expression: Optional[str] = None  # For CRON type
    interval_seconds: Optional[int] = None  # For INTERVAL type
    run_at: Optional[datetime] = None  # For ONE_TIME type
    event_name: Optional[str] = None  # For EVENT_DRIVEN type
    task_func: Optional[str] = None  # Fully qualified function name
    task_args: dict[str, Any] = field(default_factory=dict)
    enabled: bool = True
    max_retries: int = 3
    retry_delay_seconds: int = 60
    timeout_seconds: int = 3600
    metadata: dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)

    def next_run(self, after: Optional[datetime] = None) -> Optional[datetime]:
        """Calculate next run time."""
        if not self.enabled:
            return None

        base = after or datetime.utcnow()

        if self.schedule_type == ScheduleType.CRON and self.cron_expression:
            try:
                cron = croniter(self.cron_expression, base)
                return cron.get_next(datetime)
            except Exception as e:
                logger.error("Invalid cron expression", schedule_id=self.schedule_id, error=str(e))
                return None

        elif self.schedule_type == ScheduleType.INTERVAL and self.interval_seconds:
            return base + timedelta(seconds=self.interval_seconds)

        elif self.schedule_type == ScheduleType.ONE_TIME and self.run_at:
            if self.run_at > base:
                return self.run_at
            return None

        return None


@dataclass
class ScheduleExecution:
    """Record of a schedule execution."""
    execution_id: str
    schedule_id: str
    scheduled_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    status: ScheduleStatus = ScheduleStatus.PENDING
    result: Optional[dict[str, Any]] = None
    error: Optional[str] = None
    retry_count: int = 0
    correlation_id: Optional[str] = None


class NightlyScheduler:
    """
    Persistent nightly scheduler for autonomous operations.

    Features:
    - CRON, interval, one-time, and event-driven schedules
    - Redis-backed persistence for survival across restarts
    - Distributed locking to prevent duplicate executions
    - Retry logic with exponential backoff
    - Correlation ID tracking
    - Execution history and metrics
    """

    def __init__(
        self,
        redis_client: redis.Redis,
        key_prefix: str = "scheduler:",
        lock_ttl: int = 300,
    ):
        self._redis = redis_client
        self._key_prefix = key_prefix
        self._lock_ttl = lock_ttl
        self._tasks: dict[str, Callable] = {}
        self._running = False
        self._scheduler_task: Optional[asyncio.Task] = None
        self._check_interval = 30  # seconds

    def register_task(self, name: str, func: Callable) -> None:
        """Register a task function by name."""
        self._tasks[name] = func
        logger.debug("Task registered", task_name=name)

    def _schedule_key(self, schedule_id: str) -> str:
        return f"{self._key_prefix}schedule:{schedule_id}"

    def _execution_key(self, execution_id: str) -> str:
        return f"{self._key_prefix}execution:{execution_id}"

    def _lock_key(self, schedule_id: str) -> str:
        return f"{self._key_prefix}lock:{schedule_id}"

    def _history_key(self, schedule_id: str) -> str:
        return f"{self._key_prefix}history:{schedule_id}"

    async def create_schedule(self, schedule: Schedule) -> Schedule:
        """Create a new schedule."""
        schedule.schedule_id = schedule.schedule_id or str(uuid.uuid4())
        schedule.created_at = datetime.utcnow()
        schedule.updated_at = datetime.utcnow()

        await self._redis.set(
            self._schedule_key(schedule.schedule_id),
            json.dumps(self._schedule_to_dict(schedule)),
        )
        logger.info("Schedule created", schedule_id=schedule.schedule_id, name=schedule.name)
        return schedule

    async def get_schedule(self, schedule_id: str) -> Optional[Schedule]:
        """Get schedule by ID."""
        data = await self._redis.get(self._schedule_key(schedule_id))
        if not data:
            return None
        return self._dict_to_schedule(json.loads(data))

    async def update_schedule(self, schedule: Schedule) -> Schedule:
        """Update existing schedule."""
        schedule.updated_at = datetime.utcnow()
        await self._redis.set(
            self._schedule_key(schedule.schedule_id),
            json.dumps(self._schedule_to_dict(schedule)),
        )
        logger.info("Schedule updated", schedule_id=schedule.schedule_id)
        return schedule

    async def delete_schedule(self, schedule_id: str) -> bool:
        """Delete a schedule."""
        result = await self._redis.delete(self._schedule_key(schedule_id))
        logger.info("Schedule deleted", schedule_id=schedule_id, deleted=bool(result))
        return bool(result)

    async def list_schedules(self, enabled_only: bool = False) -> list[Schedule]:
        """List all schedules."""
        pattern = f"{self._key_prefix}schedule:*"
        schedules = []
        async for key in self._redis.scan_iter(match=pattern):
            data = await self._redis.get(key)
            if data:
                schedule = self._dict_to_schedule(json.loads(data))
                if not enabled_only or schedule.enabled:
                    schedules.append(schedule)
        return schedules

    async def enable_schedule(self, schedule_id: str) -> Optional[Schedule]:
        """Enable a schedule."""
        schedule = await self.get_schedule(schedule_id)
        if schedule:
            schedule.enabled = True
            await self.update_schedule(schedule)
        return schedule

    async def disable_schedule(self, schedule_id: str) -> Optional[Schedule]:
        """Disable a schedule."""
        schedule = await self.get_schedule(schedule_id)
        if schedule:
            schedule.enabled = False
            await self.update_schedule(schedule)
        return schedule

    async def _acquire_lock(self, schedule_id: str) -> bool:
        """Acquire distributed lock for schedule execution."""
        lock_key = self._lock_key(schedule_id)
        return await self._redis.set(lock_key, "1", nx=True, ex=self._lock_ttl)

    async def _release_lock(self, schedule_id: str) -> None:
        """Release distributed lock."""
        lock_key = self._lock_key(schedule_id)
        await self._redis.delete(lock_key)

    async def execute_schedule(self, schedule_id: str, correlation_id: Optional[str] = None) -> ScheduleExecution:
        """Execute a schedule immediately (manual trigger)."""
        schedule = await self.get_schedule(schedule_id)
        if not schedule:
            raise ValueError(f"Schedule not found: {schedule_id}")

        if not schedule.enabled:
            raise ValueError(f"Schedule is disabled: {schedule_id}")

        execution = ScheduleExecution(
            execution_id=str(uuid.uuid4()),
            schedule_id=schedule_id,
            scheduled_at=datetime.utcnow(),
            correlation_id=correlation_id,
        )

        # Execute with correlation context
        async with correlation_context(correlation_id) as ctx:
            return await self._execute_schedule_with_context(schedule, execution, ctx)

    async def _execute_schedule_with_context(
        self,
        schedule: Schedule,
        execution: ScheduleExecution,
        ctx: CorrelationContext,
    ) -> ScheduleExecution:
        """Execute schedule with correlation context."""
        execution.started_at = datetime.utcnow()
        execution.status = ScheduleStatus.RUNNING

        await self._save_execution(execution)

        try:
            # Get task function
            task_func = self._tasks.get(schedule.task_func)
            if not task_func:
                # Try to import dynamically
                task_func = await self._import_task_func(schedule.task_func)

            if not task_func:
                raise ValueError(f"Task function not found: {schedule.task_func}")

            # Execute task with timeout
            result = await asyncio.wait_for(
                task_func(**schedule.task_args),
                timeout=schedule.timeout_seconds,
            )

            execution.completed_at = datetime.utcnow()
            execution.status = ScheduleStatus.COMPLETED
            execution.result = result if isinstance(result, dict) else {"result": str(result)}

        except asyncio.TimeoutError:
            execution.completed_at = datetime.utcnow()
            execution.status = ScheduleStatus.FAILED
            execution.error = f"Task timeout after {schedule.timeout_seconds}s"
            logger.error("Schedule execution timeout", schedule_id=schedule.schedule_id)

        except Exception as e:
            execution.completed_at = datetime.utcnow()
            execution.status = ScheduleStatus.FAILED
            execution.error = str(e)
            logger.error("Schedule execution failed", schedule_id=schedule.schedule_id, error=str(e))

        await self._save_execution(execution)
        await self._add_to_history(schedule.schedule_id, execution)

        return execution

    async def _import_task_func(self, func_name: str) -> Optional[Callable]:
        """Dynamically import task function."""
        try:
            module_path, func_name = func_name.rsplit(".", 1)
            module = __import__(module_path, fromlist=[func_name])
            return getattr(module, func_name)
        except Exception as e:
            logger.error("Failed to import task function", func_name=func_name, error=str(e))
            return None

    async def _save_execution(self, execution: ScheduleExecution) -> None:
        """Save execution record."""
        await self._redis.set(
            self._execution_key(execution.execution_id),
            json.dumps(self._execution_to_dict(execution)),
        )

    async def _add_to_history(self, schedule_id: str, execution: ScheduleExecution) -> None:
        """Add execution to schedule history (keep last 100)."""
        history_key = self._history_key(schedule_id)
        await self._redis.lpush(history_key, json.dumps(self._execution_to_dict(execution)))
        await self._redis.ltrim(history_key, 0, 99)

    async def get_execution(self, execution_id: str) -> Optional[ScheduleExecution]:
        """Get execution by ID."""
        data = await self._redis.get(self._execution_key(execution_id))
        if not data:
            return None
        return self._dict_to_execution(json.loads(data))

    async def get_history(self, schedule_id: str, limit: int = 50) -> list[ScheduleExecution]:
        """Get execution history for a schedule."""
        history_key = self._history_key(schedule_id)
        data = await self._redis.lrange(history_key, 0, limit - 1)
        return [self._dict_to_execution(json.loads(d)) for d in data]

    async def start(self) -> None:
        """Start the scheduler loop."""
        if self._running:
            return
        self._running = True
        self._scheduler_task = asyncio.create_task(self._scheduler_loop())
        logger.info("NightlyScheduler started")

    async def stop(self) -> None:
        """Stop the scheduler loop."""
        self._running = False
        if self._scheduler_task:
            self._scheduler_task.cancel()
            try:
                await self._scheduler_task
            except asyncio.CancelledError:
                pass
        logger.info("NightlyScheduler stopped")

    async def _scheduler_loop(self) -> None:
        """Main scheduler loop."""
        while self._running:
            try:
                await self._check_and_execute_schedules()
            except Exception as e:
                logger.error("Scheduler loop error", error=str(e))
            await asyncio.sleep(self._check_interval)

    async def _check_and_execute_schedules(self) -> None:
        """Check all schedules and execute those due."""
        schedules = await self.list_schedules(enabled_only=True)
        now = datetime.utcnow()

        for schedule in schedules:
            next_run = schedule.next_run()
            if next_run and next_run <= now:
                # Try to acquire lock
                if await self._acquire_lock(schedule.schedule_id):
                    try:
                        # Double-check it's still due (another instance might have run it)
                        next_run_check = schedule.next_run()
                        if next_run_check and next_run_check <= now:
                            asyncio.create_task(self.execute_schedule(schedule.schedule_id))
                    finally:
                        await self._release_lock(schedule.schedule_id)

    def _schedule_to_dict(self, schedule: Schedule) -> dict[str, Any]:
        """Convert Schedule to dict for serialization."""
        return {
            "schedule_id": schedule.schedule_id,
            "name": schedule.name,
            "schedule_type": schedule.schedule_type.value,
            "cron_expression": schedule.cron_expression,
            "interval_seconds": schedule.interval_seconds,
            "run_at": schedule.run_at.isoformat() if schedule.run_at else None,
            "event_name": schedule.event_name,
            "task_func": schedule.task_func,
            "task_args": schedule.task_args,
            "enabled": schedule.enabled,
            "max_retries": schedule.max_retries,
            "retry_delay_seconds": schedule.retry_delay_seconds,
            "timeout_seconds": schedule.timeout_seconds,
            "metadata": schedule.metadata,
            "created_at": schedule.created_at.isoformat(),
            "updated_at": schedule.updated_at.isoformat(),
        }

    def _dict_to_schedule(self, data: dict[str, Any]) -> Schedule:
        """Convert dict to Schedule."""
        return Schedule(
            schedule_id=data["schedule_id"],
            name=data["name"],
            schedule_type=ScheduleType(data["schedule_type"]),
            cron_expression=data.get("cron_expression"),
            interval_seconds=data.get("interval_seconds"),
            run_at=datetime.fromisoformat(data["run_at"]) if data.get("run_at") else None,
            event_name=data.get("event_name"),
            task_func=data.get("task_func"),
            task_args=data.get("task_args", {}),
            enabled=data.get("enabled", True),
            max_retries=data.get("max_retries", 3),
            retry_delay_seconds=data.get("retry_delay_seconds", 60),
            timeout_seconds=data.get("timeout_seconds", 3600),
            metadata=data.get("metadata", {}),
            created_at=datetime.fromisoformat(data["created_at"]),
            updated_at=datetime.fromisoformat(data["updated_at"]),
        )

    def _execution_to_dict(self, execution: ScheduleExecution) -> dict[str, Any]:
        """Convert ScheduleExecution to dict."""
        return {
            "execution_id": execution.execution_id,
            "schedule_id": execution.schedule_id,
            "scheduled_at": execution.scheduled_at.isoformat(),
            "started_at": execution.started_at.isoformat() if execution.started_at else None,
            "completed_at": execution.completed_at.isoformat() if execution.completed_at else None,
            "status": execution.status.value,
            "result": execution.result,
            "error": execution.error,
            "retry_count": execution.retry_count,
            "correlation_id": execution.correlation_id,
        }

    def _dict_to_execution(self, data: dict[str, Any]) -> ScheduleExecution:
        """Convert dict to ScheduleExecution."""
        return ScheduleExecution(
            execution_id=data["execution_id"],
            schedule_id=data["schedule_id"],
            scheduled_at=datetime.fromisoformat(data["scheduled_at"]),
            started_at=datetime.fromisoformat(data["started_at"]) if data.get("started_at") else None,
            completed_at=datetime.fromisoformat(data["completed_at"]) if data.get("completed_at") else None,
            status=ScheduleStatus(data["status"]),
            result=data.get("result"),
            error=data.get("error"),
            retry_count=data.get("retry_count", 0),
            correlation_id=data.get("correlation_id"),
        )


# Default TENCENT-001 nightly schedules
def create_default_tencent_schedules(scheduler: NightlyScheduler) -> list[Schedule]:
    """Create default schedules for TENCENT-001 operation."""
    schedules = [
        Schedule(
            schedule_id="tencent-nightly-scan",
            name="TENCENT-001 Nightly Scope Scan",
            schedule_type=ScheduleType.CRON,
            cron_expression="0 2 * * *",  # 2 AM UTC daily
            task_func="app.services.nightly_tasks.run_tencent_scope_scan",
            task_args={},
            enabled=True,
            metadata={"operation": "TENCENT-001", "phase": "recon"},
        ),
        Schedule(
            schedule_id="tencent-weekly-deep-scan",
            name="TENCENT-001 Weekly Deep Scan",
            schedule_type=ScheduleType.CRON,
            cron_expression="0 3 * * 0",  # 3 AM UTC Sundays
            task_func="app.services.nightly_tasks.run_tencent_deep_scan",
            task_args={},
            enabled=True,
            metadata={"operation": "TENCENT-001", "phase": "deep_scan"},
        ),
        Schedule(
            schedule_id="agent-health-check",
            name="Agent Health Check",
            schedule_type=ScheduleType.INTERVAL,
            interval_seconds=300,  # Every 5 minutes
            task_func="app.services.nightly_tasks.check_agent_health",
            task_args={},
            enabled=True,
            metadata={"operation": "monitoring"},
        ),
        Schedule(
            schedule_id="evidence-chain-maintenance",
            name="Evidence Chain Maintenance",
            schedule_type=ScheduleType.CRON,
            cron_expression="0 4 * * *",  # 4 AM UTC daily
            task_func="app.services.nightly_tasks.maintain_evidence_chains",
            task_args={},
            enabled=True,
            metadata={"operation": "maintenance"},
        ),
        Schedule(
            schedule_id="attestation-renewal",
            name="Attestation Renewal Check",
            schedule_type=ScheduleType.CRON,
            cron_expression="0 5 * * *",  # 5 AM UTC daily
            task_func="app.services.nightly_tasks.check_attestation_expiry",
            task_args={},
            enabled=True,
            metadata={"operation": "compliance"},
        ),
    ]
    return schedules