"""
Structured logging configuration for TrustGuard AI.

Provides JSON-formatted logging with correlation ID propagation,
context managers, and agent-aware logging utilities.
"""
import json
import logging
import logging.config
import sys
import uuid
import time
from contextvars import ContextVar
from datetime import datetime, timezone
from typing import Any, Dict, Optional, Union, Callable
from dataclasses import dataclass, field, asdict
from functools import wraps
import asyncio
import traceback


# Context variables for correlation ID propagation
correlation_id_var: ContextVar[Optional[str]] = ContextVar("correlation_id", default=None)
request_id_var: ContextVar[Optional[str]] = ContextVar("request_id", default=None)
trace_id_var: ContextVar[Optional[str]] = ContextVar("trace_id", default=None)
span_id_var: ContextVar[Optional[str]] = ContextVar("span_id", default=None)
job_id_var: ContextVar[Optional[str]] = ContextVar("job_id", default=None)
agent_id_var: ContextVar[Optional[str]] = ContextVar("agent_id", default=None)
user_id_var: ContextVar[Optional[str]] = ContextVar("user_id", default=None)
org_id_var: ContextVar[Optional[str]] = ContextVar("org_id", default=None)
extra_fields_var: ContextVar[Dict[str, Any]] = ContextVar("extra_fields", default={})


