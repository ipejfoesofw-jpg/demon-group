"""DEMON GROUP Company API endpoints."""
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_active_user, require_permission
from app.models.user import User
from app.schemas.company import (
    CompanyCreate,
    CompanyUpdate,
    CompanyResponse,
    CompanyDepartmentCreate,
    CompanyDepartmentUpdate,
    CompanyDepartmentResponse,
    EmployeeCreate,
    EmployeeUpdate,
    EmployeeResponse,
    EmployeeSummary,
    ProjectEmployeeCreate,
    ProjectEmployeeUpdate,
    ProjectEmployeeResponse,
    ProjectCreate,
    ProjectUpdate,
    ProjectResponse,
    ProjectTaskCreate,
    ProjectTaskUpdate,
    ProjectTaskResponse,
    ProjectMilestoneCreate,
    ProjectMilestoneUpdate,
    ProjectMilestoneResponse,
    ProjectBudgetCreate,
    ProjectBudgetUpdate,
    ProjectBudgetResponse,
    CompanySkillCreate,
    CompanySkillUpdate,
    CompanySkillResponse,
    SkillRecommendationCreate,
    SkillRecommendationUpdate,
    SkillRecommendationResponse,
    RecruitmentProposalCreate,
    RecruitmentProposalUpdate,
    RecruitmentProposalResponse,
    VerificationTaskCreate,
    VerificationTaskUpdate,
    VerificationTaskResponse,
    CompanyFinanceCreate,
    CompanyFinanceUpdate,
    CompanyFinanceResponse,
    ProjectDashboard,
    VerificationStatistics,
    VerifierWorkload,
    FinanceSummary,
)
from app.services.hr_service import HRService
from app.services.verification_service import VerificationService
from app.services.project_service import ProjectService

router = APIRouter(prefix="/companies", tags=["companies"])


# ==================== DEPENDENCY INJECTION ====================

def get_hr_service(db: AsyncSession = Depends(get_db)) -> HRService:
    return HRService(db)


def get_verification_service(db: AsyncSession = Depends(get_db)) -> VerificationService:
    return VerificationService(db)


def get_project_service(db: AsyncSession = Depends(get_db)) -> ProjectService:
    return ProjectService(db)


# ==================== COMPANY ENDPOINTS ====================

@router.post("", response_model=CompanyResponse, status_code=status.HTTP_201_CREATED)
async def create_company(
    company_data: CompanyCreate,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("company:write")),
):
    """Create a new company (DEMON GROUP)."""
    return await hr.create_company(**company_data.model_dump())


@router.get("", response_model=List[CompanyResponse])
async def list_companies(
    status: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("company:read")),
):
    """List all companies."""
    company_status = None
    if status:
        from app.models.company import CompanyStatus
        try:
            company_status = CompanyStatus(status)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid status")
    return await hr.list_companies(status=company_status, skip=skip, limit=limit)


@router.get("/{company_id}", response_model=CompanyResponse)
async def get_company(
    company_id: UUID,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("company:read")),
):
    """Get company by ID."""
    company = await hr.get_company(company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    return company


@router.get("/slug/{slug}", response_model=CompanyResponse)
async def get_company_by_slug(
    slug: str,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("company:read")),
):
    """Get company by slug."""
    company = await hr.get_company_by_slug(slug)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    return company


@router.patch("/{company_id}", response_model=CompanyResponse)
async def update_company(
    company_id: UUID,
    update_data: CompanyUpdate,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("company:write")),
):
    """Update company."""
    company = await hr.update_company(company_id, update_data.model_dump(exclude_unset=True))
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    return company


# ==================== DEPARTMENT ENDPOINTS ====================

@router.post("/{company_id}/departments", response_model=CompanyDepartmentResponse, status_code=status.HTTP_201_CREATED)
async def create_department(
    company_id: UUID,
    department_data: CompanyDepartmentCreate,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("company:write")),
):
    """Create a new department."""
    if department_data.company_id != company_id:
        raise HTTPException(status_code=400, detail="Company ID mismatch")
    return await hr.create_department(**department_data.model_dump())


@router.get("/{company_id}/departments", response_model=List[CompanyDepartmentResponse])
async def list_departments(
    company_id: UUID,
    parent_department_id: Optional[UUID] = Query(None),
    is_active: Optional[bool] = Query(None),
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("company:read")),
):
    """List departments for a company."""
    return await hr.list_departments(company_id, parent_department_id, is_active)


@router.get("/{company_id}/departments/tree", response_model=List[CompanyDepartmentResponse])
async def get_department_tree(
    company_id: UUID,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("company:read")),
):
    """Get full department hierarchy."""
    return await hr.get_department_tree(company_id)


@router.get("/departments/{department_id}", response_model=CompanyDepartmentResponse)
async def get_department(
    department_id: UUID,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("company:read")),
):
    """Get department by ID."""
    department = await hr.get_department(department_id)
    if not department:
        raise HTTPException(status_code=404, detail="Department not found")
    return department


