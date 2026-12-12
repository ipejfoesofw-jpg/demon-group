"""Pydantic schemas for DEMON GROUP Company models."""
from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import UUID
from pydantic import BaseModel, Field, EmailStr, ConfigDict

from app.models.company import (
    CompanyStatus,
    ProjectStatus,
    ProjectType,
    EmployeeStatus,
    EmploymentType,
    VerificationStatus,
    VerificationRiskLevel,
    SkillType,
)


# ==================== ENUM SCHEMAS ====================

class CompanyStatusSchema(BaseModel):
    value: CompanyStatus


class ProjectStatusSchema(BaseModel):
    value: ProjectStatus


class ProjectTypeSchema(BaseModel):
    value: ProjectType


class EmployeeStatusSchema(BaseModel):
    value: EmployeeStatus


class EmploymentTypeSchema(BaseModel):
    value: EmploymentType


class VerificationStatusSchema(BaseModel):
    value: VerificationStatus


class VerificationRiskLevelSchema(BaseModel):
    value: VerificationRiskLevel


class SkillTypeSchema(BaseModel):
    value: SkillType


# ==================== COMPANY SCHEMAS ====================

class CompanyBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    slug: str = Field(..., min_length=1, max_length=100)
    legal_name: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    mission_statement: Optional[str] = None
    vision_statement: Optional[str] = None
    primary_color: str = Field(default="#00d4aa", pattern=r"^#[0-9a-fA-F]{6}$")
    secondary_color: str = Field(default="#ffd600", pattern=r"^#[0-9a-fA-F]{6}$")
    default_currency: str = Field(default="USD", min_length=3, max_length=3)
    timezone: str = Field(default="UTC", max_length=50)
    monthly_budget_usd: Optional[float] = Field(None, ge=0)
    total_budget_usd: Optional[float] = Field(None, ge=0)


class CompanyCreate(CompanyBase):
    pass


class CompanyUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    legal_name: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    mission_statement: Optional[str] = None
    vision_statement: Optional[str] = None
    primary_color: Optional[str] = Field(None, pattern=r"^#[0-9a-fA-F]{6}$")
    secondary_color: Optional[str] = Field(None, pattern=r"^#[0-9a-fA-F]{6}$")
    default_currency: Optional[str] = Field(None, min_length=3, max_length=3)
    timezone: Optional[str] = Field(None, max_length=50)
    monthly_budget_usd: Optional[float] = Field(None, ge=0)
    total_budget_usd: Optional[float] = Field(None, ge=0)
    status: Optional[CompanyStatus] = None


class CompanyResponse(CompanyBase):
    id: UUID
    status: CompanyStatus
    founded_at: Optional[datetime]
    settings: Dict[str, Any]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==================== DEPARTMENT SCHEMAS ====================

class CompanyDepartmentBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    slug: str = Field(..., min_length=1, max_length=50)
    display_name: str = Field(..., min_length=1, max_length=100)
    description: str = Field(..., min_length=1)
    mission: str = Field(..., min_length=1)
    color: str = Field(..., pattern=r"^#[0-9a-fA-F]{6}$")
    icon: str = Field(..., min_length=1, max_length=50)
    parent_department_id: Optional[UUID] = None
    sort_order: int = Field(default=0, ge=0)
    max_employees: int = Field(default=50, ge=1)
    required_skills: List[str] = Field(default_factory=list)
    budget_usd: Optional[float] = Field(None, ge=0)
    performance_metrics: Dict[str, Any] = Field(default_factory=dict)
    okrs: Dict[str, Any] = Field(default_factory=dict)


class CompanyDepartmentCreate(CompanyDepartmentBase):
    company_id: UUID
    director_id: Optional[UUID] = None
    deputy_director_id: Optional[UUID] = None


