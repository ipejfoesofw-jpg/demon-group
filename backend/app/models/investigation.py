"""Investigation and evidence models."""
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


class InvestigationStatus(str, enum.Enum):
    """Investigation lifecycle status."""
    CREATED = "created"
    QUEUED = "queued"
    IN_PROGRESS = "in_progress"
    ANALYSIS_COMPLETE = "analysis_complete"
    QUALITY_REVIEW = "quality_review"
    REPORT_GENERATING = "report_generating"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class InvestigationPriority(str, enum.Enum):
    """Investigation priority."""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


class EvidenceType(str, enum.Enum):
    """Type of evidence."""
    VIDEO = "video"
    AUDIO = "audio"
    IMAGE = "image"
    DOCUMENT = "document"
    METADATA = "metadata"
    ANALYSIS_RESULT = "analysis_result"
    REPORT = "report"


class AnalysisStatus(str, enum.Enum):
    """Analysis status."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class DetectionLabel(str, enum.Enum):
    """Detection result label."""
    DEEPFAKE = "deepfake"
    AUTHENTIC = "authentic"
    INCONCLUSIVE = "inconclusive"
    SUSPICIOUS = "suspicious"


class Investigation(Base):
    """Investigation record."""
    __tablename__ = "investigations"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    # Basic Info
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    priority: Mapped[InvestigationPriority] = mapped_column(SQLEnum(InvestigationPriority), default=InvestigationPriority.NORMAL, nullable=False)

    # Ownership
    user_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    organization_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="RESTRICT"), nullable=False)

    # Status
    status: Mapped[InvestigationStatus] = mapped_column(SQLEnum(InvestigationStatus), default=InvestigationStatus.CREATED, nullable=False)

    # Configuration
    modalities: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)  # video, audio, image, document
    providers: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)

    # Results Summary
    consensus_label: Mapped[Optional[DetectionLabel]] = mapped_column(SQLEnum(DetectionLabel), nullable=True)
    confidence: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    risk_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # Cost Tracking
    estimated_cost_usd: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    actual_cost_usd: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    # Evidence Chain
    merkle_root: Mapped[Optional[str]] = mapped_column(String(66), nullable=True)  # 0x + 64 hex chars
    evidence_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Error
    error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    user: Mapped["User"] = relationship()
    organization: Mapped["Organization"] = relationship()
    evidence: Mapped[List["Evidence"]] = relationship(back_populates="investigation", cascade="all, delete-orphan")
    analysis_results: Mapped[List["AnalysisResult"]] = relationship(back_populates="investigation", cascade="all, delete-orphan")
    # report relationship is defined in Report model via investigation_id

    # Indexes
    __table_args__ = (
        Index("ix_investigations_user_status", "user_id", "status"),
        Index("ix_investigations_org_status", "organization_id", "status"),
        Index("ix_investigations_created", "created_at"),
    )


class Evidence(Base):
    """Evidence file or artifact."""
    __tablename__ = "evidence"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    investigation_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("investigations.id", ondelete="CASCADE"), nullable=False)

    # File Info
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    content_type: Mapped[str] = mapped_column(String(100), nullable=False)
    size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)

    # Storage
    storage_path: Mapped[str] = mapped_column(String(500), nullable=False)  # MinIO object path
    storage_bucket: Mapped[str] = mapped_column(String(100), nullable=False)
    sha256_hash: Mapped[str] = mapped_column(String(64), nullable=False)  # File hash

    # Type & Metadata
    evidence_type: Mapped[EvidenceType] = mapped_column(SQLEnum(EvidenceType), nullable=False)
    file_metadata: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)  # width, height, duration, etc.

    # Security
    virus_scanned: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    virus_scan_result: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Chain of Custody
    merkle_leaf_hash: Mapped[Optional[str]] = mapped_column(String(66), nullable=True)
    merkle_proof: Mapped[Optional[List[str]]] = mapped_column(ARRAY(String), nullable=True)

    # Timestamps
    uploaded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    processed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    investigation: Mapped["Investigation"] = relationship(back_populates="evidence")

    # Indexes
    __table_args__ = (
        Index("ix_evidence_investigation_type", "investigation_id", "evidence_type"),
        Index("ix_evidence_hash", "sha256_hash"),
    )


class AnalysisResult(Base):
    """Result from a detection provider or agent."""
    __tablename__ = "analysis_results"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    investigation_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("investigations.id", ondelete="CASCADE"), nullable=False)
    evidence_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("evidence.id", ondelete="SET NULL"), nullable=True)

    # Provider/Agent Info
    provider: Mapped[str] = mapped_column(String(100), nullable=False)  # pindrop, reality_defender, hive, etc.
    agent_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("agents.id", ondelete="SET NULL"), nullable=True)
    modality: Mapped[str] = mapped_column(String(50), nullable=False)  # video, audio, image, document

    # Result
    status: Mapped[AnalysisStatus] = mapped_column(SQLEnum(AnalysisStatus), default=AnalysisStatus.PENDING, nullable=False)
    label: Mapped[Optional[DetectionLabel]] = mapped_column(SQLEnum(DetectionLabel), nullable=True)
    confidence: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)  # Raw score 0-1

    # Details
    details: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)  # Provider-specific output
    heatmaps: Mapped[Optional[List[Dict[str, Any]]]] = mapped_column(JSON, nullable=True)  # Visual heatmaps
    flags: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)  # Explainable flags

    # Cost & Performance
    cost_usd: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    latency_ms: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Error
    error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    investigation: Mapped["Investigation"] = relationship(back_populates="analysis_results")
    evidence: Mapped[Optional["Evidence"]] = relationship()

    # Indexes
    __table_args__ = (
        Index("ix_analysis_results_investigation_provider", "investigation_id", "provider"),
        Index("ix_analysis_results_evidence", "evidence_id"),
    )


class Report(Base):
    """Investigation report."""
    __tablename__ = "reports"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    investigation_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("investigations.id", ondelete="CASCADE"), nullable=False)

    # Report Content
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    executive_summary: Mapped[str] = mapped_column(Text, nullable=False)
    technical_findings: Mapped[str] = mapped_column(Text, nullable=False)
    evidence_appendix: Mapped[str] = mapped_column(Text, nullable=False)
    limitations: Mapped[str] = mapped_column(Text, nullable=False)
    recommendations: Mapped[str] = mapped_column(Text, nullable=False)

    # Structured Data
    consensus_label: Mapped[DetectionLabel] = mapped_column(SQLEnum(DetectionLabel), nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    risk_score: Mapped[float] = mapped_column(Float, nullable=False)
    provider_results: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)

    # Files
    pdf_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    json_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Status
    is_final: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    approved_by: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    approved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    investigation: Mapped["Investigation"] = relationship(
        foreign_keys="[Report.investigation_id]"
    )

    # Indexes
    __table_args__ = (
        Index("ix_reports_investigation", "investigation_id"),
    )