@dataclass
class LogContext:
    """Structured log context that can be serialized to JSON."""
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    level: str = "INFO"
    logger: str = ""
    message: str = ""
    correlation_id: Optional[str] = None
    request_id: Optional[str] = None
    trace_id: Optional[str] = None
    span_id: Optional[str] = None
    job_id: Optional[str] = None
    agent_id: Optional[str] = None
    user_id: Optional[str] = None
    organization_id: Optional[str] = None
    extra_fields: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary, excluding None values."""
        result = {}
        for key, value in asdict(self).items():
            if value is not None and value != "":
                result[key] = value
        return result

    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), separators=(',', ':'), default=str)


class JSONFormatter(logging.Formatter):
    """JSON formatter for structured logging."""

    def format(self, record: logging.LogRecord) -> str:
        # Build base log context from context variables
        context = LogContext(
            timestamp=datetime.now(timezone.utc).isoformat(),
            level=record.levelname,
            logger=record.name,
            message=record.getMessage(),
            correlation_id=correlation_id_var.get(),
            request_id=request_id_var.get(),
            trace_id=trace_id_var.get(),
            span_id=span_id_var.get(),
            job_id=job_id_var.get(),
            agent_id=agent_id_var.get(),
            user_id=user_id_var.get(),
            organization_id=org_id_var.get(),
            extra_fields=extra_fields_var.get() or {},
        )

        # Add any extra fields from the log record
        if hasattr(record, "extra_fields") and record.extra_fields:
            context.extra_fields.update(record.extra_fields)

        # Add performance fields if present
        for perf_field in ["duration_ms", "db_duration_ms", "external_api_duration_ms", "query_count"]:
            if hasattr(record, perf_field):
                context.extra_fields[perf_field] = getattr(record, perf_field)

        # Add exception info if present
        if record.exc_info:
            context.extra_fields["exception"] = self.formatException(record.exc_info)
            context.extra_fields["exception_type"] = record.exc_info[0].__name__ if record.exc_info[0] else None

        # Add stack info if present
        if record.stack_info:
            context.extra_fields["stack_info"] = record.stack_info

        return context.to_json()


class ContextFilter(logging.Filter):
    """Filter that adds context variables to log records."""

    def filter(self, record: logging.LogRecord) -> bool:
        # Add context variables as attributes to the record
        record.correlation_id = correlation_id_var.get()
        record.request_id = request_id_var.get()
        record.trace_id = trace_id_var.get()
        record.span_id = span_id_var.get()
        record.job_id = job_id_var.get()
        record.agent_id = agent_id_var.get()
        record.user_id = user_id_var.get()
        record.organization_id = org_id_var.get()
        record.extra_fields = extra_fields_var.get() or {}
        return True


def generate_correlation_id() -> str:
    """Generate a new correlation ID."""
    return str(uuid.uuid4())


def generate_request_id() -> str:
    """Generate a new request ID."""
    return str(uuid.uuid4())


def generate_trace_id() -> str:
    """Generate a new trace ID (32 hex chars for W3C traceparent compatibility)."""
    return uuid.uuid4().hex


def generate_span_id() -> str:
    """Generate a new span ID (16 hex chars for W3C traceparent compatibility)."""
    return uuid.uuid4().hex[:16]


def get_correlation_id() -> Optional[str]:
    """Get the current correlation ID."""
    return correlation_id_var.get()


def set_correlation_id(correlation_id: str) -> None:
    """Set the correlation ID in the current context."""
    correlation_id_var.set(correlation_id)


def get_request_id() -> Optional[str]:
    """Get the current request ID."""
    return request_id_var.get()


def set_request_id(request_id: str) -> None:
    """Set the request ID in the current context."""
    request_id_var.set(request_id)


def get_trace_id() -> Optional[str]:
    """Get the current trace ID."""
    return trace_id_var.get()


def set_trace_id(trace_id: str) -> None:
    """Set the trace ID in the current context."""
    trace_id_var.set(trace_id)


def get_span_id() -> Optional[str]:
    """Get the current span ID."""
    return span_id_var.get()


def set_span_id(span_id: str) -> None:
    """Set the span ID in the current context."""
    span_id_var.set(span_id)


def get_job_id() -> Optional[str]:
    """Get the current job ID."""
    return job_id_var.get()


def set_job_id(job_id: str) -> None:
    """Set the job ID in the current context."""
    job_id_var.set(job_id)


def get_agent_id() -> Optional[str]:
    """Get the current agent ID."""
    return agent_id_var.get()


def set_agent_id(agent_id: str) -> None:
    """Set the agent ID in the current context."""
    agent_id_var.set(agent_id)


def get_user_id() -> Optional[str]:
    """Get the current user ID."""
    return user_id_var.get()


def set_user_id(user_id: str) -> None:
    """Set the user ID in the current context."""
    user_id_var.set(user_id)


def get_org_id() -> Optional[str]:
    """Get the current organization ID."""
    return org_id_var.get()


def set_org_id(org_id: str) -> None:
    """Set the organization ID in the current context."""
    org_id_var.set(org_id)


def get_extra_fields() -> Dict[str, Any]:
    """Get the current extra fields."""
    return extra_fields_var.get() or {}


def set_extra_fields(fields: Dict[str, Any]) -> None:
    """Set extra fields in the current context."""
    extra_fields_var.set(fields)


def add_extra_field(key: str, value: Any) -> None:
    """Add a single extra field to the current context."""
    current = extra_fields_var.get() or {}
    current[key] = value
    extra_fields_var.set(current)


def clear_extra_fields() -> None:
    """Clear all extra fields in the current context."""
    extra_fields_var.set({})


class CorrelationContext:
    """
    Context manager for correlation ID propagation.

    Usage:
        with CorrelationContext(correlation_id="abc-123", job_id="job-456", agent_id="agent-1"):
            logger.info("Processing job")
            # All logs within this context will have the correlation ID
    """

    def __init__(
        self,
        correlation_id: Optional[str] = None,
        request_id: Optional[str] = None,
        trace_id: Optional[str] = None,
        span_id: Optional[str] = None,
        job_id: Optional[str] = None,
        agent_id: Optional[str] = None,
        user_id: Optional[str] = None,
        org_id: Optional[str] = None,
        extra_fields: Optional[Dict[str, Any]] = None,
    ):
        self.correlation_id = correlation_id or generate_correlation_id()
        self.request_id = request_id or generate_request_id()
        self.trace_id = trace_id or generate_trace_id()
        self.span_id = span_id or generate_span_id()
        self.job_id = job_id
        self.agent_id = agent_id
        self.user_id = user_id
        self.org_id = org_id
        self.extra_fields = extra_fields or {}

        # Store previous values for restoration
        self._prev_correlation_id: Optional[str] = None
        self._prev_request_id: Optional[str] = None
        self._prev_trace_id: Optional[str] = None
        self._prev_span_id: Optional[str] = None
        self._prev_job_id: Optional[str] = None
        self._prev_agent_id: Optional[str] = None
        self._prev_user_id: Optional[str] = None
        self._prev_org_id: Optional[str] = None
        self._prev_extra_fields: Dict[str, Any] = {}

    def __enter__(self) -> "CorrelationContext":
        # Save previous values
        self._prev_correlation_id = correlation_id_var.get()
        self._prev_request_id = request_id_var.get()
        self._prev_trace_id = trace_id_var.get()
        self._prev_span_id = span_id_var.get()
        self._prev_job_id = job_id_var.get()
        self._prev_agent_id = agent_id_var.get()
        self._prev_user_id = user_id_var.get()
        self._prev_org_id = org_id_var.get()
        self._prev_extra_fields = extra_fields_var.get() or {}

        # Set new values
        correlation_id_var.set(self.correlation_id)
        request_id_var.set(self.request_id)
        trace_id_var.set(self.trace_id)
        span_id_var.set(self.span_id)
        if self.job_id:
            job_id_var.set(self.job_id)
        if self.agent_id:
            agent_id_var.set(self.agent_id)
        if self.user_id:
            user_id_var.set(self.user_id)
        if self.org_id:
            org_id_var.set(self.org_id)
        if self.extra_fields:
            extra_fields_var.set(self.extra_fields)

        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self._restore_context()

    async def __aenter__(self) -> "CorrelationContext":
        """Async context manager entry."""
        return self.__enter__()

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """Async context manager exit."""
        self._restore_context()

    def _restore_context(self) -> None:
        # Restore previous values
        if self._prev_correlation_id is not None:
            correlation_id_var.set(self._prev_correlation_id)
        else:
            correlation_id_var.set(None)

        if self._prev_request_id is not None:
            request_id_var.set(self._prev_request_id)
        else:
            request_id_var.set(None)

        if self._prev_trace_id is not None:
            trace_id_var.set(self._prev_trace_id)
        else:
            trace_id_var.set(None)

        if self._prev_span_id is not None:
            span_id_var.set(self._prev_span_id)
        else:
            span_id_var.set(None)

        if self._prev_job_id is not None:
            job_id_var.set(self._prev_job_id)
        else:
            job_id_var.set(None)

        if self._prev_agent_id is not None:
            agent_id_var.set(self._prev_agent_id)
        else:
            agent_id_var.set(None)

        if self._prev_user_id is not None:
            user_id_var.set(self._prev_user_id)
        else:
            user_id_var.set(None)

        if self._prev_org_id is not None:
            org_id_var.set(self._prev_org_id)
        else:
            org_id_var.set(None)

        if self._prev_extra_fields:
            extra_fields_var.set(self._prev_extra_fields)
        else:
            extra_fields_var.set({})


class AgentLogger:
    """
    Logger wrapper for agents that automatically includes agent context.

    Usage:
        logger = AgentLogger("my_agent", agent_id="c2pa_verifier")
        logger.info("Starting verification", extra={"media_id": "123"})
    """

    def __init__(
        self,
        name: str,
        agent_id: Optional[str] = None,
        logger: Optional[logging.Logger] = None,
    ):
        self.name = name
        self.agent_id = agent_id
        self._logger = logger or logging.getLogger(name)

    def _log(self, level: int, message: str, **kwargs) -> None:
        """Internal log method that adds agent context."""
        extra = kwargs.pop("extra", {})
        if self.agent_id:
            extra["agent_id"] = self.agent_id
        if extra:
            # Merge with existing extra_fields
            current_extra = extra_fields_var.get() or {}
            merged = {**current_extra, **extra}
            extra_fields_var.set(merged)

        try:
            self._logger.log(level, message, extra={"extra_fields": extra} if extra else {})
        finally:
            # Restore previous extra_fields
            current_extra = extra_fields_var.get() or {}
            for key in extra:
                if key in current_extra:
                    del current_extra[key]
            if current_extra:
                extra_fields_var.set(current_extra)
            else:
                extra_fields_var.set({})

    def debug(self, message: str, **kwargs) -> None:
        self._log(logging.DEBUG, message, **kwargs)

    def info(self, message: str, **kwargs) -> None:
        self._log(logging.INFO, message, **kwargs)

    def warning(self, message: str, **kwargs) -> None:
        self._log(logging.WARNING, message, **kwargs)

    def error(self, message: str, **kwargs) -> None:
        self._log(logging.ERROR, message, **kwargs)

    def critical(self, message: str, **kwargs) -> None:
        self._log(logging.CRITICAL, message, **kwargs)

    def exception(self, message: str, **kwargs) -> None:
        kwargs["exc_info"] = True
        self._log(logging.ERROR, message, **kwargs)


# Structured loggers for specific domains
class AuthLogger:
    """Structured logger for authentication events."""

    def __init__(self):
        self._logger = logging.getLogger("auth")

    def login(self, user_id: str, org_id: str, success: bool, ip: str = None, user_agent: str = None, **extra) -> None:
        """Log login attempt."""
        self._logger.info(
            "User login attempt",
            extra={
                "event_type": "login",
                "user_id": user_id,
                "organization_id": org_id,
                "success": success,
                "ip": ip,
                "user_agent": user_agent,
                **extra
            }
        )

    def logout(self, user_id: str, org_id: str, **extra) -> None:
        """Log logout."""
        self._logger.info(
            "User logout",
            extra={
                "event_type": "logout",
                "user_id": user_id,
                "organization_id": org_id,
                **extra
            }
        )

    def token_refresh(self, user_id: str, org_id: str, success: bool, **extra) -> None:
        """Log token refresh."""
        self._logger.info(
            "Token refresh",
            extra={
                "event_type": "token_refresh",
                "user_id": user_id,
                "organization_id": org_id,
                "success": success,
                **extra
            }
        )

    def password_change(self, user_id: str, org_id: str, success: bool, **extra) -> None:
        """Log password change."""
        self._logger.info(
            "Password change",
            extra={
                "event_type": "password_change",
                "user_id": user_id,
                "organization_id": org_id,
                "success": success,
                **extra
            }
        )

    def mfa_event(self, user_id: str, org_id: str, event: str, success: bool, **extra) -> None:
        """Log MFA event (enable, disable, verify)."""
        self._logger.info(
            f"MFA {event}",
            extra={
                "event_type": f"mfa_{event}",
                "user_id": user_id,
                "organization_id": org_id,
                "success": success,
                **extra
            }
        )


class AgentsLogger:
    """Structured logger for agent operations."""

    def __init__(self):
        self._logger = logging.getLogger("agents")

    def task_started(self, agent_id: str, task_id: str, task_type: str, **extra) -> None:
        """Log task started."""
        self._logger.info(
            "Agent task started",
            extra={
                "event_type": "task_started",
                "agent_id": agent_id,
                "task_id": task_id,
                "task_type": task_type,
                **extra
            }
        )

    def task_completed(self, agent_id: str, task_id: str, duration_ms: float, success: bool, **extra) -> None:
        """Log task completed."""
        self._logger.info(
            "Agent task completed",
            extra={
                "event_type": "task_completed",
                "agent_id": agent_id,
                "task_id": task_id,
                "duration_ms": duration_ms,
                "success": success,
                **extra
            }
        )

    def task_failed(self, agent_id: str, task_id: str, error: str, duration_ms: float, **extra) -> None:
        """Log task failed."""
        self._logger.error(
            "Agent task failed",
            extra={
                "event_type": "task_failed",
                "agent_id": agent_id,
                "task_id": task_id,
                "error": error,
                "duration_ms": duration_ms,
                **extra
            }
        )

    def agent_started(self, agent_id: str, agent_type: str, **extra) -> None:
        """Log agent started."""
        self._logger.info(
            "Agent started",
            extra={
                "event_type": "agent_started",
                "agent_id": agent_id,
                "agent_type": agent_type,
                **extra
            }
        )

    def agent_stopped(self, agent_id: str, agent_type: str, **extra) -> None:
        """Log agent stopped."""
        self._logger.info(
            "Agent stopped",
            extra={
                "event_type": "agent_stopped",
                "agent_id": agent_id,
                "agent_type": agent_type,
                **extra
            }
        )

    def message_sent(self, from_agent: str, to_agent: str, message_type: str, **extra) -> None:
        """Log inter-agent message."""
        self._logger.debug(
            "Inter-agent message sent",
            extra={
                "event_type": "message_sent",
                "from_agent": from_agent,
                "to_agent": to_agent,
                "message_type": message_type,
                **extra
            }
        )


class PipelineLogger:
    """Structured logger for pipeline operations."""

    def __init__(self):
        self._logger = logging.getLogger("pipeline")

    def job_queued(self, job_id: str, media_id: str, media_type: str, priority: int, **extra) -> None:
        """Log job queued."""
        self._logger.info(
            "Pipeline job queued",
            extra={
                "event_type": "job_queued",
                "job_id": job_id,
                "media_id": media_id,
                "media_type": media_type,
                "priority": priority,
                **extra
            }
        )

    def job_started(self, job_id: str, **extra) -> None:
        """Log job started."""
        self._logger.info(
            "Pipeline job started",
            extra={
                "event_type": "job_started",
                "job_id": job_id,
                **extra
            }
        )

    def job_completed(self, job_id: str, duration_ms: float, result: Dict[str, Any], **extra) -> None:
        """Log job completed."""
        self._logger.info(
            "Pipeline job completed",
            extra={
                "event_type": "job_completed",
                "job_id": job_id,
                "duration_ms": duration_ms,
                "result": result,
                **extra
            }
        )

    def job_failed(self, job_id: str, error: str, duration_ms: float, **extra) -> None:
        """Log job failed."""
        self._logger.error(
            "Pipeline job failed",
            extra={
                "event_type": "job_failed",
                "job_id": job_id,
                "error": error,
                "duration_ms": duration_ms,
                **extra
            }
        )

    def stage_started(self, job_id: str, stage: str, agent_id: str, **extra) -> None:
        """Log pipeline stage started."""
        self._logger.info(
            "Pipeline stage started",
            extra={
                "event_type": "stage_started",
                "job_id": job_id,
                "stage": stage,
                "agent_id": agent_id,
                **extra
            }
        )

    def stage_completed(self, job_id: str, stage: str, agent_id: str, duration_ms: float, **extra) -> None:
        """Log pipeline stage completed."""
        self._logger.info(
            "Pipeline stage completed",
            extra={
                "event_type": "stage_completed",
                "job_id": job_id,
                "stage": stage,
                "agent_id": agent_id,
                "duration_ms": duration_ms,
                **extra
            }
        )


class BoardroomLogger:
    """Structured logger for boardroom operations."""

    def __init__(self):
        self._logger = logging.getLogger("boardroom")

    def session_created(self, session_id: str, topic: str, advisors: list, **extra) -> None:
        """Log boardroom session created."""
        self._logger.info(
            "Boardroom session created",
            extra={
                "event_type": "session_created",
                "session_id": session_id,
                "topic": topic,
                "advisors": advisors,
                **extra
            }
        )

    def vote_cast(self, session_id: str, advisor_id: str, vote: str, rationale: str = None, **extra) -> None:
        """Log vote cast."""
        self._logger.info(
            "Boardroom vote cast",
            extra={
                "event_type": "vote_cast",
                "session_id": session_id,
                "advisor_id": advisor_id,
                "vote": vote,
                "rationale": rationale,
                **extra
            }
        )

    def decision_reached(self, session_id: str, decision: str, vote_breakdown: Dict[str, int], **extra) -> None:
        """Log decision reached."""
        self._logger.info(
            "Boardroom decision reached",
            extra={
                "event_type": "decision_reached",
                "session_id": session_id,
                "decision": decision,
                "vote_breakdown": vote_breakdown,
                **extra
            }
        )

    def cross_examination(self, session_id: str, from_advisor: str, to_advisor: str, question: str, **extra) -> None:
        """Log cross-examination."""
        self._logger.info(
            "Boardroom cross-examination",
            extra={
                "event_type": "cross_examination",
                "session_id": session_id,
                "from_advisor": from_advisor,
                "to_advisor": to_advisor,
                "question": question,
                **extra
            }
        )


class WebSocketLogger:
    """Structured logger for WebSocket operations."""

    def __init__(self):
        self._logger = logging.getLogger("websocket")

    def connection_open(self, connection_id: str, user_id: str, org_id: str, **extra) -> None:
        """Log WebSocket connection opened."""
        self._logger.info(
            "WebSocket connection opened",
            extra={
                "event_type": "connection_open",
                "connection_id": connection_id,
                "user_id": user_id,
                "organization_id": org_id,
                **extra
            }
        )

    def connection_close(self, connection_id: str, reason: str = None, **extra) -> None:
        """Log WebSocket connection closed."""
        self._logger.info(
            "WebSocket connection closed",
            extra={
                "event_type": "connection_close",
                "connection_id": connection_id,
                "reason": reason,
                **extra
            }
        )

    def message_received(self, connection_id: str, message_type: str, **extra) -> None:
        """Log WebSocket message received."""
        self._logger.debug(
            "WebSocket message received",
            extra={
                "event_type": "message_received",
                "connection_id": connection_id,
                "message_type": message_type,
                **extra
            }
        )

    def message_sent(self, connection_id: str, message_type: str, **extra) -> None:
        """Log WebSocket message sent."""
        self._logger.debug(
            "WebSocket message sent",
            extra={
                "event_type": "message_sent",
                "connection_id": connection_id,
                "message_type": message_type,
                **extra
            }
        )

    def subscription(self, connection_id: str, channels: list, **extra) -> None:
        """Log WebSocket subscription."""
        self._logger.info(
            "WebSocket subscription",
            extra={
                "event_type": "subscription",
                "connection_id": connection_id,
                "channels": channels,
                **extra
            }
        )


class SecurityLogger:
    """Structured logger for security events."""

    def __init__(self):
        self._logger = logging.getLogger("security")

    def unauthorized_access(self, ip: str, path: str, method: str, user_id: str = None, **extra) -> None:
        """Log unauthorized access attempt."""
        self._logger.warning(
            "Unauthorized access attempt",
            extra={
                "event_type": "unauthorized_access",
                "ip": ip,
                "path": path,
                "method": method,
                "user_id": user_id,
                **extra
            }
        )

    def forbidden_access(self, user_id: str, org_id: str, path: str, required_permission: str, **extra) -> None:
        """Log forbidden access attempt."""
        self._logger.warning(
            "Forbidden access attempt",
            extra={
                "event_type": "forbidden_access",
                "user_id": user_id,
                "organization_id": org_id,
                "path": path,
                "required_permission": required_permission,
                **extra
            }
        )

    def rate_limit_exceeded(self, ip: str, path: str, limit: int, window: str, **extra) -> None:
        """Log rate limit exceeded."""
        self._logger.warning(
            "Rate limit exceeded",
            extra={
                "event_type": "rate_limit_exceeded",
                "ip": ip,
                "path": path,
                "limit": limit,
                "window": window,
                **extra
            }
        )

    def suspicious_activity(self, user_id: str, org_id: str, activity: str, details: Dict[str, Any], **extra) -> None:
        """Log suspicious activity."""
        self._logger.error(
            "Suspicious activity detected",
            extra={
                "event_type": "suspicious_activity",
                "user_id": user_id,
                "organization_id": org_id,
                "activity": activity,
                "details": details,
                **extra
            }
        )

    def api_key_used(self, key_prefix: str, org_id: str, path: str, **extra) -> None:
        """Log API key usage."""
        self._logger.info(
            "API key used",
            extra={
                "event_type": "api_key_used",
                "key_prefix": key_prefix,
                "organization_id": org_id,
                "path": path,
                **extra
            }
        )

    def csrf_failure(self, ip: str, path: str, **extra) -> None:
        """Log CSRF token failure."""
        self._logger.warning(
            "CSRF token validation failed",
            extra={
                "event_type": "csrf_failure",
                "ip": ip,
                "path": path,
                **extra
            }
        )


class AuditLogger:
    """Structured logger for audit events."""

    def __init__(self):
        self._logger = logging.getLogger("audit")

    def data_access(self, user_id: str, org_id: str, resource_type: str, resource_id: str, action: str, **extra) -> None:
        """Log data access."""
        self._logger.info(
            "Data access",
            extra={
                "event_type": "data_access",
                "user_id": user_id,
                "organization_id": org_id,
                "resource_type": resource_type,
                "resource_id": resource_id,
                "action": action,  # read, write, delete, export
                **extra
            }
        )

    def admin_action(self, user_id: str, org_id: str, action: str, target_type: str, target_id: str, details: Dict[str, Any] = None, **extra) -> None:
        """Log admin action."""
        self._logger.info(
            "Admin action",
            extra={
                "event_type": "admin_action",
                "user_id": user_id,
                "organization_id": org_id,
                "action": action,
                "target_type": target_type,
                "target_id": target_id,
                "details": details or {},
                **extra
            }
        )

    def config_change(self, user_id: str, org_id: str, config_key: str, old_value: Any, new_value: Any, **extra) -> None:
        """Log configuration change."""
        self._logger.info(
            "Configuration changed",
            extra={
                "event_type": "config_change",
                "user_id": user_id,
                "organization_id": org_id,
                "config_key": config_key,
                "old_value": str(old_value) if old_value is not None else None,
                "new_value": str(new_value) if new_value is not None else None,
                **extra
            }
        )

    def permission_change(self, user_id: str, org_id: str, target_user_id: str, old_permissions: list, new_permissions: list, **extra) -> None:
        """Log permission change."""
        self._logger.info(
            "Permissions changed",
            extra={
                "event_type": "permission_change",
                "user_id": user_id,
                "organization_id": org_id,
                "target_user_id": target_user_id,
                "old_permissions": old_permissions,
                "new_permissions": new_permissions,
                **extra
            }
        )

    def security_event(self, event_type: str, severity: str, user_id: str = None, org_id: str = None, details: Dict[str, Any] = None, **extra) -> None:
        """Log security event."""
        level = logging.WARNING if severity in ("low", "medium") else logging.ERROR
        self._logger.log(
            level,
            f"Security event: {event_type}",
            extra={
                "event_type": "security_event",
                "security_event_type": event_type,
                "severity": severity,
                "user_id": user_id,
                "organization_id": org_id,
                "details": details or {},
                **extra
            }
        )


class PerformanceLogger:
    """Structured logger for performance metrics."""

    def __init__(self):
        self._logger = logging.getLogger("performance")

    def request_duration(self, path: str, method: str, duration_ms: float, status_code: int, **extra) -> None:
        """Log HTTP request duration."""
        self._logger.info(
            "HTTP request completed",
            extra={
                "event_type": "request_duration",
                "path": path,
                "method": method,
                "duration_ms": duration_ms,
                "status_code": status_code,
                **extra
            }
        )

    def db_query(self, query_type: str, table: str, duration_ms: float, rows_affected: int = None, **extra) -> None:
        """Log database query duration."""
        self._logger.debug(
            "Database query executed",
            extra={
                "event_type": "db_query",
                "query_type": query_type,  # select, insert, update, delete
                "table": table,
                "duration_ms": duration_ms,
                "rows_affected": rows_affected,
                **extra
            }
        )

    def external_api_call(self, provider: str, endpoint: str, duration_ms: float, status_code: int = None, success: bool = True, **extra) -> None:
        """Log external API call."""
        self._logger.info(
            "External API call",
            extra={
                "event_type": "external_api_call",
                "provider": provider,
                "endpoint": endpoint,
                "duration_ms": duration_ms,
                "status_code": status_code,
                "success": success,
                **extra
            }
        )

    def cache_operation(self, operation: str, key: str, duration_ms: float, hit: bool = None, **extra) -> None:
        """Log cache operation."""
        self._logger.debug(
            "Cache operation",
            extra={
                "event_type": "cache_operation",
                "operation": operation,  # get, set, delete, invalidate
                "key": key,
                "duration_ms": duration_ms,
                "hit": hit,
                **extra
            }
        )


# Global logger instances
auth_logger = AuthLogger()
agents_logger = AgentsLogger()
pipeline_logger = PipelineLogger()
boardroom_logger = BoardroomLogger()
websocket_logger = WebSocketLogger()
security_logger = SecurityLogger()
audit_logger = AuditLogger()
performance_logger = PerformanceLogger()


def setup_logging(
    level: str = "INFO",
    format_type: str = "json",
    log_file: Optional[str] = None,
    log_rotation: str = "daily",
    log_retention_days: int = 30,
    max_file_size_mb: int = 100,
    enable_aggregator: bool = True,
) -> None:
    """
    Configure structured logging for the application.

    Args:
        level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        format_type: Output format ("json" or "console")
        log_file: Optional file path for log output
        log_rotation: Rotation policy ("daily", "hourly", "size")
        log_retention_days: Number of days to retain logs
        max_file_size_mb: Maximum file size before rotation (for size-based rotation)
        enable_aggregator: Whether to enable in-memory log aggregator
    """
    # Clear existing handlers
    root_logger = logging.getLogger()
    root_logger.handlers.clear()

    # Set root level
    root_logger.setLevel(getattr(logging, level.upper()))

    # Create formatter
    if format_type == "json":
        formatter = JSONFormatter()
    else:
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    console_handler.addFilter(ContextFilter())
    root_logger.addHandler(console_handler)

    # File handler with rotation if specified
    if log_file:
        if log_rotation == "daily":
            from logging.handlers import TimedRotatingFileHandler
            file_handler = TimedRotatingFileHandler(
                log_file,
                when="midnight",
                interval=1,
                backupCount=log_retention_days,
                encoding="utf-8",
            )
        elif log_rotation == "hourly":
            from logging.handlers import TimedRotatingFileHandler
            file_handler = TimedRotatingFileHandler(
                log_file,
                when="H",
                interval=1,
                backupCount=log_retention_days * 24,
                encoding="utf-8",
            )
        elif log_rotation == "size":
            from logging.handlers import RotatingFileHandler
            file_handler = RotatingFileHandler(
                log_file,
                maxBytes=max_file_size_mb * 1024 * 1024,
                backupCount=log_retention_days,
                encoding="utf-8",
            )
        else:
            file_handler = logging.FileHandler(log_file, encoding="utf-8")

        file_handler.setFormatter(formatter)
        file_handler.addFilter(ContextFilter())
        root_logger.addHandler(file_handler)

    # Configure specific loggers
    logging.getLogger("uvicorn").setLevel(logging.INFO)
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("redis").setLevel(logging.WARNING)
    logging.getLogger("asyncio").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)

    # Add aggregating handler if enabled
    if enable_aggregator:
        add_aggregating_handler()


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance with the given name."""
    return logging.getLogger(name)


