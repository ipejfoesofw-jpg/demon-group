"""Agent and Department models."""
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
    UniqueConstraint,
    Integer,
    Float,
    JSON,
)
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class DepartmentName(str, enum.Enum):
    """Department names."""
    MANAGEMENT = "management"
    SECURITY = "security"
    IDENTITY = "identity"
    INTELLIGENCE = "intelligence"
    CUSTOMER = "customer"
    ENGINEERING = "engineering"
    MARKETING = "marketing"
    HR_SKILL_ACADEMY = "hr_skill_academy"
    FINANCE_OPERATIONS = "finance_operations"


class AgentStatus(str, enum.Enum):
    """Agent status for real-time tracking."""
    IDLE = "idle"
    WORKING = "working"
    THINKING = "thinking"
    MEETING = "meeting"
    LEARNING = "learning"
    INSTALLING_SKILL = "installing_skill"
    WAITING_APPROVAL = "waiting_approval"
    COMPLETED = "completed"
    FAILED = "failed"
    OFFLINE = "offline"


class Department(Base):
    """Department in the AI company."""
    __tablename__ = "departments"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    name: Mapped[DepartmentName] = mapped_column(SQLEnum(DepartmentName), unique=True, nullable=False)
    display_name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)

    # Organization
    organization_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)

    # Visual (for 3D town)
    building_name: Mapped[str] = mapped_column(String(100), nullable=False)
    building_position: Mapped[Dict[str, float]] = mapped_column(JSON, default=dict, nullable=False)  # x, y, z
    color: Mapped[str] = mapped_column(String(7), nullable=False)  # Hex color
    icon: Mapped[str] = mapped_column(String(50), nullable=False)  # Lucide icon name

    # Configuration
    max_agents: Mapped[int] = mapped_column(Integer, default=10, nullable=False)
    required_skills: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)

    # Status
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    agents: Mapped[List["Agent"]] = relationship(back_populates="department", cascade="all, delete-orphan")
    organization: Mapped["Organization"] = relationship(back_populates="departments")


class Agent(Base):
    """AI Employee / Agent."""
    __tablename__ = "agents"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    # Identity
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    role: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    organization_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    department_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("departments.id", ondelete="RESTRICT"), nullable=False)

    # Visual (for 3D town)
    emoji: Mapped[str] = mapped_column(String(10), nullable=False)
    color: Mapped[str] = mapped_column(String(7), nullable=False)  # Hex color
    position: Mapped[Dict[str, float]] = mapped_column(JSON, default=dict, nullable=False)  # x, y, z

    # LLM Configuration
    model: Mapped[str] = mapped_column(String(100), default="claude-sonnet-5-5", nullable=False)
    temperature: Mapped[float] = mapped_column(Float, default=0.2, nullable=False)
    max_tokens: Mapped[int] = mapped_column(Integer, default=8192, nullable=False)
    timeout_seconds: Mapped[int] = mapped_column(Integer, default=300, nullable=False)
    system_prompt: Mapped[str] = mapped_column(Text, nullable=False)

    # Permissions & Skills
    permissions: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    skill_ids: Mapped[List[uuid4]] = mapped_column(ARRAY(UUID(as_uuid=True)), default=list, nullable=False)

    # Runtime State
    status: Mapped[AgentStatus] = mapped_column(SQLEnum(AgentStatus), default=AgentStatus.IDLE, nullable=False)
    current_task_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("tasks.id", ondelete="SET NULL"), nullable=True)

    # Metrics
    metrics: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    # Lifecycle
    created_by: Mapped[str] = mapped_column(String(50), default="system", nullable=False)  # system | hr-manager | chief-agent
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )
    last_active_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    department: Mapped["Department"] = relationship(back_populates="agents")
    current_task: Mapped[Optional["Task"]] = relationship(foreign_keys=[current_task_id])
    assigned_skills: Mapped[List["AgentSkill"]] = relationship(back_populates="agent", cascade="all, delete-orphan")
    task_assignments: Mapped[List["TaskAssignment"]] = relationship(back_populates="agent", cascade="all, delete-orphan")

    # Indexes
    __table_args__ = (
        Index("ix_agents_department_status", "department_id", "status"),
        Index("ix_agents_active", "is_active", "status"),
    )


class AgentSkill(Base):
    """Agent-Skill assignment with proficiency."""
    __tablename__ = "agent_skills"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    agent_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("agents.id", ondelete="CASCADE"), nullable=False)
    skill_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("skills.id", ondelete="CASCADE"), nullable=False)

    # Proficiency
    proficiency_level: Mapped[str] = mapped_column(String(20), default="novice", nullable=False)  # novice, developing, competent, proficient, expert
    proficiency_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)  # 0.0 - 1.0

    # Learning Progress
    learning_phase: Mapped[str] = mapped_column(String(20), default="orientation", nullable=False)  # orientation, guided, independent, certified
    tasks_completed: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    tasks_passed: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    last_learning_task_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Assignment
    assigned_by: Mapped[str] = mapped_column(String(50), default="hr-manager", nullable=False)
    assigned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    certified_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    agent: Mapped["Agent"] = relationship(back_populates="assigned_skills")
    skill: Mapped["Skill"] = relationship(back_populates="agent_assignments")

    # Constraints
    __table_args__ = (
        UniqueConstraint("agent_id", "skill_id", name="uq_agent_skill"),
        Index("ix_agent_skills_agent", "agent_id"),
        Index("ix_agent_skills_skill", "skill_id"),
    )