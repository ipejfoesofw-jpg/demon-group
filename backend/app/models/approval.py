"""Approval workflow models."""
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


class ApprovalStatus(str, enum.Enum):
    """Approval request status."""
    PENDING = "pending"
    IN_REVIEW = "in_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    CHANGES_REQUESTED = "changes_requested"
    EXPIRED = "expired"
    CANCELLED = "cancelled"


class ApprovalType(str, enum.Enum):
    """Type of approval."""
    SKILL_INSTALL = "skill_install"
    AGENT_DEPLOY = "agent_deploy"
    BUDGET_REQUEST = "budget_request"
    POLICY_CHANGE = "policy_change"
    DATA_ACCESS = "data_access"
    PRODUCTION_DEPLOY = "production_deploy"
    EXTERNAL_INTEGRATION = "external_integration"
    SECURITY_EXCEPTION = "security_exception"
    CONTENT_PUBLISH = "content_publish"
    CAMPAIGN_LAUNCH = "campaign_launch"


class ApprovalPriority(str, enum.Enum):
    """Approval priority."""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


class ApprovalRequest(Base):
    """Approval request."""
    __tablename__ = "approval_requests"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    # Basic Info
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    approval_type: Mapped[ApprovalType] = mapped_column(SQLEnum(ApprovalType), nullable=False)
    priority: Mapped[ApprovalPriority] = mapped_column(SQLEnum(ApprovalPriority), default=ApprovalPriority.NORMAL, nullable=False)

    # Ownership
    organization_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    requested_by: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)

    # Subject (what is being approved)
    subject_type: Mapped[str] = mapped_column(String(100), nullable=False)  # skill, agent, budget, etc.
    subject_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), nullable=False)
    subject_data: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)  # Snapshot of subject at request time

    # Approval Flow
    required_approvers: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)  # [{"user_id": "...", "role": "...", "order": 1}]
    current_approver_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Decision
    status: Mapped[ApprovalStatus] = mapped_column(SQLEnum(ApprovalStatus), default=ApprovalStatus.PENDING, nullable=False)
    decision: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    decided_by: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    decided_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Expiry
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Metadata
    request_metadata: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    organization: Mapped["Organization"] = relationship()
    requester: Mapped["User"] = relationship(foreign_keys=[requested_by])
    decider: Mapped[Optional["User"]] = relationship(foreign_keys=[decided_by])
    steps: Mapped[List["ApprovalStep"]] = relationship(back_populates="request", cascade="all, delete-orphan")

    # Indexes
    __table_args__ = (
        Index("ix_approval_requests_org_status", "organization_id", "status"),
        Index("ix_approval_requests_requester", "requested_by"),
        Index("ix_approval_requests_subject", "subject_type", "subject_id"),
        Index("ix_approval_requests_expires", "expires_at"),
    )


class ApprovalStep(Base):
    """Individual approval step."""
    __tablename__ = "approval_steps"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    request_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("approval_requests.id", ondelete="CASCADE"), nullable=False)

    # Step Info
    step_number: Mapped[int] = mapped_column(Integer, nullable=False)
    approver_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    approver_role: Mapped[str] = mapped_column(String(100), nullable=False)

    # Decision
    status: Mapped[ApprovalStatus] = mapped_column(SQLEnum(ApprovalStatus), default=ApprovalStatus.PENDING, nullable=False)
    decision: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    decided_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Delegation
    delegated_to: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    delegated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    request: Mapped["ApprovalRequest"] = relationship(back_populates="steps")
    approver: Mapped["User"] = relationship(foreign_keys=[approver_id])
    delegate: Mapped[Optional["User"]] = relationship(foreign_keys=[delegated_to])

    # Indexes
    __table_args__ = (
        Index("ix_approval_steps_request_number", "request_id", "step_number"),
        Index("ix_approval_steps_approver_status", "approver_id", "status"),
    )


class ApprovalPolicy(Base):
    """Approval policy configuration."""
    __tablename__ = "approval_policies"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    # Identity
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    approval_type: Mapped[ApprovalType] = mapped_column(SQLEnum(ApprovalType), nullable=False)

    # Organization
    organization_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)

    # Conditions (when this policy applies)
    conditions: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    # Approvers
    required_approvers: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    # [
    #   {"role": "security_lead", "min_count": 1, "order": 1},
    #   {"role": "cto", "min_count": 1, "order": 2}
    # ]

    # Thresholds
    auto_approve_threshold: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)  # e.g., {"cost_usd": {"lt": 100}}
    auto_reject_threshold: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)

    # Escalation
    escalation_hours: Mapped[int] = mapped_column(Integer, default=24, nullable=False)
    escalation_approver_role: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Expiry
    default_expiry_hours: Mapped[int] = mapped_column(Integer, default=72, nullable=False)

    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    organization: Mapped["Organization"] = relationship()

    # Indexes
    __table_args__ = (
        Index("ix_approval_policies_org_type", "organization_id", "approval_type"),
        Index("ix_approval_policies_active", "is_active"),
    )


class ApprovalTemplate(Base):
    """Reusable approval request templates."""
    __tablename__ = "approval_templates"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    approval_type: Mapped[ApprovalType] = mapped_column(SQLEnum(ApprovalType), nullable=False)

    # Template Content
    title_template: Mapped[str] = mapped_column(String(255), nullable=False)
    description_template: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Default Values
    default_priority: Mapped[ApprovalPriority] = mapped_column(SQLEnum(ApprovalPriority), default=ApprovalPriority.NORMAL, nullable=False)
    default_required_approvers: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    default_metadata: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    default_expiry_hours: Mapped[int] = mapped_column(Integer, default=72, nullable=False)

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
        Index("ix_approval_templates_org", "organization_id"),
    )