def get_agent_logger(name: str, agent_id: str) -> AgentLogger:
    """Get an agent-aware logger."""
    return AgentLogger(name, agent_id=agent_id)


# Log aggregation helper for dashboard
class LogAggregator:
    """
    In-memory log aggregator for dashboard log panel.

    Stores recent log entries in memory for querying via API.
    In production, this would connect to a log storage backend (Elasticsearch, Loki, etc.)
    """

    def __init__(self, max_entries: int = 10000):
        from collections import deque
        self.entries: deque = deque(maxlen=max_entries)
        self._lock = asyncio.Lock() if hasattr(asyncio, 'Lock') else None

    async def add_entry(self, entry: Dict[str, Any]) -> None:
        """Add a log entry to the aggregator."""
        if self._lock:
            async with self._lock:
                self.entries.append(entry)
        else:
            self.entries.append(entry)

    def query(
        self,
        limit: int = 100,
        level: Optional[str] = None,
        logger: Optional[str] = None,
        correlation_id: Optional[str] = None,
        request_id: Optional[str] = None,
        trace_id: Optional[str] = None,
        agent_id: Optional[str] = None,
        job_id: Optional[str] = None,
        user_id: Optional[str] = None,
        org_id: Optional[str] = None,
        since: Optional[str] = None,
        until: Optional[str] = None,
    ) -> list:
        """
        Query log entries with filters.

        Returns:
            List of log entries matching the filters, most recent first.
        """
        results = []
        for entry in reversed(self.entries):
            if len(results) >= limit:
                break

            # Apply filters
            if level and entry.get("level") != level.upper():
                continue
            if logger and entry.get("logger") != logger:
                continue
            if correlation_id and entry.get("correlation_id") != correlation_id:
                continue
            if request_id and entry.get("request_id") != request_id:
                continue
            if trace_id and entry.get("trace_id") != trace_id:
                continue
            if agent_id and entry.get("agent_id") != agent_id:
                continue
            if job_id and entry.get("job_id") != job_id:
                continue
            if user_id and entry.get("user_id") != user_id:
                continue
            if org_id and entry.get("organization_id") != org_id:
                continue

            # Time range filters
            if since:
                entry_ts = entry.get("timestamp", "")
                if entry_ts < since:
                    continue
            if until:
                entry_ts = entry.get("timestamp", "")
                if entry_ts > until:
                    continue

            results.append(entry)

        return results

    def get_stats(self) -> Dict[str, Any]:
        """Get log statistics for dashboard."""
        from collections import Counter

        level_counts = Counter()
        logger_counts = Counter()
        agent_counts = Counter()

        for entry in self.entries:
            level_counts[entry.get("level", "UNKNOWN")] += 1
            logger_counts[entry.get("logger", "unknown")] += 1
            if agent_id := entry.get("agent_id"):
                agent_counts[agent_id] += 1

        return {
            "total_entries": len(self.entries),
            "levels": dict(level_counts),
            "loggers": dict(logger_counts.most_common(20)),
            "agents": dict(agent_counts.most_common(20)),
        }


