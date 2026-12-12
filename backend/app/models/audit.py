"""Audit logging and compliance models."""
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
    BigInteger,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class AuditEventType(str, enum.Enum):
    """Types of audit events."""
    # Authentication
    USER_LOGIN = "user_login"
    USER_LOGOUT = "user_logout"
    USER_LOGIN_FAILED = "user_login_failed"
    MFA_CHALLENGE = "mfa_challenge"
    MFA_SUCCESS = "mfa_success"
    MFA_FAILED = "mfa_failed"
    PASSWORD_CHANGE = "password_change"
    PASSWORD_RESET_REQUEST = "password_reset_request"
    PASSWORD_RESET_COMPLETE = "password_reset_complete"
    API_KEY_CREATED = "api_key_created"
    API_KEY_REVOKED = "api_key_revoked"
    API_KEY_USED = "api_key_used"

    # Authorization
    PERMISSION_GRANTED = "permission_granted"
    PERMISSION_REVOKED = "permission_revoked"
    ROLE_ASSIGNED = "role_assigned"
    ROLE_REMOVED = "role_removed"
    POLICY_CHANGED = "policy_changed"

    # User Management
    USER_CREATED = "user_created"
    USER_UPDATED = "user_updated"
    USER_DELETED = "user_deleted"
    USER_SUSPENDED = "user_suspended"
    USER_REACTIVATED = "user_reactivated"

    # Organization
    ORG_CREATED = "org_created"
    ORG_UPDATED = "org_updated"
    ORG_DELETED = "org_deleted"
    ORG_MEMBER_ADDED = "org_member_added"
    ORG_MEMBER_REMOVED = "org_member_removed"
    ORG_MEMBER_ROLE_CHANGED = "org_member_role_changed"

    # Agent
    AGENT_CREATED = "agent_created"
    AGENT_UPDATED = "agent_updated"
    AGENT_DELETED = "agent_deleted"
    AGENT_DEPLOYED = "agent_deployed"
    AGENT_STOPPED = "agent_stopped"
    AGENT_SKILL_ADDED = "agent_skill_added"
    AGENT_SKILL_REMOVED = "agent_skill_removed"

    # Skill
    SKILL_DISCOVERED = "skill_discovered"
    SKILL_SECURITY_SCAN_STARTED = "skill_security_scan_started"
    SKILL_SECURITY_SCAN_COMPLETED = "skill_security_scan_completed"
    SKILL_SECURITY_SCAN_FAILED = "skill_security_scan_failed"
    SKILL_INSTALLED = "skill_installed"
    SKILL_UNINSTALLED = "skill_uninstalled"
    SKILL_VERSION_CREATED = "skill_version_created"

    # Investigation
    INVESTIGATION_CREATED = "investigation_created"
    INVESTIGATION_STARTED = "investigation_started"
    INVESTIGATION_COMPLETED = "investigation_completed"
    INVESTIGATION_FAILED = "investigation_failed"
    INVESTIGATION_CANCELLED = "investigation_cancelled"
    EVIDENCE_UPLOADED = "evidence_uploaded"
    EVIDENCE_PROCESSED = "evidence_processed"
    ANALYSIS_STARTED = "analysis_started"
    ANALYSIS_COMPLETED = "analysis_completed"
    REPORT_GENERATED = "report_generated"
    REPORT_APPROVED = "report_approved"
    REPORT_DOWNLOADED = "report_downloaded"

    # Boardroom
    BOARDROOM_SESSION_CREATED = "boardroom_session_created"
    BOARDROOM_SESSION_STARTED = "boardroom_session_started"
    BOARDROOM_SESSION_COMPLETED = "boardroom_session_completed"
    BOARDROOM_VOTE_CAST = "boardroom_vote_cast"
    BOARDROOM_DECISION_MADE = "boardroom_decision_made"

    # Marketing
    CAMPAIGN_CREATED = "campaign_created"
    CAMPAIGN_LAUNCHED = "campaign_launched"
    CONTENT_CREATED = "content_created"
    CONTENT_PUBLISHED = "content_published"
    VIDEO_PROJECT_CREATED = "video_project_created"
    VIDEO_RENDERED = "video_rendered"

    # Approval
    APPROVAL_REQUESTED = "approval_requested"
    APPROVAL_APPROVED = "approval_approved"
    APPROVAL_REJECTED = "approval_rejected"
    APPROVAL_ESCALATED = "approval_escalated"

    # Finance
    BUDGET_CREATED = "budget_created"
    BUDGET_UPDATED = "budget_updated"
    EXPENSE_RECORDED = "expense_recorded"
    INVOICE_CREATED = "invoice_created"
    INVOICE_PAID = "invoice_paid"
    PAYMENT_PROCESSED = "payment_processed"
    SUBSCRIPTION_CHANGED = "subscription_changed"

    # Data
    DATA_EXPORT = "data_export"
    DATA_IMPORT = "data_import"
    DATA_DELETED = "data_deleted"
    BACKUP_CREATED = "backup_created"
    BACKUP_RESTORED = "backup_restored"

    # Security
    SECURITY_SCAN_STARTED = "security_scan_started"
    SECURITY_SCAN_COMPLETED = "security_scan_completed"
    VULNERABILITY_DETECTED = "vulnerability_detected"
    INCIDENT_CREATED = "incident_created"
    INCIDENT_RESOLVED = "incident_resolved"

    # System
    SYSTEM_CONFIG_CHANGED = "system_config_changed"
    FEATURE_FLAG_CHANGED = "feature_flag_changed"
    MAINTENANCE_STARTED = "maintenance_started"
    MAINTENANCE_COMPLETED = "maintenance_completed"