class CompanyDepartmentUpdate(BaseModel):
    display_name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    mission: Optional[str] = None
    color: Optional[str] = Field(None, pattern=r"^#[0-9a-fA-F]{6}$")
    icon: Optional[str] = Field(None, min_length=1, max_length=50)
    parent_department_id: Optional[UUID] = None
    sort_order: Optional[int] = Field(None, ge=0)
    max_employees: Optional[int] = Field(None, ge=1)
    required_skills: Optional[List[str]] = None
    budget_usd: Optional[float] = Field(None, ge=0)
    performance_metrics: Optional[Dict[str, Any]] = None
    okrs: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None
    director_id: Optional[UUID] = None
    deputy_director_id: Optional[UUID] = None


class CompanyDepartmentResponse(CompanyDepartmentBase):
    id: UUID
    company_id: UUID
    director_id: Optional[UUID]
    deputy_director_id: Optional[UUID]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==================== EMPLOYEE SCHEMAS ====================

class EmployeeBase(BaseModel):
    employee_id: str = Field(..., min_length=1, max_length=50)
    full_name: str = Field(..., min_length=1, max_length=255)
    preferred_name: Optional[str] = Field(None, max_length=100)
    email: EmailStr
    avatar_url: Optional[str] = Field(None, max_length=500)
    pronouns: Optional[str] = Field(None, max_length=50)
    job_title: str = Field(..., min_length=1, max_length=150)
    role_level: str = Field(default="individual_contributor", max_length=50)
    employment_type: EmploymentType = EmploymentType.FULL_TIME
    job_description: str = Field(..., min_length=1)
    responsibilities: List[str] = Field(default_factory=list)
    authority_level: str = Field(default="standard", max_length=50)
    skills: List[Dict[str, Any]] = Field(default_factory=list)
    learning_history: List[Dict[str, Any]] = Field(default_factory=list)
    certifications: List[Dict[str, Any]] = Field(default_factory=list)
    permissions: List[str] = Field(default_factory=list)
    denied_permissions: List[str] = Field(default_factory=list)
    data_access_level: str = Field(default="standard", max_length=50)
    project_access: List[str] = Field(default_factory=list)
    is_ai_agent: bool = False
    llm_model: Optional[str] = Field(None, max_length=100)
    llm_temperature: Optional[float] = None
    llm_system_prompt: Optional[str] = None
    llm_max_tokens: Optional[int] = None
    agent_config: Dict[str, Any] = Field(default_factory=dict)


class EmployeeCreate(EmployeeBase):
    company_id: UUID
    department_id: Optional[UUID] = None
    reports_to_id: Optional[UUID] = None
    hire_date: datetime
    buddy_id: Optional[UUID] = None


class EmployeeUpdate(BaseModel):
    preferred_name: Optional[str] = Field(None, max_length=100)
    avatar_url: Optional[str] = Field(None, max_length=500)
    pronouns: Optional[str] = Field(None, max_length=50)
    job_title: Optional[str] = Field(None, min_length=1, max_length=150)
    role_level: Optional[str] = Field(None, max_length=50)
    employment_type: Optional[EmploymentType] = None
    department_id: Optional[UUID] = None
    reports_to_id: Optional[UUID] = None
    job_description: Optional[str] = None
    responsibilities: Optional[List[str]] = None
    authority_level: Optional[str] = Field(None, max_length=50)
    skills: Optional[List[Dict[str, Any]]] = None
    learning_history: Optional[List[Dict[str, Any]]] = None
    certifications: Optional[List[Dict[str, Any]]] = None
    permissions: Optional[List[str]] = None
    denied_permissions: Optional[List[str]] = None
    data_access_level: Optional[str] = Field(None, max_length=50)
    project_access: Optional[List[str]] = None
    status: Optional[EmployeeStatus] = None
    is_ai_agent: Optional[bool] = None
    llm_model: Optional[str] = Field(None, max_length=100)
    llm_temperature: Optional[float] = None
    llm_system_prompt: Optional[str] = None
    llm_max_tokens: Optional[int] = None
    agent_config: Optional[Dict[str, Any]] = None
    buddy_id: Optional[UUID] = None


