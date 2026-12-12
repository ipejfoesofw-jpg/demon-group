"""DEMON GROUP Company models - Parent company and project portfolio.

This file implements the DEMON GROUP company architecture as specified in the user's requirements:
- Company (DEMON GROUP as parent entity)
- Projects (TrustGuard AI, AI Bug Bounty Company, future projects)
- Company Departments (14 departments as specified)
- Employees with unique identities, skills, learning history, performance records
- Project-Employee assignments with allocation tracking
- Project Tasks with verification lifecycle
- Project Milestones and Budgets
- Company Skill Registry (HR Skill Academy)
- Skill Recommendations and Recruitment Proposals
- Independent Verification Department tasks
- Company Finance tracking

Data schemas: Reads/writes to PostgreSQL via SQLAlchemy ORM.
User instruction: "Create the company structure before filling it with employees... Each department needs a director, mission, employees, responsibilities, internal workflows, performance metrics, reporting relationships, required skills, permissions."
"""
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


class CompanyStatus(str, enum.Enum):
    """Company lifecycle status."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    ARCHIVED = "archived"


class ProjectStatus(str, enum.Enum):
    """Project lifecycle status."""
    PLANNING = "planning"
    ACTIVE = "active"
    ON_HOLD = "on_hold"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class ProjectType(str, enum.Enum):
    """Project type classification."""
    PRODUCT = "product"
    INTERNAL = "internal"
    RESEARCH = "research"
    CLIENT = "client"


class EmployeeStatus(str, enum.Enum):
    """Employee lifecycle status."""
    ACTIVE = "active"
    ON_LEAVE = "on_leave"
    TERMINATED = "terminated"
    ONBOARDING = "onboarding"


class EmploymentType(str, enum.Enum):
    """Employment type."""
    FULL_TIME = "full_time"
    PART_TIME = "part_time"
    CONTRACTOR = "contractor"
    INTERN = "intern"


class VerificationStatus(str, enum.Enum):
    """Verification task status."""
    AWAITING_VERIFICATION = "awaiting_verification"
    UNDER_REVIEW = "under_review"
    PASSED = "passed"
    FAILED = "failed"
    NEEDS_CHANGES = "needs_changes"
    BLOCKED = "blocked"
    APPROVED_FOR_RELEASE = "approved_for_release"


class VerificationRiskLevel(str, enum.Enum):
    """Verification risk level."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class SkillType(str, enum.Enum):
    """Skill classification for HR."""
    TECHNICAL = "technical"
    DOMAIN = "domain"
    SOFT = "soft"
    TOOL = "tool"
    FRAMEWORK = "framework"
    LIBRARY = "library"
    MCP_SERVER = "mcp_server"
    WORKFLOW = "workflow"
    DOCUMENTATION = "documentation"


class Company(Base):
    """DEMON GROUP - The parent company."""
    __tablename__ = "companies"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    # Identity
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    legal_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    mission_statement: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    vision_statement: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Branding
    logo_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    primary_color: Mapped[str] = mapped_column(String(7), default="#00d4aa", nullable=False)
    secondary_color: Mapped[str] = mapped_column(String(7), default="#ffd600", nullable=False)

    # Settings
    settings: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    default_currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)
    timezone: Mapped[str] = mapped_column(String(50), default="UTC", nullable=False)

    # Financial
    monthly_budget_usd: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    total_budget_usd: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # Status
    status: Mapped[CompanyStatus] = mapped_column(SQLEnum(CompanyStatus), default=CompanyStatus.ACTIVE, nullable=False)
    founded_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    projects: Mapped[List["Project"]] = relationship(back_populates="company", cascade="all, delete-orphan")
    employees: Mapped[List["Employee"]] = relationship(back_populates="company", cascade="all, delete-orphan")
    departments: Mapped[List["CompanyDepartment"]] = relationship(back_populates="company", cascade="all, delete-orphan")
    skills_registry: Mapped[List["CompanySkill"]] = relationship(back_populates="company", cascade="all, delete-orphan")
    verification_tasks: Mapped[List["VerificationTask"]] = relationship(back_populates="company", cascade="all, delete-orphan")
    finances: Mapped[List["CompanyFinance"]] = relationship(back_populates="company", cascade="all, delete-orphan")

    # Indexes
    __table_args__ = (
        Index("ix_companies_slug", "slug", unique=True),
        Index("ix_companies_status", "status"),
    )


