"""Task and workflow models."""
import enum
from datetime import datetime, timezone
from typing import Optional, List, Dict, Any
from uuid import uuid4

from sqlalchemy import (
    String,
    Text,
    DateTime,
    ForeignKey,
    Enum as SQLEnum,
    Index,
    Integer,
    Float,
    JSON,
    ARRAY,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class TaskStatus(str, enum.Enum):
    """Task lifecycle status."""
    PENDING = "pending"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    REVIEW = "review"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TaskPriority(str, enum.Enum):
    """Task priority."""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    CRITICAL = "critical"


class Task(Base):
    """Task definition and tracking."""
    __tablename__ = "tasks"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    # Organization
    organization_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)

    # Task Definition
    description: Mapped[str] = mapped_column(Text, nullable=False)
    objective: Mapped[str] = mapped_column(Text, nullable=False)
    priority: Mapped[TaskPriority] = mapped_column(SQLEnum(TaskPriority), default=TaskPriority.NORMAL, nullable=False)

    # Assignment
    assigned_agent_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("agents.id", ondelete="SET NULL"), nullable=True)
    required_skills: Mapped[List[uuid4]] = mapped_column(ARRAY(UUID(as_uuid=True)), default=list, nullable=False)

    # Input/Output
    input_data: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    expected_output: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    result: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Permissions & Constraints
    permissions: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    deadline: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    max_cost_usd: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    actual_cost_usd: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    # Hierarchy
    parent_task_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("tasks.id", ondelete="SET NULL"), nullable=True)

    # Status
    status: Mapped[TaskStatus] = mapped_column(SQLEnum(TaskStatus), default=TaskStatus.PENDING, nullable=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    assigned_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    assigned_agent: Mapped[Optional["Agent"]] = relationship(foreign_keys=[assigned_agent_id])
    parent_task: Mapped[Optional["Task"]] = relationship(remote_side=[id], back_populates="subtasks")
    subtasks: Mapped[List["Task"]] = relationship(back_populates="parent_task", cascade="all, delete-orphan")
    assignments: Mapped[List["TaskAssignment"]] = relationship(back_populates="task", cascade="all, delete-orphan")
    events: Mapped[List["TaskEvent"]] = relationship(back_populates="task", cascade="all, delete-orphan")

    # Indexes
    __table_args__ = (
        Index("ix_tasks_status_priority", "status", "priority"),
        Index("ix_tasks_agent_status", "assigned_agent_id", "status"),
        Index("ix_tasks_parent", "parent_task_id"),
        Index("ix_tasks_created", "created_at"),
    )


class TaskAssignment(Base):
    """Task assignment to agent (for reassignment tracking)."""
    __tablename__ = "task_assignments"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    task_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    agent_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("agents.id", ondelete="CASCADE"), nullable=False)

    # Assignment Details
    assigned_by: Mapped[str] = mapped_column(String(50), default="chief-agent", nullable=False)
    reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Status
    is_current: Mapped[bool] = mapped_column(default=True, nullable=False)
    completed: Mapped[bool] = mapped_column(default=False, nullable=False)

    # Timestamps
    assigned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    task: Mapped["Task"] = relationship(back_populates="assignments")
    agent: Mapped["Agent"] = relationship(back_populates="task_assignments")

    # Indexes
    __table_args__ = (
        Index("ix_task_assignments_task_current", "task_id", "is_current"),
        Index("ix_task_assignments_agent", "agent_id"),
    )


class TaskEvent(Base):
    """Task event for audit trail."""
    __tablename__ = "task_events"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    task_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)

    # Event Details
    event_type: Mapped[str] = mapped_column(String(50), nullable=False)  # created, assigned, started, progress, completed, failed, reassigned
    actor: Mapped[str] = mapped_column(String(100), nullable=False)  # agent_id, user_id, or "system"
    message: Mapped[str] = mapped_column(Text, nullable=False)
    event_metadata: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    task: Mapped["Task"] = relationship(back_populates="events")

    # Indexes
    __table_args__ = (
        Index("ix_task_events_task_time", "task_id", "created_at"),
    )