# Global log aggregator instance
_log_aggregator: Optional[LogAggregator] = None


def get_log_aggregator() -> LogAggregator:
    """Get the global log aggregator instance."""
    global _log_aggregator
    if _log_aggregator is None:
        _log_aggregator = LogAggregator()
    return _log_aggregator


class AggregatingHandler(logging.Handler):
    """Logging handler that feeds entries to the log aggregator."""

    def emit(self, record: logging.LogRecord) -> None:
        try:
            # Parse the formatted message (which is JSON)
            msg = self.format(record)
            entry = json.loads(msg)
            aggregator = get_log_aggregator()
            # Use synchronous add for simplicity; in high-throughput scenarios,
            # consider a background queue
            aggregator.entries.append(entry)
        except Exception:
            # Don't let logging errors break the application
            pass


def add_aggregating_handler() -> None:
    """Add the aggregating handler to the root logger."""
    handler = AggregatingHandler()
    handler.setFormatter(JSONFormatter())
    handler.addFilter(ContextFilter())
    logging.getLogger().addHandler(handler)


# Decorators for automatic performance logging
def log_performance(logger_name: str = "performance"):
    """Decorator to log function execution time."""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            start = time.perf_counter()
            perf_logger = logging.getLogger(logger_name)
            try:
                result = await func(*args, **kwargs)
                duration_ms = (time.perf_counter() - start) * 1000
                perf_logger.info(
                    f"Function {func.__name__} completed",
                    extra={
                        "event_type": "function_duration",
                        "function": func.__name__,
                        "duration_ms": duration_ms,
                        "success": True,
                    }
                )
                return result
            except Exception as e:
                duration_ms = (time.perf_counter() - start) * 1000
                perf_logger.error(
                    f"Function {func.__name__} failed",
                    extra={
                        "event_type": "function_duration",
                        "function": func.__name__,
                        "duration_ms": duration_ms,
                        "success": False,
                        "error": str(e),
                    },
                    exc_info=True
                )
                raise

        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            start = time.perf_counter()
            perf_logger = logging.getLogger(logger_name)
            try:
                result = func(*args, **kwargs)
                duration_ms = (time.perf_counter() - start) * 1000
                perf_logger.info(
                    f"Function {func.__name__} completed",
                    extra={
                        "event_type": "function_duration",
                        "function": func.__name__,
                        "duration_ms": duration_ms,
                        "success": True,
                    }
                )
                return result
            except Exception as e:
                duration_ms = (time.perf_counter() - start) * 1000
                perf_logger.error(
                    f"Function {func.__name__} failed",
                    extra={
                        "event_type": "function_duration",
                        "function": func.__name__,
                        "duration_ms": duration_ms,
                        "success": False,
                        "error": str(e),
                    },
                    exc_info=True
                )
                raise

        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        return sync_wrapper
    return decorator