class Project(Base):
    """Individual project within DEMON GROUP (TrustGuard AI, AI Bug Bounty, etc.)."""
    __tablename__ = "projects"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    # Company relationship
    company_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False)

    # Identity
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    display_name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    long_description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Classification
    project_type: Mapped[ProjectType] = mapped_column(SQLEnum(ProjectType), default=ProjectType.PRODUCT, nullable=False)
    status: Mapped[ProjectStatus] = mapped_column(SQLEnum(ProjectStatus), default=ProjectStatus.PLANNING, nullable=False)

    # Branding
    logo_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    primary_color: Mapped[str] = mapped_column(String(7), nullable=False)
    secondary_color: Mapped[str] = mapped_column(String(7), nullable=False)
    icon: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    # Product info
    product_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    repository_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    documentation_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Management
    project_manager_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("employees.id", ondelete="SET NULL"), nullable=True)
    executive_sponsor_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("employees.id", ondelete="SET NULL"), nullable=True)

    # Objectives & Roadmap
    objectives: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    success_metrics: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    roadmap: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    # Data isolation
    database_schema: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    api_namespace: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Permissions
    permissions_config: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    allowed_roles: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    restricted_data_categories: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)

    # Financial
    budget_usd: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    spent_usd: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)

    # Dates
    start_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    target_launch_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    actual_launch_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )
    archived_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    company: Mapped["Company"] = relationship(back_populates="projects")
    project_manager: Mapped[Optional["Employee"]] = relationship(foreign_keys=[project_manager_id])
    executive_sponsor: Mapped[Optional["Employee"]] = relationship(foreign_keys=[executive_sponsor_id])
    employees: Mapped[List["ProjectEmployee"]] = relationship(back_populates="project", cascade="all, delete-orphan")
    tasks: Mapped[List["ProjectTask"]] = relationship(back_populates="project", cascade="all, delete-orphan")
    milestones: Mapped[List["ProjectMilestone"]] = relationship(back_populates="project", cascade="all, delete-orphan")
    budgets: Mapped[List["ProjectBudget"]] = relationship(back_populates="project", cascade="all, delete-orphan")
    verification_tasks: Mapped[List["VerificationTask"]] = relationship(back_populates="project", cascade="all, delete-orphan")

    # Constraints
    __table_args__ = (
        UniqueConstraint("company_id", "slug", name="uq_company_project_slug"),
        Index("ix_projects_company_status", "company_id", "status"),
        Index("ix_projects_type_status", "project_type", "status"),
        Index("ix_projects_manager", "project_manager_id"),
    )


class CompanyDepartment(Base):
    """Company-level department (not project-specific)."""
    __tablename__ = "company_departments"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    # Company relationship
    company_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False)

    # Identity
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    slug: Mapped[str] = mapped_column(String(50), nullable=False)
    display_name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    mission: Mapped[str] = mapped_column(Text, nullable=False)

    # Hierarchy
    parent_department_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("company_departments.id", ondelete="SET NULL"), nullable=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Visual
    color: Mapped[str] = mapped_column(String(7), nullable=False)
    icon: Mapped[str] = mapped_column(String(50), nullable=False)

    # Leadership
    director_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("employees.id", ondelete="SET NULL"), nullable=True)
    deputy_director_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("employees.id", ondelete="SET NULL"), nullable=True)

    # Configuration
    max_employees: Mapped[int] = mapped_column(Integer, default=50, nullable=False)
    required_skills: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    budget_usd: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # Performance metrics
    performance_metrics: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    okrs: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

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
    company: Mapped["Company"] = relationship(back_populates="departments")
    parent_department: Mapped[Optional["CompanyDepartment"]] = relationship(remote_side=[id], back_populates="sub_departments")
    sub_departments: Mapped[List["CompanyDepartment"]] = relationship(back_populates="parent_department", cascade="all, delete-orphan")
    director: Mapped[Optional["Employee"]] = relationship(foreign_keys=[director_id])
    deputy_director: Mapped[Optional["Employee"]] = relationship(foreign_keys=[deputy_director_id])
    employees: Mapped[List["Employee"]] = relationship(
        back_populates="department",
        foreign_keys="Employee.department_id"
    )

    # Indexes
    __table_args__ = (
        UniqueConstraint("company_id", "slug", name="uq_company_dept_slug"),
        Index("ix_company_departments_company", "company_id"),
        Index("ix_company_departments_parent", "parent_department_id"),
    )