@router.patch("/departments/{department_id}", response_model=CompanyDepartmentResponse)
async def update_department(
    department_id: UUID,
    update_data: CompanyDepartmentUpdate,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("company:write")),
):
    """Update department."""
    department = await hr.update_department(department_id, update_data.model_dump(exclude_unset=True))
    if not department:
        raise HTTPException(status_code=404, detail="Department not found")
    return department


@router.post("/departments/{department_id}/director/{director_id}", response_model=CompanyDepartmentResponse)
async def assign_director(
    department_id: UUID,
    director_id: UUID,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("company:write")),
):
    """Assign director to department."""
    department = await hr.assign_director(department_id, director_id)
    if not department:
        raise HTTPException(status_code=404, detail="Department not found")
    return department


# ==================== EMPLOYEE ENDPOINTS ====================

@router.post("/{company_id}/employees", response_model=EmployeeResponse, status_code=status.HTTP_201_CREATED)
async def create_employee(
    company_id: UUID,
    employee_data: EmployeeCreate,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("employee:write")),
):
    """Create a new employee."""
    if employee_data.company_id != company_id:
        raise HTTPException(status_code=400, detail="Company ID mismatch")
    return await hr.create_employee(**employee_data.model_dump())


@router.get("/{company_id}/employees", response_model=List[EmployeeSummary])
async def list_employees(
    company_id: UUID,
    department_id: Optional[UUID] = Query(None),
    status: Optional[str] = Query(None),
    is_ai_agent: Optional[bool] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("employee:read")),
):
    """List employees for a company."""
    emp_status = None
    if status:
        from app.models.company import EmployeeStatus
        try:
            emp_status = EmployeeStatus(status)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid status")
    employees = await hr.list_employees(company_id, department_id, emp_status, is_ai_agent, skip, limit)
    return [EmployeeSummary.model_validate(e) for e in employees]


@router.get("/employees/{employee_id}", response_model=EmployeeResponse)
async def get_employee(
    employee_id: UUID,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("employee:read")),
):
    """Get employee by ID."""
    employee = await hr.get_employee(employee_id)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee


@router.get("/{company_id}/employees/email/{email}", response_model=EmployeeResponse)
async def get_employee_by_email(
    company_id: UUID,
    email: str,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("employee:read")),
):
    """Get employee by email."""
    employee = await hr.get_employee_by_email(company_id, email)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee


@router.get("/{company_id}/employees/employee_id/{employee_id_str}", response_model=EmployeeResponse)
async def get_employee_by_employee_id(
    company_id: UUID,
    employee_id_str: str,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("employee:read")),
):
    """Get employee by employee_id."""
    employee = await hr.get_employee_by_employee_id(company_id, employee_id_str)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee


@router.patch("/employees/{employee_id}", response_model=EmployeeResponse)
async def update_employee(
    employee_id: UUID,
    update_data: EmployeeUpdate,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("employee:write")),
):
    """Update employee."""
    employee = await hr.update_employee(employee_id, update_data.model_dump(exclude_unset=True))
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee


@router.post("/employees/{employee_id}/terminate", response_model=EmployeeResponse)
async def terminate_employee(
    employee_id: UUID,
    termination_reason: str,
    termination_date: Optional[str] = None,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("employee:write")),
):
    """Terminate an employee."""
    from datetime import datetime
    term_date = None
    if termination_date:
        term_date = datetime.fromisoformat(termination_date.replace('Z', '+00:00'))
    employee = await hr.terminate_employee(employee_id, termination_reason, term_date)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee


@router.post("/employees/{employee_id}/performance-review", response_model=EmployeeResponse)
async def add_performance_review(
    employee_id: UUID,
    review_data: dict,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("employee:write")),
):
    """Add a performance review."""
    employee = await hr.add_performance_review(employee_id, review_data)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee


@router.post("/employees/{employee_id}/learning", response_model=EmployeeResponse)
async def add_learning_record(
    employee_id: UUID,
    learning_data: dict,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("employee:write")),
):
    """Add a learning record."""
    employee = await hr.add_learning_record(employee_id, learning_data)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee


@router.post("/employees/{employee_id}/skills", response_model=EmployeeResponse)
async def add_skill_to_employee(
    employee_id: UUID,
    skill_data: dict,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("employee:write")),
):
    """Add a skill to employee."""
    employee = await hr.add_skill_to_employee(employee_id, skill_data)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee


@router.get("/employees/{employee_id}/reports", response_model=List[EmployeeSummary])
async def get_direct_reports(
    employee_id: UUID,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("employee:read")),
):
    """Get direct reports for a manager."""
    reports = await hr.get_direct_reports(employee_id)
    return [EmployeeSummary.model_validate(r) for r in reports]


# ==================== PROJECT EMPLOYEE ASSIGNMENT ENDPOINTS ====================

@router.post("/projects/{project_id}/employees", response_model=ProjectEmployeeResponse, status_code=status.HTTP_201_CREATED)
async def assign_employee_to_project(
    project_id: UUID,
    assignment_data: ProjectEmployeeCreate,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("project:write")),
):
    """Assign an employee to a project."""
    if assignment_data.project_id != project_id:
        raise HTTPException(status_code=400, detail="Project ID mismatch")
    return await hr.assign_employee_to_project(**assignment_data.model_dump())