class EmployeeResponse(EmployeeBase):
    id: UUID
    company_id: UUID
    department_id: Optional[UUID]
    reports_to_id: Optional[UUID]
    status: EmployeeStatus
    hire_date: datetime
    termination_date: Optional[datetime]
    termination_reason: Optional[str]
    onboarding_completed: bool
    onboarding_steps: List[Dict[str, Any]]
    buddy_id: Optional[UUID]
    work_history: List[Dict[str, Any]]
    performance_reviews: List[Dict[str, Any]]
    current_performance_score: Optional[float]
    last_active_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class EmployeeSummary(BaseModel):
    """Lightweight employee summary for lists."""
    id: UUID
    employee_id: str
    full_name: str
    preferred_name: Optional[str]
    email: str
    job_title: str
    role_level: str
    employment_type: EmploymentType
    department_id: Optional[UUID]
    status: EmployeeStatus
    is_ai_agent: bool
    avatar_url: Optional[str]

    model_config = ConfigDict(from_attributes=True)


# ==================== PROJECT EMPLOYEE SCHEMAS ====================

class ProjectEmployeeBase(BaseModel):
    project_role: str = Field(..., min_length=1, max_length=100)
    project_permissions: List[str] = Field(default_factory=list)
    allocation_percentage: int = Field(default=100, ge=1, le=100)
    start_date: datetime
    end_date: Optional[datetime] = None


class ProjectEmployeeCreate(ProjectEmployeeBase):
    project_id: UUID
    employee_id: UUID


class ProjectEmployeeUpdate(BaseModel):
    project_role: Optional[str] = Field(None, min_length=1, max_length=100)
    project_permissions: Optional[List[str]] = None
    allocation_percentage: Optional[int] = Field(None, ge=1, le=100)
    end_date: Optional[datetime] = None
    is_active: Optional[bool] = None


class ProjectEmployeeResponse(ProjectEmployeeBase):
    id: UUID
    project_id: UUID
    employee_id: UUID
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==================== PROJECT SCHEMAS ====================

class ProjectBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    slug: str = Field(..., min_length=1, max_length=100)
    display_name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    long_description: Optional[str] = None
    project_type: ProjectType = ProjectType.PRODUCT
    primary_color: str = Field(default="#00d4aa", pattern=r"^#[0-9a-fA-F]{6}$")
    secondary_color: str = Field(default="#ffd600", pattern=r"^#[0-9a-fA-F]{6}$")
    icon: Optional[str] = Field(None, max_length=50)
    product_url: Optional[str] = Field(None, max_length=500)
    repository_url: Optional[str] = Field(None, max_length=500)
    documentation_url: Optional[str] = Field(None, max_length=500)
    objectives: List[str] = Field(default_factory=list)
    success_metrics: Dict[str, Any] = Field(default_factory=dict)
    roadmap: Dict[str, Any] = Field(default_factory=dict)
    database_schema: Optional[str] = Field(None, max_length=100)
    api_namespace: Optional[str] = Field(None, max_length=100)
    permissions_config: Dict[str, Any] = Field(default_factory=dict)
    allowed_roles: List[str] = Field(default_factory=list)
    restricted_data_categories: List[str] = Field(default_factory=list)
    budget_usd: Optional[float] = Field(None, ge=0)
    currency: str = Field(default="USD", min_length=3, max_length=3)
    start_date: Optional[datetime] = None
    target_launch_date: Optional[datetime] = None


class ProjectCreate(ProjectBase):
    company_id: UUID
    project_manager_id: Optional[UUID] = None
    executive_sponsor_id: Optional[UUID] = None