class Employee(Base):
    """DEMON GROUP Employee - Unique named identity with full profile."""
    __tablename__ = "employees"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    # Company relationship
    company_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False)
    department_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("company_departments.id", ondelete="SET NULL"), nullable=True)

    # Unique Identity
    employee_id: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    preferred_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    avatar_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    pronouns: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    # Role
    job_title: Mapped[str] = mapped_column(String(150), nullable=False)
    role_level: Mapped[str] = mapped_column(String(50), default="individual_contributor", nullable=False)
    employment_type: Mapped[EmploymentType] = mapped_column(SQLEnum(EmploymentType), default=EmploymentType.FULL_TIME, nullable=False)
    reports_to_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("employees.id", ondelete="SET NULL"), nullable=True)

    # Detailed Job Description
    job_description: Mapped[str] = mapped_column(Text, nullable=False)
    responsibilities: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    authority_level: Mapped[str] = mapped_column(String(50), default="standard", nullable=False)

    # Skills & Learning
    skills: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    learning_history: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    certifications: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)

    # Permissions & Access
    permissions: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    denied_permissions: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    data_access_level: Mapped[str] = mapped_column(String(50), default="standard", nullable=False)
    project_access: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)

    # Work History
    work_history: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    performance_reviews: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    current_performance_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # Status
    status: Mapped[EmployeeStatus] = mapped_column(SQLEnum(EmployeeStatus), default=EmployeeStatus.ACTIVE, nullable=False)
    hire_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    termination_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    termination_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Onboarding
    onboarding_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    onboarding_steps: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    buddy_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("employees.id", ondelete="SET NULL"), nullable=True)

    # LLM Configuration (for AI employees)
    is_ai_agent: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    llm_model: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    llm_temperature: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    llm_system_prompt: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    llm_max_tokens: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    agent_config: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )
    last_active_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    company: Mapped["Company"] = relationship(back_populates="employees")
    department: Mapped[Optional["CompanyDepartment"]] = relationship(
        back_populates="employees",
        foreign_keys=[department_id]
    )
    reports_to: Mapped[Optional["Employee"]] = relationship(
        remote_side=[id],
        back_populates="direct_reports",
        foreign_keys=[reports_to_id]
    )
    direct_reports: Mapped[List["Employee"]] = relationship(
        back_populates="reports_to",
        foreign_keys=[reports_to_id]
    )
    buddy: Mapped[Optional["Employee"]] = relationship(foreign_keys=[buddy_id])
    project_assignments: Mapped[List["ProjectEmployee"]] = relationship(back_populates="employee", cascade="all, delete-orphan")
    assigned_verifications: Mapped[List["VerificationTask"]] = relationship(foreign_keys="VerificationTask.verifier_id", back_populates="verifier")
    completed_verifications: Mapped[List["VerificationTask"]] = relationship(foreign_keys="VerificationTask.completed_by_id", back_populates="completed_by")
    skill_recommendations: Mapped[List["SkillRecommendation"]] = relationship(
        back_populates="employee",
        foreign_keys="SkillRecommendation.employee_id",
        cascade="all, delete-orphan"
    )
    recruitment_proposals: Mapped[List["RecruitmentProposal"]] = relationship(foreign_keys="RecruitmentProposal.proposed_by_id", back_populates="proposed_by")
    approved_recruitments: Mapped[List["RecruitmentProposal"]] = relationship(foreign_keys="RecruitmentProposal.approved_by_id", back_populates="approved_by")

    # Indexes
    __table_args__ = (
        UniqueConstraint("company_id", "employee_id", name="uq_company_employee_id"),
        UniqueConstraint("company_id", "email", name="uq_company_employee_email"),
        Index("ix_employees_company_dept", "company_id", "department_id"),
        Index("ix_employees_company_status", "company_id", "status"),
        Index("ix_employees_reports_to", "reports_to_id"),
        Index("ix_employees_ai_agent", "is_ai_agent"),
    )


