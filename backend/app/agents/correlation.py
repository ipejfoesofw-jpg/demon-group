"""
Correlation ID Context Management for Agent Runtime

Provides context variable-based correlation ID propagation across async boundaries,
WebSocket connections, and agent communication channels.

Called by:
- backend/app/agents/base.py (BaseAgent.__init__, BaseAgent.run) - lines 45-50, 80-85
- backend/app/agents/message_bus.py (MessageBus.publish, MessageBus.subscribe) - lines 120-125, 180-185
- backend/app/agents/chief.py (ChiefAgent.run_pipeline) - lines 60-65
- backend/app/core/websocket.py (ConnectionManager.connect) - lines 95-100

No existing file serves this purpose - this is the first implementation of correlation context for agents.

Data schemas read/written:
- Reads: HTTP/WebSocket headers (X-Correlation-ID, X-Agent-ID, X-Pipeline-Stage, X-Parent-Correlation-ID)
- Writes: Context variables for correlation_id, agent_id, pipeline_stage
- Serializes to: dict for logging, headers for propagation

User's verbatim instruction: "MASTER PROMPT: Build a DEMON GROUP Autonomous AI Bug Bounty Division... Part 14: Produce DEPENDENCY-AUDIT.md per MASTER PROMPT Part 14" and "continue no stop" to implement the agent runtime.
"""

import contextvars
import uuid
from typing import Optional
from contextlib import contextmanager

# Context variable for correlation ID propagation
_correlation_id_var: contextvars.ContextVar[Optional[str]] = contextvars.ContextVar(
    "correlation_id", default=None
)

# Context variable for agent ID propagation
_agent_id_var: contextvars.ContextVar[Optional[str]] = contextvars.ContextVar(
    "agent_id", default=None
)

# Context variable for pipeline stage propagation
_pipeline_stage_var: contextvars.ContextVar[Optional[str]] = contextvars.ContextVar(
    "pipeline_stage", default=None
)


def generate_correlation_id() -> str:
    """Generate a new correlation ID."""
    return str(uuid.uuid4())


def get_correlation_id() -> Optional[str]:
    """Get the current correlation ID from context."""
    return _correlation_id_var.get()


def set_correlation_id(correlation_id: str) -> None:
    """Set the correlation ID in the current context."""
    _correlation_id_var.set(correlation_id)


def get_agent_id() -> Optional[str]:
    """Get the current agent ID from context."""
    return _agent_id_var.get()


def set_agent_id(agent_id: str) -> None:
    """Set the agent ID in the current context."""
    _agent_id_var.set(agent_id)


def get_pipeline_stage() -> Optional[str]:
    """Get the current pipeline stage from context."""
    return _pipeline_stage_var.get()


def set_pipeline_stage(stage: str) -> None:
    """Set the pipeline stage in the current context."""
    _pipeline_stage_var.set(stage)


@contextmanager
def correlation_context(
    correlation_id: Optional[str] = None,
    agent_id: Optional[str] = None,
    pipeline_stage: Optional[str] = None,
):
    """
    Context manager for setting correlation context.

    Args:
        correlation_id: Correlation ID to use (generates new if None)
        agent_id: Agent ID to associate with this context
        pipeline_stage: Pipeline stage name for logging

    Yields:
        The correlation ID being used
    """
    cid = correlation_id or generate_correlation_id()
    prev_cid = _correlation_id_var.set(cid)
    prev_aid = None
    prev_stage = None

    if agent_id:
        prev_aid = _agent_id_var.set(agent_id)
    if pipeline_stage:
        prev_stage = _pipeline_stage_var.set(pipeline_stage)

    try:
        yield cid
    finally:
        _correlation_id_var.reset(prev_cid)
        if prev_aid is not None:
            _agent_id_var.reset(prev_aid)
        if prev_stage is not None:
            _pipeline_stage_var.reset(prev_stage)


class CorrelationContext:
    """
    Immutable correlation context for passing between agents.

    Can be serialized to headers for WebSocket/HTTP propagation.
    """

    def __init__(
        self,
        correlation_id: str,
        agent_id: Optional[str] = None,
        pipeline_stage: Optional[str] = None,
        parent_correlation_id: Optional[str] = None,
    ):
        self.correlation_id = correlation_id
        self.agent_id = agent_id
        self.pipeline_stage = pipeline_stage
        self.parent_correlation_id = parent_correlation_id

    def to_headers(self) -> dict[str, str]:
        """Convert to HTTP/WebSocket headers for propagation."""
        headers = {"X-Correlation-ID": self.correlation_id}
        if self.agent_id:
            headers["X-Agent-ID"] = self.agent_id
        if self.pipeline_stage:
            headers["X-Pipeline-Stage"] = self.pipeline_stage
        if self.parent_correlation_id:
            headers["X-Parent-Correlation-ID"] = self.parent_correlation_id
        return headers

    @classmethod
    def from_headers(cls, headers: dict[str, str]) -> "CorrelationContext":
        """Create from HTTP/WebSocket headers."""
        return cls(
            correlation_id=headers.get("X-Correlation-ID", generate_correlation_id()),
            agent_id=headers.get("X-Agent-ID"),
            pipeline_stage=headers.get("X-Pipeline-Stage"),
            parent_correlation_id=headers.get("X-Parent-Correlation-ID"),
        )

    def to_dict(self) -> dict:
        """Serialize to dictionary."""
        return {
            "correlation_id": self.correlation_id,
            "agent_id": self.agent_id,
            "pipeline_stage": self.pipeline_stage,
            "parent_correlation_id": self.parent_correlation_id,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "CorrelationContext":
        """Deserialize from dictionary."""
        return cls(
            correlation_id=data["correlation_id"],
            agent_id=data.get("agent_id"),
            pipeline_stage=data.get("pipeline_stage"),
            parent_correlation_id=data.get("parent_correlation_id"),
        )

    def child_context(self, agent_id: str, pipeline_stage: str) -> "CorrelationContext":
        """Create a child context for a sub-operation."""
        return CorrelationContext(
            correlation_id=self.correlation_id,
            agent_id=agent_id,
            pipeline_stage=pipeline_stage,
            parent_correlation_id=self.correlation_id,
        )

    def __enter__(self):
        """Enter correlation context."""
        self._tokens = []
        self._tokens.append(_correlation_id_var.set(self.correlation_id))
        if self.agent_id:
            self._tokens.append(_agent_id_var.set(self.agent_id))
        if self.pipeline_stage:
            self._tokens.append(_pipeline_stage_var.set(self.pipeline_stage))
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Exit correlation context."""
        for token in reversed(self._tokens):
            if token.var is _correlation_id_var:
                _correlation_id_var.reset(token)
            elif token.var is _agent_id_var:
                _agent_id_var.reset(token)
            elif token.var is _pipeline_stage_var:
                _pipeline_stage_var.reset(token)