class ProjectUpdate(BaseModel):
    display_name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    long_description: Optional[str] = None
    project_type: Optional[ProjectType] = None
    primary_color: Optional[str] = Field(None, pattern=r"^#[0-9a-fA-F]{6}$")
    secondary_color: Optional[str] = Field(None, pattern=r"^#[0-9a-fA-F]{6}$")
    icon: Optional[str] = Field(None, max_length=50)
    product_url: Optional[str] = Field(None, max_length=500)
    repository_url: Optional[str] = Field(None, max_length=500)
    documentation_url: Optional[str] = Field(None, max_length=500)
    project_manager_id: Optional[UUID] = None
    executive_sponsor_id: Optional[UUID] = None
    objectives: Optional[List[str]] = None
    success_metrics: Optional[Dict[str, Any]] = None
    roadmap: Optional[Dict[str, Any]] = None
    database_schema: Optional[str] = Field(None, max_length=100)
    api_namespace: Optional[str] = Field(None, max_length=100)
    permissions_config: Optional[Dict[str, Any]] = None
    allowed_roles: Optional[List[str]] = None
    restricted_data_categories: Optional[List[str]] = None
    budget_usd: Optional[float] = Field(None, ge=0)
    currency: Optional[str] = Field(None, min_length=3, max_length=3)
    start_date: Optional[datetime] = None
    target_launch_date: Optional[datetime] = None
    status: Optional[ProjectStatus] = None


class ProjectResponse(ProjectBase):
    id: UUID
    company_id: UUID
    project_manager_id: Optional[UUID]
    executive_sponsor_id: Optional[UUID]
    status: ProjectStatus
    spent_usd: float
    actual_launch_date: Optional[datetime]
    archived_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==================== PROJECT TASK SCHEMAS ====================

class ProjectTaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: str = Field(..., min_length=1)
    objective: str = Field(..., min_length=1)
    acceptance_criteria: List[str] = Field(default_factory=list)
    task_type: str = Field(default="development", max_length=50)
    priority: str = Field(default="normal", max_length=20)
    estimated_hours: Optional[float] = Field(None, ge=0)
    required_skills: List[str] = Field(default_factory=list)
    input_data: Dict[str, Any] = Field(default_factory=dict)
    expected_output: Dict[str, Any] = Field(default_factory=dict)
    verification_risk_level: VerificationRiskLevel = VerificationRiskLevel.LOW
    requires_second_verifier: bool = False
    estimated_cost_usd: Optional[float] = Field(None, ge=0)
    deadline: Optional[datetime] = None


class ProjectTaskCreate(ProjectTaskBase):
    project_id: UUID
    assigned_to_id: Optional[UUID] = None
    assigned_by_id: Optional[UUID] = None
    parent_task_id: Optional[UUID] = None
    depends_on: List[UUID] = Field(default_factory=list)


class ProjectTaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    objective: Optional[str] = None
    acceptance_criteria: Optional[List[str]] = None
    task_type: Optional[str] = Field(None, max_length=50)
    priority: Optional[str] = Field(None, max_length=20)
    estimated_hours: Optional[float] = Field(None, ge=0)
    assigned_to_id: Optional[UUID] = None
    assigned_by_id: Optional[UUID] = None
    required_skills: Optional[List[str]] = None
    input_data: Optional[Dict[str, Any]] = None
    expected_output: Optional[Dict[str, Any]] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    verification_status: Optional[VerificationStatus] = None
    verification_risk_level: Optional[VerificationRiskLevel] = None
    requires_second_verifier: Optional[bool] = None
    verifier_id: Optional[UUID] = None
    second_verifier_id: Optional[UUID] = None
    verification_evidence: Optional[Dict[str, Any]] = None
    verification_notes: Optional[str] = None
    verification_decision: Optional[str] = None
    parent_task_id: Optional[UUID] = None
    depends_on: Optional[List[UUID]] = None
    status: Optional[str] = Field(None, max_length=30)
    estimated_cost_usd: Optional[float] = Field(None, ge=0)
    actual_cost_usd: Optional[float] = Field(None, ge=0)
    deadline: Optional[datetime] = None