def log_db_query(query_type: str, table: str):
    """Decorator to log database query performance."""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            start = time.perf_counter()
            try:
                result = await func(*args, **kwargs)
                duration_ms = (time.perf_counter() - start) * 1000
                performance_logger.db_query(query_type, table, duration_ms)
                return result
            except Exception as e:
                duration_ms = (time.perf_counter() - start) * 1000
                performance_logger.db_query(query_type, table, duration_ms)
                raise

        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            start = time.perf_counter()
            try:
                result = func(*args, **kwargs)
                duration_ms = (time.perf_counter() - start) * 1000
                performance_logger.db_query(query_type, table, duration_ms)
                return result
            except Exception as e:
                duration_ms = (time.perf_counter() - start) * 1000
                performance_logger.db_query(query_type, table, duration_ms)
                raise

        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        return sync_wrapper
    return decorator


def log_external_api(provider: str, endpoint: str):
    """Decorator to log external API call performance."""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            start = time.perf_counter()
            try:
                result = await func(*args, **kwargs)
                duration_ms = (time.perf_counter() - start) * 1000
                status_code = getattr(result, "status_code", None) if hasattr(result, "status_code") else None
                performance_logger.external_api_call(provider, endpoint, duration_ms, status_code, True)
                return result
            except Exception as e:
                duration_ms = (time.perf_counter() - start) * 1000
                performance_logger.external_api_call(provider, endpoint, duration_ms, None, False)
                raise

        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            start = time.perf_counter()
            try:
                result = func(*args, **kwargs)
                duration_ms = (time.perf_counter() - start) * 1000
                status_code = getattr(result, "status_code", None) if hasattr(result, "status_code") else None
                performance_logger.external_api_call(provider, endpoint, duration_ms, status_code, True)
                return result
            except Exception as e:
                duration_ms = (time.perf_counter() - start) * 1000
                performance_logger.external_api_call(provider, endpoint, duration_ms, None, False)
                raise

        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        return sync_wrapper
    return decorator