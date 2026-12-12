"""Skill system models."""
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
    Boolean,
    JSON,
    ARRAY,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class SkillSourceType(str, enum.Enum):
    """Source of the skill."""
    GITHUB = "github"
    ANTHROPIC = "anthropic"
    INTERNAL = "internal"
    MARKETPLACE = "marketplace"
    MCP = "mcp"


class SkillCategory(str, enum.Enum):
    """Skill categories."""
    DETECTION = "detection"
    ANALYSIS = "analysis"
    GENERATION = "generation"
    UTILITY = "utility"
    WORKFLOW = "workflow"


class SkillStatus(str, enum.Enum):
    """Skill lifecycle status."""
    DISCOVERED = "discovered"
    EVALUATING = "evaluating"
    SCANNING = "scanning"
    TESTING = "testing"
    APPROVED = "approved"
    REJECTED = "rejected"
    DEPRECATED = "deprecated"


class SkillRiskLevel(str, enum.Enum):
    """Security risk level."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Skill(Base):
    """Skill definition in the registry."""
    __tablename__ = "skills"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    # Basic Info
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    version: Mapped[str] = mapped_column(String(50), nullable=False)  # SemVer

    # Source
    source_type: Mapped[SkillSourceType] = mapped_column(SQLEnum(SkillSourceType), nullable=False)
    source_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    code_repo: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    entry_point: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Categorization
    category: Mapped[SkillCategory] = mapped_column(SQLEnum(SkillCategory), nullable=False)
    subcategory: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    tags: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)

    # Dependencies
    dependencies: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)  # [{"name": "requests", "version": ">=2.31"}]
    python_version: Mapped[str] = mapped_column(String(20), default=">=3.11", nullable=False)

    # Permissions & Security
    required_permissions: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    denied_permissions: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    risk_level: Mapped[SkillRiskLevel] = mapped_column(SQLEnum(SkillRiskLevel), default=SkillRiskLevel.LOW, nullable=False)

    # Security Scan Results
    security_scan: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)  # Bandit, semgrep, OSV results
    sandbox_test: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)  # Test results from isolated run

    # Resource Limits
    resource_limits: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)  # cpu_seconds, memory_mb, etc.

    # Lifecycle
    status: Mapped[SkillStatus] = mapped_column(SQLEnum(SkillStatus), default=SkillStatus.DISCOVERED, nullable=False)
    installed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    installed_by: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    approved_by: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    approved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    deprecated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    deprecation_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Assignment
    assigned_agents: Mapped[List[uuid4]] = mapped_column(ARRAY(UUID(as_uuid=True)), default=list, nullable=False)

    # Documentation & Testing
    documentation: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    examples: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    test_cases: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    evaluation_criteria: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    versions: Mapped[List["SkillVersion"]] = relationship(back_populates="skill", cascade="all, delete-orphan")
    installations: Mapped[List["SkillInstallation"]] = relationship(back_populates="skill", cascade="all, delete-orphan")
    agent_assignments: Mapped[List["AgentSkill"]] = relationship(back_populates="skill", cascade="all, delete-orphan")

    # Indexes
    __table_args__ = (
        Index("ix_skills_category_status", "category", "status"),
        Index("ix_skills_source_status", "source_type", "status"),
        Index("ix_skills_risk_status", "risk_level", "status"),
        Index("ix_skills_name_version", "name", "version"),
    )


class SkillVersion(Base):
    """Skill version history."""
    __tablename__ = "skill_versions"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    skill_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("skills.id", ondelete="CASCADE"), nullable=False)
    version: Mapped[str] = mapped_column(String(50), nullable=False)
    changelog: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Scan results for this version
    security_scan: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    sandbox_test: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)

    status: Mapped[str] = mapped_column(String(30), default="pending", nullable=False)  # pending, approved, rejected

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    skill: Mapped["Skill"] = relationship(back_populates="versions")

    # Constraints
    __table_args__ = (
        UniqueConstraint("skill_id", "version", name="uq_skill_version"),
        Index("ix_skill_versions_skill", "skill_id"),
    )


class SkillInstallation(Base):
    """Skill installation on an agent."""
    __tablename__ = "skill_installations"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    skill_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("skills.id", ondelete="CASCADE"), nullable=False)
    agent_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("agents.id", ondelete="CASCADE"), nullable=False)

    # Installation Status
    status: Mapped[str] = mapped_column(String(30), default="pending", nullable=False)  # pending, installing, testing, active, failed, rolled_back
    container_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)  # gVisor container ID

    # Test Results
    test_results: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    proficiency_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)  # 0.0 - 1.0

    # Timestamps
    installed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    activated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    rolled_back_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    skill: Mapped["Skill"] = relationship(back_populates="installations")
    agent: Mapped["Agent"] = relationship()

    # Indexes
    __table_args__ = (
        Index("ix_skill_installations_skill", "skill_id"),
        Index("ix_skill_installations_agent", "agent_id"),
        Index("ix_skill_installations_status", "status"),
    )