class ProjectTaskResponse(ProjectTaskBase):
    id: UUID
    project_id: UUID
    assigned_to_id: Optional[UUID]
    assigned_by_id: Optional[UUID]
    verifier_id: Optional[UUID]
    second_verifier_id: Optional[UUID]
    verification_status: VerificationStatus
    verification_evidence: Dict[str, Any]
    verification_notes: Optional[str]
    verification_decision: Optional[str]
    verified_at: Optional[datetime]
    parent_task_id: Optional[UUID]
    depends_on: List[UUID]
    status: str
    actual_hours: float
    actual_cost_usd: float
    assigned_at: Optional[datetime]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==================== PROJECT MILESTONE SCHEMAS ====================

class ProjectMilestoneBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    target_date: datetime
    success_criteria: List[str] = Field(default_factory=list)


class ProjectMilestoneCreate(ProjectMilestoneBase):
    project_id: UUID
    task_id: Optional[UUID] = None


class ProjectMilestoneUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    target_date: Optional[datetime] = None
    status: Optional[str] = Field(None, max_length=30)
    completion_percentage: Optional[int] = Field(None, ge=0, le=100)
    success_criteria: Optional[List[str]] = None


class ProjectMilestoneResponse(ProjectMilestoneBase):
    id: UUID
    project_id: UUID
    task_id: Optional[UUID]
    actual_date: Optional[datetime]
    status: str
    completion_percentage: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==================== PROJECT BUDGET SCHEMAS ====================

class ProjectBudgetBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    category: str = Field(..., min_length=1, max_length=50)
    allocated_usd: float = Field(..., ge=0)
    period_start: datetime
    period_end: datetime


class ProjectBudgetCreate(ProjectBudgetBase):
    project_id: UUID


class ProjectBudgetUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    category: Optional[str] = Field(None, min_length=1, max_length=50)
    allocated_usd: Optional[float] = Field(None, ge=0)
    spent_usd: Optional[float] = Field(None, ge=0)
    committed_usd: Optional[float] = Field(None, ge=0)
    period_start: Optional[datetime] = None
    period_end: Optional[datetime] = None
    status: Optional[str] = Field(None, max_length=30)


class ProjectBudgetResponse(ProjectBudgetBase):
    id: UUID
    project_id: UUID
    spent_usd: float
    committed_usd: float
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==================== COMPANY SKILL SCHEMAS ====================

class CompanySkillBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    display_name: str = Field(..., min_length=1, max_length=255)
    description: str = Field(..., min_length=1)
    version: str = Field(..., min_length=1, max_length=50)
    skill_type: SkillType
    category: str = Field(..., min_length=1, max_length=100)
    subcategory: Optional[str] = Field(None, max_length=100)
    tags: List[str] = Field(default_factory=list)
    source_type: str = Field(default="INTERNAL", max_length=50)
    source_url: Optional[str] = Field(None, max_length=500)
    code_repo: Optional[str] = Field(None, max_length=500)
    entry_point: Optional[str] = Field(None, max_length=255)
    dependencies: List[Dict[str, Any]] = Field(default_factory=list)
    python_version: str = Field(default=">=3.11", max_length=20)
    required_permissions: List[str] = Field(default_factory=list)
    denied_permissions: List[str] = Field(default_factory=list)
    risk_level: str = Field(default="low", max_length=20)
    resource_limits: Dict[str, Any] = Field(default_factory=dict)
    documentation: Optional[str] = None
    examples: List[Dict[str, Any]] = Field(default_factory=list)
    test_cases: List[Dict[str, Any]] = Field(default_factory=list)
    evaluation_criteria: Dict[str, Any] = Field(default_factory=dict)
    learning_path: Optional[Dict[str, Any]] = None
    estimated_learning_hours: Optional[float] = Field(None, ge=0)
    certification_available: bool = False


class CompanySkillCreate(CompanySkillBase):
    company_id: UUID