class ProjectEmployee(Base):
    """Employee assignment to a specific project."""
    __tablename__ = "project_employees"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    project_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    employee_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("employees.id", ondelete="CASCADE"), nullable=False)

    # Role in project
    project_role: Mapped[str] = mapped_column(String(100), nullable=False)
    project_permissions: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)

    # Allocation
    allocation_percentage: Mapped[int] = mapped_column(Integer, default=100, nullable=False)
    start_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    end_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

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
    project: Mapped["Project"] = relationship(back_populates="employees")
    employee: Mapped["Employee"] = relationship(back_populates="project_assignments")

    # Constraints
    __table_args__ = (
        UniqueConstraint("project_id", "employee_id", name="uq_project_employee"),
        Index("ix_project_employees_project", "project_id"),
        Index("ix_project_employees_employee", "employee_id"),
    )


class ProjectTask(Base):
    """Project-specific task with verification lifecycle."""
    __tablename__ = "project_tasks"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    # Project relationship
    project_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)

    # Task Definition
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    objective: Mapped[str] = mapped_column(Text, nullable=False)
    acceptance_criteria: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)

    # Classification
    task_type: Mapped[str] = mapped_column(String(50), default="development", nullable=False)
    priority: Mapped[str] = mapped_column(String(20), default="normal", nullable=False)
    estimated_hours: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    actual_hours: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    # Assignment
    assigned_to_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("employees.id", ondelete="SET NULL"), nullable=True)
    assigned_by_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("employees.id", ondelete="SET NULL"), nullable=True)
    required_skills: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)

    # Input/Output
    input_data: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    expected_output: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    result: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Verification Lifecycle
    verification_status: Mapped[VerificationStatus] = mapped_column(SQLEnum(VerificationStatus), default=VerificationStatus.AWAITING_VERIFICATION, nullable=False)
    verification_risk_level: Mapped[VerificationRiskLevel] = mapped_column(SQLEnum(VerificationRiskLevel), default=VerificationRiskLevel.LOW, nullable=False)
    requires_second_verifier: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    verifier_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("employees.id", ondelete="SET NULL"), nullable=True)
    second_verifier_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("employees.id", ondelete="SET NULL"), nullable=True)

    # Verification Evidence
    verification_evidence: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    verification_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    verification_decision: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    verified_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Hierarchy
    parent_task_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("project_tasks.id", ondelete="SET NULL"), nullable=True)
    depends_on: Mapped[List[uuid4]] = mapped_column(ARRAY(UUID(as_uuid=True)), default=list, nullable=False)

    # Status
    status: Mapped[str] = mapped_column(String(30), default="pending", nullable=False)

    # Financial
    estimated_cost_usd: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    actual_cost_usd: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    # Dates
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    assigned_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    deadline: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    project: Mapped["Project"] = relationship(back_populates="tasks")
    assigned_to: Mapped[Optional["Employee"]] = relationship(foreign_keys=[assigned_to_id])
    assigned_by: Mapped[Optional["Employee"]] = relationship(foreign_keys=[assigned_by_id])
    verifier: Mapped[Optional["Employee"]] = relationship(foreign_keys=[verifier_id])
    second_verifier: Mapped[Optional["Employee"]] = relationship(foreign_keys=[second_verifier_id])
    parent_task: Mapped[Optional["ProjectTask"]] = relationship(remote_side=[id], back_populates="subtasks")
    subtasks: Mapped[List["ProjectTask"]] = relationship(back_populates="parent_task", cascade="all, delete-orphan")
    verification_tasks: Mapped[List["VerificationTask"]] = relationship(back_populates="project_task", cascade="all, delete-orphan")
    milestones: Mapped[List["ProjectMilestone"]] = relationship(back_populates="task", cascade="all, delete-orphan")

    # Indexes
    __table_args__ = (
        Index("ix_project_tasks_project_status", "project_id", "status"),
        Index("ix_project_tasks_assignee_status", "assigned_to_id", "status"),
        Index("ix_project_tasks_verification", "verification_status"),
        Index("ix_project_tasks_parent", "parent_task_id"),
        Index("ix_project_tasks_dates", "created_at"),
    )