@router.get("/projects/{project_id}/employees", response_model=List[ProjectEmployeeResponse])
async def get_project_assignments(
    project_id: UUID,
    is_active: Optional[bool] = Query(None),
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("project:read")),
):
    """Get all employee assignments for a project."""
    return await hr.get_project_assignments(project_id, is_active)


@router.get("/employees/{employee_id}/projects", response_model=List[ProjectEmployeeResponse])
async def get_employee_projects(
    employee_id: UUID,
    is_active: Optional[bool] = Query(None),
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("project:read")),
):
    """Get all project assignments for an employee."""
    return await hr.get_employee_projects(employee_id, is_active)


@router.delete("/projects/{project_id}/employees/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_employee_from_project(
    project_id: UUID,
    employee_id: UUID,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("project:write")),
):
    """Remove employee from project."""
    success = await hr.remove_employee_from_project(project_id, employee_id)
    if not success:
        raise HTTPException(status_code=404, detail="Assignment not found")


# ==================== COMPANY SKILL ENDPOINTS ====================

@router.post("/{company_id}/skills", response_model=CompanySkillResponse, status_code=status.HTTP_201_CREATED)
async def create_skill(
    company_id: UUID,
    skill_data: CompanySkillCreate,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("skill:write")),
):
    """Create a skill in the company registry."""
    if skill_data.company_id != company_id:
        raise HTTPException(status_code=400, detail="Company ID mismatch")
    return await hr.create_skill(**skill_data.model_dump())


@router.get("/{company_id}/skills", response_model=List[CompanySkillResponse])
async def list_skills(
    company_id: UUID,
    skill_type: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    risk_level: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("skill:read")),
):
    """List skills in the company registry."""
    from app.models.company import SkillType
    st = None
    if skill_type:
        try:
            st = SkillType(skill_type)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid skill type")
    return await hr.list_skills(company_id, st, category, status, risk_level, skip, limit)


@router.get("/skills/{skill_id}", response_model=CompanySkillResponse)
async def get_skill(
    skill_id: UUID,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("skill:read")),
):
    """Get skill by ID."""
    skill = await hr.get_skill(skill_id)
    if not skill:
        raise HTTPException(status_code=404, detail="Skill not found")
    return skill


@router.patch("/skills/{skill_id}", response_model=CompanySkillResponse)
async def update_skill(
    skill_id: UUID,
    update_data: CompanySkillUpdate,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("skill:write")),
):
    """Update skill."""
    # This would need an update_skill method in HRService
    raise HTTPException(status_code=501, detail="Not implemented")


@router.post("/skills/{skill_id}/approve/{approved_by_id}", response_model=CompanySkillResponse)
async def approve_skill(
    skill_id: UUID,
    approved_by_id: UUID,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("skill:write")),
):
    """Approve a skill."""
    skill = await hr.approve_skill(skill_id, approved_by_id)
    if not skill:
        raise HTTPException(status_code=404, detail="Skill not found")
    return skill


@router.post("/skills/{skill_id}/install/{installed_by_id}", response_model=CompanySkillResponse)
async def install_skill(
    skill_id: UUID,
    installed_by_id: UUID,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("skill:write")),
):
    """Install a skill."""
    skill = await hr.install_skill(skill_id, installed_by_id)
    if not skill:
        raise HTTPException(status_code=404, detail="Skill not found")
    return skill


@router.post("/skills/{skill_id}/assign/{employee_id}", response_model=CompanySkillResponse)
async def assign_skill_to_employee(
    skill_id: UUID,
    employee_id: UUID,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("skill:write")),
):
    """Assign skill to employee."""
    skill = await hr.assign_skill_to_employee(skill_id, employee_id)
    if not skill:
        raise HTTPException(status_code=404, detail="Skill not found")
    return skill


@router.delete("/skills/{skill_id}/assign/{employee_id}", response_model=CompanySkillResponse)
async def remove_skill_from_employee(
    skill_id: UUID,
    employee_id: UUID,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("skill:write")),
):
    """Remove skill from employee."""
    skill = await hr.remove_skill_from_employee(skill_id, employee_id)
    if not skill:
        raise HTTPException(status_code=404, detail="Skill not found")
    return skill


@router.post("/skills/{skill_id}/deprecate", response_model=CompanySkillResponse)
async def deprecate_skill(
    skill_id: UUID,
    deprecation_reason: str,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("skill:write")),
):
    """Deprecate a skill."""
    skill = await hr.deprecate_skill(skill_id, deprecation_reason)
    if not skill:
        raise HTTPException(status_code=404, detail="Skill not found")
    return skill


# ==================== SKILL RECOMMENDATION ENDPOINTS ====================

@router.post("/skill-recommendations", response_model=SkillRecommendationResponse, status_code=status.HTTP_201_CREATED)
async def create_skill_recommendation(
    recommendation_data: SkillRecommendationCreate,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("skill:write")),
):
    """Create a skill recommendation."""
    return await hr.create_skill_recommendation(**recommendation_data.model_dump())