class CompanySkillUpdate(BaseModel):
    display_name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    version: Optional[str] = Field(None, min_length=1, max_length=50)
    skill_type: Optional[SkillType] = None
    category: Optional[str] = Field(None, min_length=1, max_length=100)
    subcategory: Optional[str] = Field(None, max_length=100)
    tags: Optional[List[str]] = None
    source_type: Optional[str] = Field(None, max_length=50)
    source_url: Optional[str] = Field(None, max_length=500)
    code_repo: Optional[str] = Field(None, max_length=500)
    entry_point: Optional[str] = Field(None, max_length=255)
    dependencies: Optional[List[Dict[str, Any]]] = None
    python_version: Optional[str] = Field(None, max_length=20)
    required_permissions: Optional[List[str]] = None
    denied_permissions: Optional[List[str]] = None
    risk_level: Optional[str] = Field(None, max_length=20)
    security_scan: Optional[Dict[str, Any]] = None
    sandbox_test: Optional[Dict[str, Any]] = None
    resource_limits: Optional[Dict[str, Any]] = None
    status: Optional[str] = Field(None, max_length=30)
    documentation: Optional[str] = None
    examples: Optional[List[Dict[str, Any]]] = None
    test_cases: Optional[List[Dict[str, Any]]] = None
    evaluation_criteria: Optional[Dict[str, Any]] = None
    learning_path: Optional[Dict[str, Any]] = None
    estimated_learning_hours: Optional[float] = Field(None, ge=0)
    certification_available: Optional[bool] = None


class CompanySkillResponse(CompanySkillBase):
    id: UUID
    company_id: UUID
    status: str
    installed_at: Optional[datetime]
    installed_by_id: Optional[UUID]
    approved_by_id: Optional[UUID]
    approved_at: Optional[datetime]
    deprecated_at: Optional[datetime]
    deprecation_reason: Optional[str]
    assigned_employees: List[UUID]
    last_scan_at: Optional[datetime]
    security_scan: Optional[Dict[str, Any]]
    sandbox_test: Optional[Dict[str, Any]]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==================== SKILL RECOMMENDATION SCHEMAS ====================

class SkillRecommendationBase(BaseModel):
    recommendation_type: str = Field(default="self_requested", max_length=30)
    reason: str = Field(..., min_length=1)
    project_context: Optional[str] = None
    urgency: str = Field(default="normal", max_length=20)


class SkillRecommendationCreate(SkillRecommendationBase):
    employee_id: UUID
    skill_id: UUID
    recommended_by_id: Optional[UUID] = None


class SkillRecommendationUpdate(BaseModel):
    hr_evaluation: Optional[Dict[str, Any]] = None
    approved: Optional[bool] = None
    approved_by_id: Optional[UUID] = None
    rejection_reason: Optional[str] = None
    installation_status: Optional[str] = Field(None, max_length=30)
    installation_id: Optional[UUID] = None


class SkillRecommendationResponse(SkillRecommendationBase):
    id: UUID
    employee_id: UUID
    skill_id: UUID
    recommended_by_id: Optional[UUID]
    hr_evaluation: Optional[Dict[str, Any]]
    approved: Optional[bool]
    approved_by_id: Optional[UUID]
    approved_at: Optional[datetime]
    rejection_reason: Optional[str]
    installation_status: str
    installation_id: Optional[UUID]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==================== RECRUITMENT PROPOSAL SCHEMAS ====================

class RecruitmentProposalBase(BaseModel):
    capability_gap: str = Field(..., min_length=1)
    required_skills: List[str] = Field(default_factory=list)
    project_context: Optional[str] = None
    existing_employees_checked: List[Dict[str, Any]] = Field(default_factory=list)
    github_sources_evaluated: List[Dict[str, Any]] = Field(default_factory=list)
    recommended_approach: str = Field(default="new_hire", max_length=30)
    proposed_name: Optional[str] = Field(None, max_length=255)
    proposed_title: Optional[str] = Field(None, max_length=150)
    proposed_job_description: Optional[str] = None
    proposed_responsibilities: List[str] = Field(default_factory=list)
    proposed_skills: List[str] = Field(default_factory=list)
    proposed_permissions: List[str] = Field(default_factory=list)
    proposed_salary_usd: Optional[float] = Field(None, ge=0)
    employment_type: EmploymentType = EmploymentType.FULL_TIME
    is_ai_agent: bool = False
    llm_config: Optional[Dict[str, Any]] = None
    priority: str = Field(default="normal", max_length=20)