class AuditSeverity(str, enum.Enum):
    """Audit event severity."""
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class AuditLog(Base):
    """Immutable audit log entry."""
    __tablename__ = "audit_logs"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    # Event Classification
    event_type: Mapped[AuditEventType] = mapped_column(SQLEnum(AuditEventType), nullable=False)
    severity: Mapped[AuditSeverity] = mapped_column(SQLEnum(AuditSeverity), default=AuditSeverity.INFO, nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False)  # auth, authz, user, org, agent, etc.

    # Actor
    actor_type: Mapped[str] = mapped_column(String(50), nullable=False)  # user, system, agent, api_key
    actor_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), nullable=True)
    actor_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    actor_ip: Mapped[Optional[str]] = mapped_column(String(45), nullable=True)  # IPv4 or IPv6
    actor_user_agent: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Organization Context
    organization_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="SET NULL"), nullable=True)

    # Resource
    resource_type: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    resource_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), nullable=True)
    resource_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Action Details
    action: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)

    # Changes (for updates)
    old_values: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    new_values: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)

    # Request Context
    request_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    session_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Outcome
    success: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    error_code: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Metadata
    event_metadata: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    # Risk
    risk_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)  # 0-100
    tags: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)

    # Timestamp (indexed for time-series queries)
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    organization: Mapped[Optional["Organization"]] = relationship()

    # Indexes - optimized for time-series and common query patterns
    __table_args__ = (
        Index("ix_audit_logs_timestamp", "timestamp"),
        Index("ix_audit_logs_org_timestamp", "organization_id", "timestamp"),
        Index("ix_audit_logs_actor_timestamp", "actor_type", "actor_id", "timestamp"),
        Index("ix_audit_logs_event_timestamp", "event_type", "timestamp"),
        Index("ix_audit_logs_resource", "resource_type", "resource_id"),
        Index("ix_audit_logs_severity", "severity"),
        Index("ix_audit_logs_category", "category"),
        Index("ix_audit_logs_request", "request_id"),
        # Composite for common dashboard queries
        Index("ix_audit_logs_org_category_timestamp", "organization_id", "category", "timestamp"),
    )


class AuditRetentionPolicy(Base):
    """Audit log retention policies."""
    __tablename__ = "audit_retention_policies"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    # Identity
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Organization
    organization_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=True)
    is_global: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Scope
    event_types: Mapped[Optional[List[AuditEventType]]] = mapped_column(ARRAY(SQLEnum(AuditEventType)), nullable=True)  # None = all
    categories: Mapped[Optional[List[str]]] = mapped_column(ARRAY(String), nullable=True)  # None = all
    severities: Mapped[Optional[List[AuditSeverity]]] = mapped_column(ARRAY(SQLEnum(AuditSeverity)), nullable=True)  # None = all

    # Retention
    retention_days: Mapped[int] = mapped_column(Integer, nullable=False)
    archive_after_days: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)  # Move to cold storage
    delete_after_days: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)  # Hard delete

    # Compliance
    compliance_frameworks: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)  # SOC2, GDPR, HIPAA, etc.
    legal_hold: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    organization: Mapped[Optional["Organization"]] = relationship()

    # Indexes
    __table_args__ = (
        Index("ix_audit_retention_org_active", "organization_id", "is_active"),
    )


class ComplianceReport(Base):
    """Generated compliance reports."""
    __tablename__ = "compliance_reports"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    # Identity
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    framework: Mapped[str] = mapped_column(String(50), nullable=False)  # SOC2, GDPR, HIPAA, ISO27001
    period_start: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    period_end: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    # Organization
    organization_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    generated_by: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)

    # Status
    status: Mapped[str] = mapped_column(String(50), default="generating", nullable=False)  # generating, completed, failed

    # Content
    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    findings: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    evidence: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)

    # Files
    pdf_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    json_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Error
    error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    organization: Mapped["Organization"] = relationship()
    generator: Mapped["User"] = relationship()

    # Indexes
    __table_args__ = (
        Index("ix_compliance_reports_org_framework", "organization_id", "framework"),
        Index("ix_compliance_reports_period", "period_start", "period_end"),
    )


class DataAccessLog(Base):
    """Detailed data access logging for sensitive data."""
    __tablename__ = "data_access_logs"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    # Access Info
    organization_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    user_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)

    # Data Accessed
    resource_type: Mapped[str] = mapped_column(String(100), nullable=False)  # investigation, evidence, report, user_data
    resource_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), nullable=False)

    # Access Details
    access_type: Mapped[str] = mapped_column(String(50), nullable=False)  # read, write, export, delete
    fields_accessed: Mapped[Optional[List[str]]] = mapped_column(ARRAY(String), nullable=True)  # Specific fields
    query: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # SQL or API query

    # Context
    purpose: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # Business justification
    approved_by: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    approval_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("approval_requests.id", ondelete="SET NULL"), nullable=True)

    # Request
    ip_address: Mapped[Optional[str]] = mapped_column(String(45), nullable=True)
    user_agent: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    request_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Timestamp
    accessed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    organization: Mapped["Organization"] = relationship()
    user: Mapped["User"] = relationship(foreign_keys=[user_id])
    approver: Mapped[Optional["User"]] = relationship(foreign_keys=[approved_by])

    # Indexes
    __table_args__ = (
        Index("ix_data_access_logs_org_resource", "organization_id", "resource_type", "resource_id"),
        Index("ix_data_access_logs_user_time", "user_id", "accessed_at"),
        Index("ix_data_access_logs_resource_time", "resource_type", "resource_id", "accessed_at"),
    )