class ProjectMilestone(Base):
    """Project milestone tracking."""
    __tablename__ = "project_milestones"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    project_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    task_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("project_tasks.id", ondelete="SET NULL"), nullable=True)

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    target_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    actual_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    status: Mapped[str] = mapped_column(String(30), default="planned", nullable=False)
    completion_percentage: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    success_criteria: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    project: Mapped["Project"] = relationship(back_populates="milestones")
    task: Mapped[Optional["ProjectTask"]] = relationship(back_populates="milestones")

    # Indexes
    __table_args__ = (
        Index("ix_milestones_project_date", "project_id", "target_date"),
        Index("ix_milestones_status", "status"),
    )


class ProjectBudget(Base):
    """Project budget tracking."""
    __tablename__ = "project_budgets"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    project_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    category: Mapped[str] = mapped_column(String(50), nullable=False)

    allocated_usd: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    spent_usd: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    committed_usd: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    period_start: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    period_end: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    status: Mapped[str] = mapped_column(String(30), default="active", nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    project: Mapped["Project"] = relationship(back_populates="budgets")

    # Indexes
    __table_args__ = (
        Index("ix_project_budgets_project_period", "project_id", "period_start", "period_end"),
        Index("ix_project_budgets_category", "category"),
    )


class CompanySkill(Base):
    """Company-wide skill registry (HR Skill Academy)."""
    __tablename__ = "company_skills"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    company_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False)

    # Basic Info
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    display_name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    version: Mapped[str] = mapped_column(String(50), nullable=False)

    # Classification
    skill_type: Mapped[SkillType] = mapped_column(SQLEnum(SkillType), nullable=False)
    category: Mapped[str] = mapped_column(String(100), nullable=False)
    subcategory: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    tags: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)

    # Source
    source_type: Mapped[str] = mapped_column(String(50), nullable=False)
    source_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    code_repo: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    entry_point: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Dependencies
    dependencies: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    python_version: Mapped[str] = mapped_column(String(20), default=">=3.11", nullable=False)

    # Permissions & Security
    required_permissions: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    denied_permissions: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    risk_level: Mapped[str] = mapped_column(String(20), default="low", nullable=False)

    # Security Scan Results
    security_scan: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    sandbox_test: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    last_scan_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Resource Limits
    resource_limits: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    # Lifecycle
    status: Mapped[str] = mapped_column(String(30), default="discovered", nullable=False)
    installed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    installed_by_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("employees.id", ondelete="SET NULL"), nullable=True)
    approved_by_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("employees.id", ondelete="SET NULL"), nullable=True)
    approved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    deprecated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    deprecation_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Assignment tracking
    assigned_employees: Mapped[List[uuid4]] = mapped_column(ARRAY(UUID(as_uuid=True)), default=list, nullable=False)

    # Documentation & Testing
    documentation: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    examples: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    test_cases: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    evaluation_criteria: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    # HR-specific
    learning_path: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    estimated_learning_hours: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    certification_available: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    company: Mapped["Company"] = relationship(back_populates="skills_registry")
    installed_by: Mapped[Optional["Employee"]] = relationship(foreign_keys=[installed_by_id])
    approved_by: Mapped[Optional["Employee"]] = relationship(foreign_keys=[approved_by_id])
    recommendations: Mapped[List["SkillRecommendation"]] = relationship(back_populates="skill", cascade="all, delete-orphan")

    # Indexes
    __table_args__ = (
        Index("ix_company_skills_company_type", "company_id", "skill_type"),
        Index("ix_company_skills_company_status", "company_id", "status"),
        Index("ix_company_skills_category", "category"),
        Index("ix_company_skills_risk", "risk_level"),
    )