class RecruitmentProposalCreate(RecruitmentProposalBase):
    company_id: UUID
    proposed_by_id: UUID
    department_id: Optional[UUID] = None


class RecruitmentProposalUpdate(BaseModel):
    capability_gap: Optional[str] = None
    required_skills: Optional[List[str]] = None
    project_context: Optional[str] = None
    existing_employees_checked: Optional[List[Dict[str, Any]]] = None
    github_sources_evaluated: Optional[List[Dict[str, Any]]] = None
    recommended_approach: Optional[str] = Field(None, max_length=30)
    proposed_name: Optional[str] = Field(None, max_length=255)
    proposed_title: Optional[str] = Field(None, max_length=150)
    proposed_job_description: Optional[str] = None
    proposed_responsibilities: Optional[List[str]] = None
    proposed_skills: Optional[List[str]] = None
    proposed_permissions: Optional[List[str]] = None
    proposed_salary_usd: Optional[float] = Field(None, ge=0)
    employment_type: Optional[EmploymentType] = None
    is_ai_agent: Optional[bool] = None
    llm_config: Optional[Dict[str, Any]] = None
    status: Optional[str] = Field(None, max_length=30)
    priority: Optional[str] = Field(None, max_length=20)
    approval_notes: Optional[str] = None
    rejection_reason: Optional[str] = None


class RecruitmentProposalResponse(RecruitmentProposalBase):
    id: UUID
    company_id: UUID
    department_id: Optional[UUID]
    proposed_by_id: UUID
    approved_by_id: Optional[UUID]
    status: str
    approval_notes: Optional[str]
    rejection_reason: Optional[str]
    hired_employee_id: Optional[UUID]
    submitted_at: Optional[datetime]
    approved_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==================== VERIFICATION TASK SCHEMAS ====================

class VerificationTaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: str = Field(..., min_length=1)
    requirements_checked: List[str] = Field(default_factory=list)
    risk_level: VerificationRiskLevel = VerificationRiskLevel.LOW
    priority: str = Field(default="normal", max_length=20)
    requires_second_verifier: bool = False


class VerificationTaskCreate(VerificationTaskBase):
    company_id: UUID
    source_type: str = Field(..., min_length=1, max_length=50)
    source_id: UUID
    project_id: Optional[UUID] = None
    project_task_id: Optional[UUID] = None
    verifier_id: Optional[UUID] = None
    second_verifier_id: Optional[UUID] = None
    assigned_by_id: Optional[UUID] = None
    completed_by_id: Optional[UUID] = None


class VerificationTaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    requirements_checked: Optional[List[str]] = None
    risk_level: Optional[VerificationRiskLevel] = None
    priority: Optional[str] = Field(None, max_length=20)
    requires_second_verifier: Optional[bool] = None
    verifier_id: Optional[UUID] = None
    second_verifier_id: Optional[UUID] = None
    assigned_by_id: Optional[UUID] = None
    completed_by_id: Optional[UUID] = None
    status: Optional[VerificationStatus] = None
    files_inspected: Optional[List[str]] = None
    tests_executed: Optional[List[Dict[str, Any]]] = None
    test_results: Optional[Dict[str, Any]] = None
    screenshots: Optional[List[str]] = None
    logs: Optional[List[str]] = None
    security_findings: Optional[List[Dict[str, Any]]] = None
    verification_notes: Optional[str] = None
    verification_decision: Optional[str] = None
    remaining_problems: Optional[List[str]] = None
    final_decision: Optional[str] = None
    approved_for_release: Optional[bool] = None