@router.get("/skill-recommendations", response_model=List[SkillRecommendationResponse])
async def list_skill_recommendations(
    employee_id: Optional[UUID] = Query(None),
    skill_id: Optional[UUID] = Query(None),
    installation_status: Optional[str] = Query(None),
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("skill:read")),
):
    """List skill recommendations."""
    return await hr.list_skill_recommendations(employee_id, skill_id, installation_status)


@router.get("/skill-recommendations/{recommendation_id}", response_model=SkillRecommendationResponse)
async def get_skill_recommendation(
    recommendation_id: UUID,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("skill:read")),
):
    """Get skill recommendation by ID."""
    rec = await hr.get_skill_recommendation(recommendation_id)
    if not rec:
        raise HTTPException(status_code=404, detail="Recommendation not found")
    return rec


@router.post("/skill-recommendations/{recommendation_id}/evaluate", response_model=SkillRecommendationResponse)
async def evaluate_skill_recommendation(
    recommendation_id: UUID,
    approved: bool,
    approved_by_id: UUID,
    hr_evaluation: Optional[dict] = None,
    rejection_reason: Optional[str] = None,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("skill:write")),
):
    """Evaluate a skill recommendation."""
    rec = await hr.evaluate_skill_recommendation(
        recommendation_id, approved, approved_by_id, hr_evaluation, rejection_reason
    )
    if not rec:
        raise HTTPException(status_code=404, detail="Recommendation not found")
    return rec


# ==================== RECRUITMENT PROPOSAL ENDPOINTS ====================

@router.post("/{company_id}/recruitment-proposals", response_model=RecruitmentProposalResponse, status_code=status.HTTP_201_CREATED)
async def create_recruitment_proposal(
    company_id: UUID,
    proposal_data: RecruitmentProposalCreate,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("recruitment:write")),
):
    """Create a recruitment proposal."""
    if proposal_data.company_id != company_id:
        raise HTTPException(status_code=400, detail="Company ID mismatch")
    return await hr.create_recruitment_proposal(**proposal_data.model_dump())


@router.get("/{company_id}/recruitment-proposals", response_model=List[RecruitmentProposalResponse])
async def list_recruitment_proposals(
    company_id: UUID,
    department_id: Optional[UUID] = Query(None),
    status: Optional[str] = Query(None),
    proposed_by_id: Optional[UUID] = Query(None),
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("recruitment:read")),
):
    """List recruitment proposals."""
    return await hr.list_recruitment_proposals(company_id, department_id, status, proposed_by_id)


@router.get("/recruitment-proposals/{proposal_id}", response_model=RecruitmentProposalResponse)
async def get_recruitment_proposal(
    proposal_id: UUID,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("recruitment:read")),
):
    """Get recruitment proposal by ID."""
    proposal = await hr.get_recruitment_proposal(proposal_id)
    if not proposal:
        raise HTTPException(status_code=404, detail="Proposal not found")
    return proposal


@router.post("/recruitment-proposals/{proposal_id}/submit", response_model=RecruitmentProposalResponse)
async def submit_recruitment_proposal(
    proposal_id: UUID,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("recruitment:write")),
):
    """Submit a recruitment proposal for approval."""
    proposal = await hr.submit_recruitment_proposal(proposal_id)
    if not proposal:
        raise HTTPException(status_code=404, detail="Proposal not found")
    return proposal


@router.post("/recruitment-proposals/{proposal_id}/approve/{approved_by_id}", response_model=RecruitmentProposalResponse)
async def approve_recruitment_proposal(
    proposal_id: UUID,
    approved_by_id: UUID,
    approval_notes: Optional[str] = None,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("recruitment:write")),
):
    """Approve a recruitment proposal."""
    proposal = await hr.approve_recruitment_proposal(proposal_id, approved_by_id, approval_notes)
    if not proposal:
        raise HTTPException(status_code=404, detail="Proposal not found")
    return proposal


@router.post("/recruitment-proposals/{proposal_id}/reject/{rejected_by_id}", response_model=RecruitmentProposalResponse)
async def reject_recruitment_proposal(
    proposal_id: UUID,
    rejected_by_id: UUID,
    rejection_reason: str,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("recruitment:write")),
):
    """Reject a recruitment proposal."""
    proposal = await hr.reject_recruitment_proposal(proposal_id, rejected_by_id, rejection_reason)
    if not proposal:
        raise HTTPException(status_code=404, detail="Proposal not found")
    return proposal


@router.post("/recruitment-proposals/{proposal_id}/complete/{hired_employee_id}", response_model=RecruitmentProposalResponse)
async def complete_recruitment_proposal(
    proposal_id: UUID,
    hired_employee_id: UUID,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("recruitment:write")),
):
    """Complete a recruitment proposal with hired employee."""
    proposal = await hr.complete_recruitment_proposal(proposal_id, hired_employee_id)
    if not proposal:
        raise HTTPException(status_code=404, detail="Proposal not found")
    return proposal


# ==================== COMPANY FINANCE ENDPOINTS ====================