class SkillRecommendation(Base):
    """Employee skill recommendation from HR or self."""
    __tablename__ = "skill_recommendations"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    employee_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("employees.id", ondelete="CASCADE"), nullable=False)
    skill_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("company_skills.id", ondelete="CASCADE"), nullable=False)

    # Source
    recommended_by_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("employees.id", ondelete="SET NULL"), nullable=True)
    recommendation_type: Mapped[str] = mapped_column(String(30), default="self_requested", nullable=False)

    # Justification
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    project_context: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    urgency: Mapped[str] = mapped_column(String(20), default="normal", nullable=False)

    # Evaluation
    hr_evaluation: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    approved: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    approved_by_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("employees.id", ondelete="SET NULL"), nullable=True)
    approved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    rejection_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Installation
    installation_status: Mapped[str] = mapped_column(String(30), default="pending", nullable=False)
    installation_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    employee: Mapped["Employee"] = relationship(
        back_populates="skill_recommendations",
        foreign_keys=[employee_id]
    )
    skill: Mapped["CompanySkill"] = relationship(back_populates="recommendations")
    recommended_by: Mapped[Optional["Employee"]] = relationship(foreign_keys=[recommended_by_id])
    approved_by: Mapped[Optional["Employee"]] = relationship(foreign_keys=[approved_by_id])

    # Constraints
    __table_args__ = (
        UniqueConstraint("employee_id", "skill_id", name="uq_employee_skill_recommendation"),
        Index("ix_skill_recommendations_employee", "employee_id"),
        Index("ix_skill_recommendations_status", "installation_status"),
    )


class RecruitmentProposal(Base):
    """HR recruitment proposal for new employees."""
    __tablename__ = "recruitment_proposals"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    company_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False)

    # Missing capability
    capability_gap: Mapped[str] = mapped_column(Text, nullable=False)
    required_skills: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    project_context: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    department_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("company_departments.id", ondelete="SET NULL"), nullable=True)

    # Analysis
    existing_employees_checked: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    github_sources_evaluated: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    recommended_approach: Mapped[str] = mapped_column(String(30), default="new_hire", nullable=False)

    # Proposed Employee
    proposed_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    proposed_title: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)
    proposed_job_description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    proposed_responsibilities: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    proposed_skills: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    proposed_permissions: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    proposed_salary_usd: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    employment_type: Mapped[EmploymentType] = mapped_column(SQLEnum(EmploymentType), default=EmploymentType.FULL_TIME, nullable=False)
    is_ai_agent: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    llm_config: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)

    # Approval workflow
    proposed_by_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("employees.id", ondelete="CASCADE"), nullable=False)
    approved_by_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("employees.id", ondelete="SET NULL"), nullable=True)

    status: Mapped[str] = mapped_column(String(30), default="draft", nullable=False)
    priority: Mapped[str] = mapped_column(String(20), default="normal", nullable=False)

    approval_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    rejection_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Result
    hired_employee_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("employees.id", ondelete="SET NULL"), nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )
    submitted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    approved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    company: Mapped["Company"] = relationship()
    department: Mapped[Optional["CompanyDepartment"]] = relationship()
    proposed_by: Mapped["Employee"] = relationship(foreign_keys=[proposed_by_id], back_populates="recruitment_proposals")
    approved_by: Mapped[Optional["Employee"]] = relationship(foreign_keys=[approved_by_id], back_populates="approved_recruitments")
    hired_employee: Mapped[Optional["Employee"]] = relationship(foreign_keys=[hired_employee_id])

    # Indexes
    __table_args__ = (
        Index("ix_recruitment_company_status", "company_id", "status"),
        Index("ix_recruitment_department", "department_id"),
        Index("ix_recruitment_proposed_by", "proposed_by_id"),
    )


