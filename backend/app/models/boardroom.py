"""Virtual Advisory Board models."""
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
    Boolean,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class AdvisorRole(str, enum.Enum):
    """Advisor roles in the boardroom."""
    CEO = "ceo"
    CTO = "cto"
    CFO = "cfo"
    CMO = "cmo"
    CRO = "cro"
    CPO = "cpo"
    CISO = "ciso"
    COO = "coo"
    CHRO = "chro"
    GENERAL_COUNSEL = "general_counsel"
    CSO = "cso"
    INVESTOR = "investor"


class SessionStatus(str, enum.Enum):
    """Boardroom session status."""
    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    PAUSED = "paused"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class VoteType(str, enum.Enum):
    """Vote types."""
    APPROVE = "approve"
    REJECT = "reject"
    ABSTAIN = "abstain"
    REQUEST_INFO = "request_info"


class Advisor(Base):
    """Virtual advisory board member."""
    __tablename__ = "advisors"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    # Identity
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    role: Mapped[AdvisorRole] = mapped_column(SQLEnum(AdvisorRole), nullable=False)
    title: Mapped[str] = mapped_column(String(150), nullable=False)

    # Persona Configuration
    system_prompt: Mapped[str] = mapped_column(Text, nullable=False)
    personality_traits: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    expertise_areas: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    communication_style: Mapped[str] = mapped_column(String(100), default="professional", nullable=False)

    # Model Configuration
    model: Mapped[str] = mapped_column(String(100), default="claude-3-5-sonnet-20241022", nullable=False)
    temperature: Mapped[float] = mapped_column(Float, default=0.7, nullable=False)
    max_tokens: Mapped[int] = mapped_column(Integer, default=4096, nullable=False)

    # Decision Weights
    vote_weight: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    veto_power: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Visual (for 3D town)
    avatar_config: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Organization (can override defaults)
    organization_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    organization: Mapped[Optional["Organization"]] = relationship()
    # Note: BoardroomSession uses JSON advisors column, not direct FK
    # turns: Mapped[List["BoardroomTurn"]] = relationship(back_populates="advisor")
    # votes: Mapped[List["BoardroomVote"]] = relationship(back_populates="advisor")

    # Indexes
    __table_args__ = (
        Index("ix_advisors_org_active", "organization_id", "is_active"),
        Index("ix_advisors_role", "role"),
    )


class BoardroomSession(Base):
    """Boardroom deliberation session."""
    __tablename__ = "boardroom_sessions"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    # Context
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    topic: Mapped[str] = mapped_column(Text, nullable=False)

    # Ownership
    organization_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    created_by: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)

    # Configuration
    advisors: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    require_unanimous: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    quorum: Mapped[int] = mapped_column(Integer, default=3, nullable=False)
    deadline: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Status
    status: Mapped[SessionStatus] = mapped_column(SQLEnum(SessionStatus), default=SessionStatus.SCHEDULED, nullable=False)

    # Results
    decision: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    decision_rationale: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    final_vote: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)

    # Cross-examination
    cross_examination_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    cross_examination_rounds: Mapped[int] = mapped_column(Integer, default=2, nullable=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    organization: Mapped["Organization"] = relationship()
    creator: Mapped["User"] = relationship()
    turns: Mapped[List["BoardroomTurn"]] = relationship(back_populates="session", cascade="all, delete-orphan")
    votes: Mapped[List["BoardroomVote"]] = relationship(back_populates="session", cascade="all, delete-orphan")

    # Indexes
    __table_args__ = (
        Index("ix_boardroom_sessions_org_status", "organization_id", "status"),
        Index("ix_boardroom_sessions_created", "created_at"),
    )


class BoardroomTurn(Base):
    """Single turn in boardroom discussion."""
    __tablename__ = "boardroom_turns"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    session_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("boardroom_sessions.id", ondelete="CASCADE"), nullable=False)
    advisor_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("advisors.id", ondelete="RESTRICT"), nullable=False)

    # Turn Info
    turn_number: Mapped[int] = mapped_column(Integer, nullable=False)
    phase: Mapped[str] = mapped_column(String(50), nullable=False)

    # Content
    content: Mapped[str] = mapped_column(Text, nullable=False)
    reasoning: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # References
    references_turn_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("boardroom_turns.id", ondelete="SET NULL"), nullable=True)
    is_cross_examination: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    cross_examination_question: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Cost
    tokens_used: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    cost_usd: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    session: Mapped["BoardroomSession"] = relationship(back_populates="turns")
    advisor: Mapped["Advisor"] = relationship()

    # Indexes
    __table_args__ = (
        Index("ix_boardroom_turns_session_number", "session_id", "turn_number"),
    )


class BoardroomVote(Base):
    """Vote in boardroom session."""
    __tablename__ = "boardroom_votes"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    session_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("boardroom_sessions.id", ondelete="CASCADE"), nullable=False)
    advisor_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("advisors.id", ondelete="RESTRICT"), nullable=False)

    # Vote
    vote: Mapped[VoteType] = mapped_column(SQLEnum(VoteType), nullable=False)
    rationale: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    weight: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    session: Mapped["BoardroomSession"] = relationship(back_populates="votes")
    advisor: Mapped["Advisor"] = relationship()

    # Indexes
    __table_args__ = (
        Index("ix_boardroom_votes_session_advisor", "session_id", "advisor_id", unique=True),
    )


class BoardroomTemplate(Base):
    """Reusable boardroom session templates."""
    __tablename__ = "boardroom_templates"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    topic_template: Mapped[str] = mapped_column(Text, nullable=False)

    # Default Configuration
    default_advisors: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    default_require_unanimous: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    default_quorum: Mapped[int] = mapped_column(Integer, default=3, nullable=False)
    default_deadline_hours: Mapped[int] = mapped_column(Integer, default=24, nullable=False)
    default_cross_examination_rounds: Mapped[int] = mapped_column(Integer, default=2, nullable=False)

    # Organization
    organization_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=True)
    is_global: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Indexes
    __table_args__ = (
        Index("ix_boardroom_templates_org", "organization_id"),
    )