@router.post("/{company_id}/finance", response_model=CompanyFinanceResponse, status_code=status.HTTP_201_CREATED)
async def record_finance_transaction(
    company_id: UUID,
    finance_data: CompanyFinanceCreate,
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("finance:write")),
):
    """Record a financial transaction."""
    if finance_data.company_id != company_id:
        raise HTTPException(status_code=400, detail="Company ID mismatch")
    return await hr.record_finance_transaction(**finance_data.model_dump())


@router.get("/{company_id}/finance/summary", response_model=FinanceSummary)
async def get_finance_summary(
    company_id: UUID,
    period_start: str,
    period_end: str,
    project_id: Optional[UUID] = Query(None),
    department_id: Optional[UUID] = Query(None),
    hr: HRService = Depends(get_hr_service),
    current_user: User = Depends(require_permission("finance:read")),
):
    """Get financial summary for a period."""
    from datetime import datetime
    ps = datetime.fromisoformat(period_start.replace('Z', '+00:00'))
    pe = datetime.fromisoformat(period_end.replace('Z', '+00:00'))
    return await hr.get_finance_summary(company_id, ps, pe, project_id, department_id)


# ==================== PROJECT ENDPOINTS ====================

project_router = APIRouter(prefix="/projects", tags=["projects"])


@project_router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(
    project_data: ProjectCreate,
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(require_permission("project:write")),
):
    """Create a new project."""
    return await project_service.create_project(**project_data.model_dump())


@project_router.get("", response_model=List[ProjectResponse])
async def list_projects(
    company_id: UUID = Query(...),
    status: Optional[str] = Query(None),
    project_type: Optional[str] = Query(None),
    project_manager_id: Optional[UUID] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(require_permission("project:read")),
):
    """List projects for a company."""
    from app.models.company import ProjectStatus, ProjectType
    proj_status = None
    if status:
        try:
            proj_status = ProjectStatus(status)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid status")
    proj_type = None
    if project_type:
        try:
            proj_type = ProjectType(project_type)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid project type")
    return await project_service.list_projects(company_id, proj_status, proj_type, project_manager_id, skip, limit)


@project_router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: UUID,
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(require_permission("project:read")),
):
    """Get project by ID."""
    project = await project_service.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@project_router.get("/company/{company_id}/slug/{slug}", response_model=ProjectResponse)
async def get_project_by_slug(
    company_id: UUID,
    slug: str,
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(require_permission("project:read")),
):
    """Get project by slug within company."""
    project = await project_service.get_project_by_slug(company_id, slug)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@project_router.patch("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: UUID,
    update_data: ProjectUpdate,
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(require_permission("project:write")),
):
    """Update project."""
    project = await project_service.update_project(project_id, update_data.model_dump(exclude_unset=True))
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@project_router.post("/{project_id}/archive", response_model=ProjectResponse)
async def archive_project(
    project_id: UUID,
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(require_permission("project:write")),
):
    """Archive a project."""
    project = await project_service.archive_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


# ==================== PROJECT TASK ENDPOINTS ====================

@project_router.post("/{project_id}/tasks", response_model=ProjectTaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    project_id: UUID,
    task_data: ProjectTaskCreate,
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(require_permission("task:write")),
):
    """Create a new project task."""
    if task_data.project_id != project_id:
        raise HTTPException(status_code=400, detail="Project ID mismatch")
    return await project_service.create_task(**task_data.model_dump())


@project_router.get("/{project_id}/tasks", response_model=List[ProjectTaskResponse])
async def list_tasks(
    project_id: UUID,
    status: Optional[str] = Query(None),
    assigned_to_id: Optional[UUID] = Query(None),
    verification_status: Optional[str] = Query(None),
    task_type: Optional[str] = Query(None),
    parent_task_id: Optional[UUID] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(require_permission("task:read")),
):
    """List tasks for a project."""
    from app.models.company import VerificationStatus
    vs = None
    if verification_status:
        try:
            vs = VerificationStatus(verification_status)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid verification status")
    return await project_service.list_tasks(project_id, status, assigned_to_id, vs, task_type, parent_task_id, skip, limit)


@project_router.get("/tasks/{task_id}", response_model=ProjectTaskResponse)
async def get_task(
    task_id: UUID,
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(require_permission("task:read")),
):
    """Get task by ID."""
    task = await project_service.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@project_router.patch("/tasks/{task_id}", response_model=ProjectTaskResponse)