class VerificationTask(Base):
    """Independent verification task from Verification Department."""
    __tablename__ = "verification_tasks"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    # Company & Project
    company_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False)
    project_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("projects.id", ondelete="SET NULL"), nullable=True)

    # Source task being verified
    source_type: Mapped[str] = mapped_column(String(50), nullable=False)
    source_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), nullable=False)
    project_task_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("project_tasks.id", ondelete="SET NULL"), nullable=True)

    # Verification Details
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    requirements_checked: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)

    # Risk & Priority
    risk_level: Mapped[VerificationRiskLevel] = mapped_column(SQLEnum(VerificationRiskLevel), default=VerificationRiskLevel.LOW, nullable=False)
    priority: Mapped[str] = mapped_column(String(20), default="normal", nullable=False)
    requires_second_verifier: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Assignment
    verifier_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("employees.id", ondelete="SET NULL"), nullable=True)
    second_verifier_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("employees.id", ondelete="SET NULL"), nullable=True)
    assigned_by_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("employees.id", ondelete="SET NULL"), nullable=True)

    # Completed by (the employee who did the original work)
    completed_by_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("employees.id", ondelete="SET NULL"), nullable=True)

    # Status
    status: Mapped[VerificationStatus] = mapped_column(SQLEnum(VerificationStatus), default=VerificationStatus.AWAITING_VERIFICATION, nullable=False)

    # Evidence Collection
    files_inspected: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    tests_executed: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    test_results: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    screenshots: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    logs: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    security_findings: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)

    # Decision
    verification_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    verification_decision: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    remaining_problems: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)

    # Final Decision
    final_decision: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    approved_for_release: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    assigned_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    verified_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    company: Mapped["Company"] = relationship(back_populates="verification_tasks")
    project: Mapped[Optional["Project"]] = relationship(back_populates="verification_tasks")
    project_task: Mapped[Optional["ProjectTask"]] = relationship(back_populates="verification_tasks")
    verifier: Mapped[Optional["Employee"]] = relationship(foreign_keys=[verifier_id], back_populates="assigned_verifications")
    second_verifier: Mapped[Optional["Employee"]] = relationship(foreign_keys=[second_verifier_id])
    completed_by: Mapped[Optional["Employee"]] = relationship(foreign_keys=[completed_by_id], back_populates="completed_verifications")
    assigned_by: Mapped[Optional["Employee"]] = relationship(foreign_keys=[assigned_by_id])

    # Indexes
    __table_args__ = (
        Index("ix_verification_company_status", "company_id", "status"),
        Index("ix_verification_project_status", "project_id", "status"),
        Index("ix_verification_source", "source_type", "source_id"),
        Index("ix_verification_verifier", "verifier_id"),
        Index("ix_verification_risk", "risk_level"),
    )


class CompanyFinance(Base):
    """Company-level financial tracking."""
    __tablename__ = "company_finances"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    company_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False)
    project_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("projects.id", ondelete="SET NULL"), nullable=True)
    department_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("company_departments.id", ondelete="SET NULL"), nullable=True)
    employee_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("employees.id", ondelete="SET NULL"), nullable=True)

    # Transaction
    transaction_type: Mapped[str] = mapped_column(String(50), nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    subcategory: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    amount_usd: Mapped[float] = mapped_column(Float, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)
    exchange_rate: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)

    # Details
    description: Mapped[str] = mapped_column(Text, nullable=False)
    reference_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    reference_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    # Dates
    transaction_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    period_start: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    period_end: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    # Approval
    approved_by_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("employees.id", ondelete="SET NULL"), nullable=True)
    approved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    company: Mapped["Company"] = relationship(back_populates="finances")
    project: Mapped[Optional["Project"]] = relationship()
    department: Mapped[Optional["CompanyDepartment"]] = relationship()
    employee: Mapped[Optional["Employee"]] = relationship(foreign_keys=[employee_id])
    approved_by: Mapped[Optional["Employee"]] = relationship(foreign_keys=[approved_by_id])

    # Indexes
    __table_args__ = (
        Index("ix_company_finances_company_date", "company_id", "transaction_date"),
        Index("ix_company_finances_project_date", "project_id", "transaction_date"),
        Index("ix_company_finances_category", "category"),
        Index("ix_company_finances_type", "transaction_type"),
    )


# Export all models
__all__ = [
    # Enums
    "CompanyStatus",
    "ProjectStatus",
    "ProjectType",
    "EmployeeStatus",
    "EmploymentType",
    "VerificationStatus",
    "VerificationRiskLevel",
    "SkillType",
    # Models
    "Company",
    "Project",
    "CompanyDepartment",
    "Employee",
    "ProjectEmployee",
    "ProjectTask",
    "ProjectMilestone",
    "ProjectBudget",
    "CompanySkill",
    "SkillRecommendation",
    "RecruitmentProposal",
    "VerificationTask",
    "CompanyFinance",
]