class VerificationTaskResponse(VerificationTaskBase):
    id: UUID
    company_id: UUID
    project_id: Optional[UUID]
    source_type: str
    source_id: UUID
    project_task_id: Optional[UUID]
    verifier_id: Optional[UUID]
    second_verifier_id: Optional[UUID]
    assigned_by_id: Optional[UUID]
    completed_by_id: Optional[UUID]
    status: VerificationStatus
    files_inspected: List[str]
    tests_executed: List[Dict[str, Any]]
    test_results: Dict[str, Any]
    screenshots: List[str]
    logs: List[str]
    security_findings: List[Dict[str, Any]]
    verification_notes: Optional[str]
    verification_decision: Optional[str]
    remaining_problems: List[str]
    final_decision: Optional[str]
    approved_for_release: bool
    assigned_at: Optional[datetime]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    verified_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==================== COMPANY FINANCE SCHEMAS ====================

class CompanyFinanceBase(BaseModel):
    transaction_type: str = Field(..., min_length=1, max_length=50)
    category: str = Field(..., min_length=1, max_length=50)
    subcategory: Optional[str] = Field(None, max_length=100)
    amount_usd: float
    currency: str = Field(default="USD", min_length=3, max_length=3)
    exchange_rate: float = Field(default=1.0, gt=0)
    description: str = Field(..., min_length=1)
    reference_id: Optional[str] = Field(None, max_length=100)
    reference_type: Optional[str] = Field(None, max_length=50)
    transaction_date: datetime
    period_start: datetime
    period_end: datetime


class CompanyFinanceCreate(CompanyFinanceBase):
    company_id: UUID
    project_id: Optional[UUID] = None
    department_id: Optional[UUID] = None
    employee_id: Optional[UUID] = None
    approved_by_id: Optional[UUID] = None


class CompanyFinanceUpdate(BaseModel):
    transaction_type: Optional[str] = Field(None, min_length=1, max_length=50)
    category: Optional[str] = Field(None, min_length=1, max_length=50)
    subcategory: Optional[str] = Field(None, max_length=100)
    amount_usd: Optional[float] = None
    currency: Optional[str] = Field(None, min_length=3, max_length=3)
    exchange_rate: Optional[float] = Field(None, gt=0)
    description: Optional[str] = None
    reference_id: Optional[str] = Field(None, max_length=100)
    reference_type: Optional[str] = Field(None, max_length=50)
    transaction_date: Optional[datetime] = None
    period_start: Optional[datetime] = None
    period_end: Optional[datetime] = None
    approved_by_id: Optional[UUID] = None
    approved_at: Optional[datetime] = None


class CompanyFinanceResponse(CompanyFinanceBase):
    id: UUID
    company_id: UUID
    project_id: Optional[UUID]
    department_id: Optional[UUID]
    employee_id: Optional[UUID]
    approved_by_id: Optional[UUID]
    approved_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==================== DASHBOARD/REPORT SCHEMAS ====================

class ProjectDashboard(BaseModel):
    project: Dict[str, Any]
    task_stats: Dict[str, int]
    milestones: List[Dict[str, Any]]
    team: Dict[str, Any]
    budget: Dict[str, Any]


class VerificationStatistics(BaseModel):
    total: int
    by_status: Dict[str, int]
    by_risk_level: Dict[str, int]
    by_verifier: Dict[str, int]
    average_time_to_complete_hours: float
    pass_rate: float
    requires_second_verifier_count: int


class VerifierWorkload(BaseModel):
    pending_count: int
    in_progress_count: int
    high_risk_count: int
    tasks: List[Dict[str, Any]]


class FinanceSummary(BaseModel):
    total_income: float
    total_expenses: float
    by_category: Dict[str, float]
    by_type: Dict[str, float]
    by_project: Dict[str, float]
    by_department: Dict[str, float]
    transaction_count: int
    net: float