async def update_task(
    task_id: UUID,
    update_data: ProjectTaskUpdate,
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(require_permission("task:write")),
):
    """Update task."""
    task = await project_service.update_task(task_id, update_data.model_dump(exclude_unset=True))
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@project_router.post("/tasks/{task_id}/assign", response_model=ProjectTaskResponse)
async def assign_task(
    task_id: UUID,
    assigned_to_id: UUID,
    assigned_by_id: UUID,
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(require_permission("task:write")),
):
    """Assign task to an employee."""
    task = await project_service.assign_task(task_id, assigned_to_id, assigned_by_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@project_router.post("/tasks/{task_id}/start", response_model=ProjectTaskResponse)
async def start_task(
    task_id: UUID,
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(require_permission("task:write")),
):
    """Start a task."""
    task = await project_service.start_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@project_router.post("/tasks/{task_id}/complete", response_model=ProjectTaskResponse)
async def complete_task(
    task_id: UUID,
    result: Optional[dict] = None,
    actual_hours: Optional[float] = None,
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(require_permission("task:write")),
):
    """Complete a task and send for verification."""
    task = await project_service.complete_task(task_id, result, actual_hours)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@project_router.get("/{project_id}/tasks/awaiting-verification", response_model=List[ProjectTaskResponse])
async def get_tasks_awaiting_verification(
    project_id: UUID,
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(require_permission("task:read")),
):
    """Get tasks awaiting verification."""
    return await project_service.get_tasks_awaiting_verification(project_id)


# ==================== PROJECT MILESTONE ENDPOINTS ====================

@project_router.post("/{project_id}/milestones", response_model=ProjectMilestoneResponse, status_code=status.HTTP_201_CREATED)
async def create_milestone(
    project_id: UUID,
    milestone_data: ProjectMilestoneCreate,
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(require_permission("project:write")),
):
    """Create a project milestone."""
    if milestone_data.project_id != project_id:
        raise HTTPException(status_code=400, detail="Project ID mismatch")
    return await project_service.create_milestone(**milestone_data.model_dump())


@project_router.get("/{project_id}/milestones", response_model=List[ProjectMilestoneResponse])
async def list_milestones(
    project_id: UUID,
    status: Optional[str] = Query(None),
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(require_permission("project:read")),
):
    """List milestones for a project."""
    return await project_service.list_milestones(project_id, status)


@project_router.get("/milestones/{milestone_id}", response_model=ProjectMilestoneResponse)
async def get_milestone(
    milestone_id: UUID,
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(require_permission("project:read")),
):
    """Get milestone by ID."""
    milestone = await project_service.get_milestone(milestone_id)
    if not milestone:
        raise HTTPException(status_code=404, detail="Milestone not found")
    return milestone


@project_router.patch("/milestones/{milestone_id}", response_model=ProjectMilestoneResponse)
async def update_milestone(
    milestone_id: UUID,
    update_data: ProjectMilestoneUpdate,
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(require_permission("project:write")),
):
    """Update milestone."""
    milestone = await project_service.update_milestone(milestone_id, update_data.model_dump(exclude_unset=True))
    if not milestone:
        raise HTTPException(status_code=404, detail="Milestone not found")
    return milestone


# ==================== PROJECT BUDGET ENDPOINTS ====================

@project_router.post("/{project_id}/budgets", response_model=ProjectBudgetResponse, status_code=status.HTTP_201_CREATED)
async def create_budget(
    project_id: UUID,
    budget_data: ProjectBudgetCreate,
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(require_permission("finance:write")),
):
    """Create a project budget."""
    if budget_data.project_id != project_id:
        raise HTTPException(status_code=400, detail="Project ID mismatch")
    return await project_service.create_budget(**budget_data.model_dump())


@project_router.get("/{project_id}/budgets", response_model=List[ProjectBudgetResponse])
async def list_budgets(
    project_id: UUID,
    category: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(require_permission("finance:read")),
):
    """List budgets for a project."""
    return await project_service.list_budgets(project_id, category, status)


@project_router.get("/budgets/{budget_id}", response_model=ProjectBudgetResponse)
async def get_budget(
    budget_id: UUID,
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(require_permission("finance:read")),
):
    """Get budget by ID."""
    budget = await project_service.get_budget(budget_id)
    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")
    return budget


@project_router.post("/budgets/{budget_id}/spending", response_model=ProjectBudgetResponse)
async def update_budget_spending(
    budget_id: UUID,
    spent_usd: float,
    committed_usd: Optional[float] = None,
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(require_permission("finance:write")),
):
    """Update budget spending."""
    budget = await project_service.update_budget_spending(budget_id, spent_usd, committed_usd)
    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")
    return budget


@project_router.get("/{project_id}/budget-summary", response_model=dict)
async def get_project_budget_summary(
    project_id: UUID,
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(require_permission("finance:read")),
):
    """Get budget summary for a project."""
    return await project_service.get_project_budget_summary(project_id)


# ==================== PROJECT MEMBER ENDPOINTS ====================

@project_router.post("/{project_id}/members", response_model=ProjectEmployeeResponse, status_code=status.HTTP_201_CREATED)
async def add_project_member(
    project_id: UUID,
    employee_id: UUID,
    project_role: str,
    project_permissions: Optional[List[str]] = None,
    allocation_percentage: int = 100,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(require_permission("project:write")),
):
    """Add a member to a project."""
    from datetime import datetime
    sd = None
    ed = None
    if start_date:
        sd = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
    if end_date:
        ed = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
    return await project_service.add_project_member(
        project_id, employee_id, project_role, project_permissions,
        allocation_percentage, sd, ed
    )


@project_router.get("/{project_id}/members", response_model=List[ProjectEmployeeResponse])
async def get_project_members(
    project_id: UUID,
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(require_permission("project:read")),
):
    """Get all active project members."""
    return await project_service.get_project_members(project_id)


@project_router.delete("/{project_id}/members/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_project_member(
    project_id: UUID,
    employee_id: UUID,
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(require_permission("project:write")),
):
    """Remove a member from a project."""
    success = await project_service.remove_project_member(project_id, employee_id)
    if not success:
        raise HTTPException(status_code=404, detail="Member not found")


@project_router.patch("/{project_id}/members/{employee_id}", response_model=ProjectEmployeeResponse)
async def update_member_role(
    project_id: UUID,
    employee_id: UUID,
    project_role: Optional[str] = None,
    project_permissions: Optional[List[str]] = None,
    allocation_percentage: Optional[int] = None,
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(require_permission("project:write")),
):
    """Update a project member's role."""
    assignment = await project_service.update_member_role(
        project_id, employee_id, project_role, project_permissions, allocation_percentage
    )
    if not assignment:
        raise HTTPException(status_code=404, detail="Member not found")
    return assignment


# ==================== PROJECT DASHBOARD ENDPOINTS ====================

@project_router.get("/{project_id}/dashboard", response_model=ProjectDashboard)
async def get_project_dashboard(
    project_id: UUID,
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(require_permission("project:read")),
):
    """Get comprehensive project dashboard."""
    return await project_service.get_project_dashboard(project_id)


@project_router.get("/{project_id}/employee/{employee_id}/workload", response_model=dict)
async def get_employee_workload(
    project_id: UUID,
    employee_id: UUID,
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(require_permission("project:read")),
):
    """Get workload for an employee on a project."""
    return await project_service.get_employee_workload(project_id, employee_id)


# ==================== VERIFICATION ENDPOINTS ====================

verification_router = APIRouter(prefix="/verification", tags=["verification"])


@verification_router.post("", response_model=VerificationTaskResponse, status_code=status.HTTP_201_CREATED)
async def create_verification_task(
    verification_data: VerificationTaskCreate,
    verification_service: VerificationService = Depends(get_verification_service),
    current_user: User = Depends(require_permission("verification:write")),
):
    """Create a new verification task."""
    return await verification_service.create_verification_task(**verification_data.model_dump())


@verification_router.post("/from-project-task/{project_task_id}", response_model=VerificationTaskResponse)
async def create_verification_from_project_task(
    project_task_id: UUID,
    verifier_id: UUID,
    assigned_by_id: UUID,
    requires_second_verifier: bool = False,
    second_verifier_id: Optional[UUID] = None,
    verification_service: VerificationService = Depends(get_verification_service),
    current_user: User = Depends(require_permission("verification:write")),
):
    """Create verification task from a completed project task."""
    return await verification_service.create_verification_from_project_task(
        project_task_id, verifier_id, assigned_by_id,
        requires_second_verifier, second_verifier_id
    )


@verification_router.get("", response_model=List[VerificationTaskResponse])
async def list_verification_tasks(
    company_id: UUID = Query(...),
    project_id: Optional[UUID] = Query(None),
    status: Optional[str] = Query(None),
    risk_level: Optional[str] = Query(None),
    verifier_id: Optional[UUID] = Query(None),
    assigned_by_id: Optional[UUID] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    verification_service: VerificationService = Depends(get_verification_service),
    current_user: User = Depends(require_permission("verification:read")),
):
    """List verification tasks."""
    from app.models.company import VerificationStatus, VerificationRiskLevel
    vs = None
    if status:
        try:
            vs = VerificationStatus(status)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid status")
    rl = None
    if risk_level:
        try:
            rl = VerificationRiskLevel(risk_level)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid risk level")
    return await verification_service.list_verification_tasks(
        company_id, project_id, vs, rl, verifier_id, assigned_by_id, skip, limit
    )


@verification_router.get("/queue", response_model=List[VerificationTaskResponse])
async def get_verification_queue(
    company_id: UUID = Query(...),
    verifier_id: Optional[UUID] = Query(None),
    verification_service: VerificationService = Depends(get_verification_service),
    current_user: User = Depends(require_permission("verification:read")),
):
    """Get verification queue (awaiting or under review)."""
    return await verification_service.get_verification_queue(company_id, verifier_id)


@verification_router.get("/{verification_id}", response_model=VerificationTaskResponse)
async def get_verification_task(
    verification_id: UUID,
    verification_service: VerificationService = Depends(get_verification_service),
    current_user: User = Depends(require_permission("verification:read")),
):
    """Get verification task by ID."""
    task = await verification_service.get_verification_task(verification_id)
    if not task:
        raise HTTPException(status_code=404, detail="Verification task not found")
    return task


@verification_router.post("/{verification_id}/start", response_model=VerificationTaskResponse)
async def start_verification(
    verification_id: UUID,
    verifier_id: UUID,
    verification_service: VerificationService = Depends(get_verification_service),
    current_user: User = Depends(require_permission("verification:write")),
):
    """Start working on a verification task."""
    task = await verification_service.start_verification(verification_id, verifier_id)
    if not task:
        raise HTTPException(status_code=404, detail="Verification task not found")
    return task


@verification_router.post("/{verification_id}/evidence", response_model=VerificationTaskResponse)
async def add_verification_evidence(
    verification_id: UUID,
    verifier_id: UUID,
    files_inspected: Optional[List[str]] = None,
    tests_executed: Optional[List[dict]] = None,
    test_results: Optional[dict] = None,
    screenshots: Optional[List[str]] = None,
    logs: Optional[List[str]] = None,
    security_findings: Optional[List[dict]] = None,
    verification_service: VerificationService = Depends(get_verification_service),
    current_user: User = Depends(require_permission("verification:write")),
):
    """Add evidence to a verification task."""
    task = await verification_service.add_verification_evidence(
        verification_id, verifier_id,
        files_inspected, tests_executed, test_results,
        screenshots, logs, security_findings
    )
    if not task:
        raise HTTPException(status_code=404, detail="Verification task not found")
    return task


@verification_router.post("/{verification_id}/decision", response_model=VerificationTaskResponse)
async def make_verification_decision(
    verification_id: UUID,
    verifier_id: UUID,
    decision: str,
    notes: Optional[str] = None,
    remaining_problems: Optional[List[str]] = None,
    verification_service: VerificationService = Depends(get_verification_service),
    current_user: User = Depends(require_permission("verification:write")),
):
    """Make a verification decision."""
    task = await verification_service.make_verification_decision(
        verification_id, verifier_id, decision, notes, remaining_problems
    )
    if not task:
        raise HTTPException(status_code=404, detail="Verification task not found")
    return task


@verification_router.post("/{verification_id}/final-decision", response_model=VerificationTaskResponse)
async def make_final_verification_decision(
    verification_id: UUID,
    verifier_id: UUID,
    final_decision: str,
    approved_for_release: bool = False,
    notes: Optional[str] = None,
    verification_service: VerificationService = Depends(get_verification_service),
    current_user: User = Depends(require_permission("verification:write")),
):
    """Make the final verification decision."""
    task = await verification_service.make_final_verification_decision(
        verification_id, verifier_id, final_decision, approved_for_release, notes
    )
    if not task:
        raise HTTPException(status_code=404, detail="Verification task not found")
    return task


@verification_router.post("/{verification_id}/request-changes", response_model=VerificationTaskResponse)
async def request_changes(
    verification_id: UUID,
    verifier_id: UUID,
    required_changes: List[str],
    notes: Optional[str] = None,
    verification_service: VerificationService = Depends(get_verification_service),
    current_user: User = Depends(require_permission("verification:write")),
):
    """Request changes to the work being verified."""
    task = await verification_service.request_changes(
        verification_id, verifier_id, required_changes, notes
    )
    if not task:
        raise HTTPException(status_code=404, detail="Verification task not found")
    return task


@verification_router.post("/{verification_id}/reopen", response_model=VerificationTaskResponse)
async def reopen_verification(
    verification_id: UUID,
    reopened_by_id: UUID,
    reason: str,
    verification_service: VerificationService = Depends(get_verification_service),
    current_user: User = Depends(require_permission("verification:write")),
):
    """Reopen a completed verification."""
    task = await verification_service.reopen_verification(verification_id, reopened_by_id, reason)
    if not task:
        raise HTTPException(status_code=404, detail="Verification task not found")
    return task


@verification_router.post("/{verification_id}/second-verifier/{second_verifier_id}", response_model=VerificationTaskResponse)
async def assign_second_verifier(
    verification_id: UUID,
    second_verifier_id: UUID,
    assigned_by_id: UUID,
    verification_service: VerificationService = Depends(get_verification_service),
    current_user: User = Depends(require_permission("verification:write")),
):
    """Assign a second verifier."""
    task = await verification_service.assign_second_verifier(
        verification_id, second_verifier_id, assigned_by_id
    )
    if not task:
        raise HTTPException(status_code=404, detail="Verification task not found")
    return task


@verification_router.get("/statistics", response_model=VerificationStatistics)
async def get_verification_statistics(
    company_id: UUID = Query(...),
    project_id: Optional[UUID] = Query(None),
    period_start: Optional[str] = Query(None),
    period_end: Optional[str] = Query(None),
    verification_service: VerificationService = Depends(get_verification_service),
    current_user: User = Depends(require_permission("verification:read")),
):
    """Get verification statistics."""
    from datetime import datetime
    ps = None
    pe = None
    if period_start:
        ps = datetime.fromisoformat(period_start.replace('Z', '+00:00'))
    if period_end:
        pe = datetime.fromisoformat(period_end.replace('Z', '+00:00'))
    return await verification_service.get_verification_statistics(company_id, project_id, ps, pe)


@verification_router.get("/verifier/{verifier_id}/workload", response_model=VerifierWorkload)
async def get_verifier_workload(
    company_id: UUID = Query(...),
    verifier_id: UUID = ...,
    verification_service: VerificationService = Depends(get_verification_service),
    current_user: User = Depends(require_permission("verification:read")),
):
    """Get workload for a verifier."""
    return await verification_service.get_verifier_workload(company_id, verifier_id)


# ==================== COMBINE ROUTERS ====================

# The company router and project router and verification router need to be included in the main router
# This is done in the main router.py