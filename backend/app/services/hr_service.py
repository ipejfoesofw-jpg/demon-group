"""HR Service - Recruitment, Skill Management, Employee Management for DEMON GROUP."""
import logging
from datetime import datetime, timezone
from typing import Optional, List, Dict, Any
from uuid import UUID, uuid4

from sqlalchemy import select, and_, or_, func, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.company import (
    Company,
    CompanyDepartment,
    Employee,
    ProjectEmployee,
    CompanySkill,
    SkillRecommendation,
    RecruitmentProposal,
    CompanyStatus,
    EmployeeStatus,
    EmploymentType,
    SkillType,
)
from app.models.user import User

logger = logging.getLogger(__name__)


class HRService:
    """HR Service for DEMON GROUP company management."""

    def __init__(self, db: AsyncSession):
        self.db = db

    # ==================== COMPANY MANAGEMENT ====================

    async def create_company(
        self,
        name: str,
        slug: str,
        legal_name: Optional[str] = None,
        description: Optional[str] = None,
        mission_statement: Optional[str] = None,
        vision_statement: Optional[str] = None,
        primary_color: str = "#00d4aa",
        secondary_color: str = "#ffd600",
        default_currency: str = "USD",
        tz: str = "UTC",
        monthly_budget_usd: Optional[float] = None,
        total_budget_usd: Optional[float] = None,
    ) -> Company:
        """Create a new company (e.g., DEMON GROUP)."""
        company = Company(
            name=name,
            slug=slug,
            legal_name=legal_name,
            description=description,
            mission_statement=mission_statement,
            vision_statement=vision_statement,
            primary_color=primary_color,
            secondary_color=secondary_color,
            default_currency=default_currency,
            timezone=tz,
            monthly_budget_usd=monthly_budget_usd,
            total_budget_usd=total_budget_usd,
            status=CompanyStatus.ACTIVE,
            founded_at=datetime.now(timezone.utc),
            settings={},
        )
        self.db.add(company)
        await self.db.commit()
        await self.db.refresh(company)
        logger.info(f"Created company: {name} ({slug})")
        return company

    async def get_company(self, company_id: UUID) -> Optional[Company]:
        """Get company by ID."""
        result = await self.db.execute(
            select(Company).where(Company.id == company_id)
        )
        return result.scalar_one_or_none()

    async def get_company_by_slug(self, slug: str) -> Optional[Company]:
        """Get company by slug."""
        result = await self.db.execute(
            select(Company).where(Company.slug == slug)
        )
        return result.scalar_one_or_none()

    async def list_companies(
        self,
        status: Optional[CompanyStatus] = None,
        skip: int = 0,
        limit: int = 50,
    ) -> List[Company]:
        """List companies."""
        query = select(Company)
        if status:
            query = query.where(Company.status == status)
        query = query.offset(skip).limit(limit).order_by(Company.created_at.desc())
        result = await self.db.execute(query)
        return result.scalars().all()

    async def update_company(
        self,
        company_id: UUID,
        update_data: Dict[str, Any],
    ) -> Optional[Company]:
        """Update company."""
        company = await self.get_company(company_id)
        if not company:
            return None
        for key, value in update_data.items():
            if hasattr(company, key):
                setattr(company, key, value)
        await self.db.commit()
        await self.db.refresh(company)
        return company

    # ==================== DEPARTMENT MANAGEMENT ====================

    async def create_department(
        self,
        company_id: UUID,
        name: str,
        slug: str,
        display_name: str,
        description: str,
        mission: str,
        color: str,
        icon: str,
        parent_department_id: Optional[UUID] = None,
        director_id: Optional[UUID] = None,
        deputy_director_id: Optional[UUID] = None,
        max_employees: int = 50,
        required_skills: Optional[List[str]] = None,
        budget_usd: Optional[float] = None,
        performance_metrics: Optional[Dict[str, Any]] = None,
        okrs: Optional[Dict[str, Any]] = None,
        sort_order: int = 0,
    ) -> CompanyDepartment:
        """Create a company department."""
        # Verify company exists
        company = await self.get_company(company_id)
        if not company:
            raise ValueError(f"Company {company_id} not found")

        # Verify parent department if provided
        if parent_department_id:
            parent = await self.get_department(parent_department_id)
            if not parent or parent.company_id != company_id:
                raise ValueError("Invalid parent department")

        department = CompanyDepartment(
            company_id=company_id,
            name=name,
            slug=slug,
            display_name=display_name,
            description=description,
            mission=mission,
            parent_department_id=parent_department_id,
            sort_order=sort_order,
            color=color,
            icon=icon,
            director_id=director_id,
            deputy_director_id=deputy_director_id,
            max_employees=max_employees,
            required_skills=required_skills or [],
            budget_usd=budget_usd,
            performance_metrics=performance_metrics or {},
            okrs=okrs or {},
            is_active=True,
        )
        self.db.add(department)
        await self.db.commit()
        await self.db.refresh(department)
        logger.info(f"Created department: {display_name} ({name}) in company {company_id}")
        return department

    async def get_department(self, department_id: UUID) -> Optional[CompanyDepartment]:
        """Get department by ID."""
        result = await self.db.execute(
            select(CompanyDepartment).where(CompanyDepartment.id == department_id)
        )
        return result.scalar_one_or_none()

    async def list_departments(
        self,
        company_id: UUID,
        parent_department_id: Optional[UUID] = None,
        is_active: Optional[bool] = None,
    ) -> List[CompanyDepartment]:
        """List departments for a company."""
        query = select(CompanyDepartment).where(CompanyDepartment.company_id == company_id)
        if parent_department_id:
            query = query.where(CompanyDepartment.parent_department_id == parent_department_id)
        elif parent_department_id is None:
            query = query.where(CompanyDepartment.parent_department_id.is_(None))
        if is_active is not None:
            query = query.where(CompanyDepartment.is_active == is_active)
        query = query.order_by(CompanyDepartment.sort_order, CompanyDepartment.name)
        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_department_tree(self, company_id: UUID) -> List[CompanyDepartment]:
        """Get full department hierarchy."""
        result = await self.db.execute(
            select(CompanyDepartment)
            .where(CompanyDepartment.company_id == company_id)
            .order_by(CompanyDepartment.sort_order, CompanyDepartment.name)
        )
        return result.scalars().all()

    async def update_department(
        self,
        department_id: UUID,
        update_data: Dict[str, Any],
    ) -> Optional[CompanyDepartment]:
        """Update department."""
        department = await self.get_department(department_id)
        if not department:
            return None
        for key, value in update_data.items():
            if hasattr(department, key):
                setattr(department, key, value)
        await self.db.commit()
        await self.db.refresh(department)
        return department

    async def assign_director(
        self,
        department_id: UUID,
        director_id: UUID,
    ) -> Optional[CompanyDepartment]:
        """Assign director to department."""
        department = await self.get_department(department_id)
        if not department:
            return None
        # Verify employee belongs to same company
        employee = await self.get_employee(director_id)
        if not employee or employee.company_id != department.company_id:
            raise ValueError("Employee must belong to the same company")
        department.director_id = director_id
        await self.db.commit()
        await self.db.refresh(department)
        return department

    # ==================== EMPLOYEE MANAGEMENT ====================

    async def create_employee(
        self,
        company_id: UUID,
        employee_id: str,
        full_name: str,
        email: str,
        job_title: str,
        job_description: str,
        hire_date: datetime,
        department_id: Optional[UUID] = None,
        preferred_name: Optional[str] = None,
        pronouns: Optional[str] = None,
        avatar_url: Optional[str] = None,
        employment_type: EmploymentType = EmploymentType.FULL_TIME,
        role_level: str = "individual_contributor",
        reports_to_id: Optional[UUID] = None,
        responsibilities: Optional[List[str]] = None,
        authority_level: str = "standard",
        skills: Optional[List[Dict[str, Any]]] = None,
        learning_history: Optional[List[Dict[str, Any]]] = None,
        certifications: Optional[List[Dict[str, Any]]] = None,
        permissions: Optional[List[str]] = None,
        denied_permissions: Optional[List[str]] = None,
        data_access_level: str = "standard",
        project_access: Optional[List[str]] = None,
        is_ai_agent: bool = False,
        llm_model: Optional[str] = None,
        llm_temperature: Optional[float] = None,
        llm_system_prompt: Optional[str] = None,
        llm_max_tokens: Optional[int] = None,
        agent_config: Optional[Dict[str, Any]] = None,
        buddy_id: Optional[UUID] = None,
    ) -> Employee:
        """Create a new employee (human or AI agent)."""
        # Verify company exists
        company = await self.get_company(company_id)
        if not company:
            raise ValueError(f"Company {company_id} not found")

        # Verify department if provided
        if department_id:
            dept = await self.get_department(department_id)
            if not dept or dept.company_id != company_id:
                raise ValueError("Invalid department")

        # Check unique employee_id within company
        existing = await self.db.execute(
            select(Employee).where(
                Employee.company_id == company_id,
                Employee.employee_id == employee_id
            )
        )
        if existing.scalar_one_or_none():
            raise ValueError(f"Employee ID {employee_id} already exists in company")

        # Check unique email within company
        existing = await self.db.execute(
            select(Employee).where(
                Employee.company_id == company_id,
                Employee.email == email
            )
        )
        if existing.scalar_one_or_none():
            raise ValueError(f"Email {email} already exists in company")

        employee = Employee(
            company_id=company_id,
            department_id=department_id,
            employee_id=employee_id,
            full_name=full_name,
            preferred_name=preferred_name,
            email=email,
            avatar_url=avatar_url,
            pronouns=pronouns,
            job_title=job_title,
            role_level=role_level,
            employment_type=employment_type,
            reports_to_id=reports_to_id,
            job_description=job_description,
            responsibilities=responsibilities or [],
            authority_level=authority_level,
            skills=skills or [],
            learning_history=learning_history or [],
            certifications=certifications or [],
            permissions=permissions or [],
            denied_permissions=denied_permissions or [],
            data_access_level=data_access_level,
            project_access=project_access or [],
            work_history=[],
            performance_reviews=[],
            current_performance_score=None,
            status=EmployeeStatus.ACTIVE,
            hire_date=hire_date,
            onboarding_completed=False,
            onboarding_steps=[],
            buddy_id=buddy_id,
            is_ai_agent=is_ai_agent,
            llm_model=llm_model,
            llm_temperature=llm_temperature,
            llm_system_prompt=llm_system_prompt,
            llm_max_tokens=llm_max_tokens,
            agent_config=agent_config or {},
        )
        self.db.add(employee)
        await self.db.commit()
        await self.db.refresh(employee)
        logger.info(f"Created employee: {full_name} ({employee_id}) in company {company_id}")
        return employee

    async def get_employee(self, employee_id: UUID) -> Optional[Employee]:
        """Get employee by ID."""
        result = await self.db.execute(
            select(Employee).where(Employee.id == employee_id)
        )
        return result.scalar_one_or_none()

    async def get_employee_by_email(self, company_id: UUID, email: str) -> Optional[Employee]:
        """Get employee by email within company."""
        result = await self.db.execute(
            select(Employee).where(
                Employee.company_id == company_id,
                Employee.email == email
            )
        )
        return result.scalar_one_or_none()

    async def get_employee_by_employee_id(self, company_id: UUID, employee_id: str) -> Optional[Employee]:
        """Get employee by employee_id within company."""
        result = await self.db.execute(
            select(Employee).where(
                Employee.company_id == company_id,
                Employee.employee_id == employee_id
            )
        )
        return result.scalar_one_or_none()

    async def list_employees(
        self,
        company_id: UUID,
        department_id: Optional[UUID] = None,
        status: Optional[EmployeeStatus] = None,
        is_ai_agent: Optional[bool] = None,
        skip: int = 0,
        limit: int = 50,
    ) -> List[Employee]:
        """List employees for a company."""
        query = select(Employee).where(Employee.company_id == company_id)
        if department_id:
            query = query.where(Employee.department_id == department_id)
        if status:
            query = query.where(Employee.status == status)
        if is_ai_agent is not None:
            query = query.where(Employee.is_ai_agent == is_ai_agent)
        query = query.offset(skip).limit(limit).order_by(Employee.hire_date.desc())
        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_employees_by_department(
        self,
        company_id: UUID,
        department_id: UUID,
    ) -> List[Employee]:
        """Get all employees in a department."""
        return await self.list_employees(company_id, department_id=department_id)

    async def get_direct_reports(self, manager_id: UUID) -> List[Employee]:
        """Get direct reports for a manager."""
        result = await self.db.execute(
            select(Employee).where(Employee.reports_to_id == manager_id)
        )
        return result.scalars().all()

    async def update_employee(
        self,
        employee_id: UUID,
        update_data: Dict[str, Any],
    ) -> Optional[Employee]:
        """Update employee."""
        employee = await self.get_employee(employee_id)
        if not employee:
            return None
        for key, value in update_data.items():
            if hasattr(employee, key):
                setattr(employee, key, value)
        await self.db.commit()
        await self.db.refresh(employee)
        return employee

    async def terminate_employee(
        self,
        employee_id: UUID,
        termination_reason: str,
        termination_date: Optional[datetime] = None,
    ) -> Optional[Employee]:
        """Terminate an employee."""
        employee = await self.get_employee(employee_id)
        if not employee:
            return None
        employee.status = EmployeeStatus.TERMINATED
        employee.termination_date = termination_date or datetime.now(timezone.utc)
        employee.termination_reason = termination_reason
        await self.db.commit()
        await self.db.refresh(employee)
        logger.info(f"Terminated employee: {employee.full_name} ({employee.employee_id})")
        return employee

    async def add_performance_review(
        self,
        employee_id: UUID,
        review_data: Dict[str, Any],
    ) -> Optional[Employee]:
        """Add a performance review to employee's history."""
        employee = await self.get_employee(employee_id)
        if not employee:
            return None
        review_data["review_date"] = datetime.now(timezone.utc).isoformat()
        review_data["review_id"] = str(uuid4())
        employee.performance_reviews.append(review_data)
        # Update current performance score if provided
        if "score" in review_data:
            employee.current_performance_score = float(review_data["score"])
        await self.db.commit()
        await self.db.refresh(employee)
        return employee

    async def add_learning_record(
        self,
        employee_id: UUID,
        learning_data: Dict[str, Any],
    ) -> Optional[Employee]:
        """Add a learning record to employee's history."""
        employee = await self.get_employee(employee_id)
        if not employee:
            return None
        learning_data["completed_at"] = datetime.now(timezone.utc).isoformat()
        learning_data["record_id"] = str(uuid4())
        employee.learning_history.append(learning_data)
        await self.db.commit()
        await self.db.refresh(employee)
        return employee

    async def add_skill_to_employee(
        self,
        employee_id: UUID,
        skill_data: Dict[str, Any],
    ) -> Optional[Employee]:
        """Add a skill to employee's skill set."""
        employee = await self.get_employee(employee_id)
        if not employee:
            return None
        skill_data["acquired_at"] = datetime.now(timezone.utc).isoformat()
        skill_data["skill_id"] = str(uuid4())
        employee.skills.append(skill_data)
        await self.db.commit()
        await self.db.refresh(employee)
        return employee

    # ==================== PROJECT-EMPLOYEE ASSIGNMENTS ====================

    async def assign_employee_to_project(
        self,
        project_id: UUID,
        employee_id: UUID,
        project_role: str,
        project_permissions: Optional[List[str]] = None,
        allocation_percentage: int = 100,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> ProjectEmployee:
        """Assign an employee to a project."""
        # Verify project exists
        project = await self.db.execute(
            select(Company).where(Company.id == project_id)
        )
        # Actually verify project exists - we need to import Project
        from app.models.company import Project
        project_result = await self.db.execute(
            select(Project).where(Project.id == project_id)
        )
        project = project_result.scalar_one_or_none()
        if not project:
            raise ValueError(f"Project {project_id} not found")

        # Verify employee exists and belongs to same company
        employee = await self.get_employee(employee_id)
        if not employee or employee.company_id != project.company_id:
            raise ValueError("Employee must belong to the same company as the project")

        # Check if already assigned
        existing = await self.db.execute(
            select(ProjectEmployee).where(
                ProjectEmployee.project_id == project_id,
                ProjectEmployee.employee_id == employee_id,
            )
        )
        if existing.scalar_one_or_none():
            raise ValueError("Employee already assigned to this project")

        assignment = ProjectEmployee(
            project_id=project_id,
            employee_id=employee_id,
            project_role=project_role,
            project_permissions=project_permissions or [],
            allocation_percentage=allocation_percentage,
            start_date=start_date or datetime.now(timezone.utc),
            end_date=end_date,
            is_active=True,
        )
        self.db.add(assignment)
        await self.db.commit()
        await self.db.refresh(assignment)
        logger.info(f"Assigned employee {employee_id} to project {project_id} as {project_role}")
        return assignment

    async def get_project_assignments(
        self,
        project_id: UUID,
        is_active: Optional[bool] = None,
    ) -> List[ProjectEmployee]:
        """Get all employee assignments for a project."""
        query = select(ProjectEmployee).where(ProjectEmployee.project_id == project_id)
        if is_active is not None:
            query = query.where(ProjectEmployee.is_active == is_active)
        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_employee_projects(
        self,
        employee_id: UUID,
        is_active: Optional[bool] = None,
    ) -> List[ProjectEmployee]:
        """Get all project assignments for an employee."""
        query = select(ProjectEmployee).where(ProjectEmployee.employee_id == employee_id)
        if is_active is not None:
            query = query.where(ProjectEmployee.is_active == is_active)
        result = await self.db.execute(query)
        return result.scalars().all()

    async def remove_employee_from_project(
        self,
        project_id: UUID,
        employee_id: UUID,
    ) -> bool:
        """Remove employee from project (soft delete)."""
        result = await self.db.execute(
            select(ProjectEmployee).where(
                ProjectEmployee.project_id == project_id,
                ProjectEmployee.employee_id == employee_id,
            )
        )
        assignment = result.scalar_one_or_none()
        if not assignment:
            return False
        assignment.is_active = False
        assignment.end_date = datetime.now(timezone.utc)
        await self.db.commit()
        return True

    # ==================== SKILL REGISTRY (HR SKILL ACADEMY) ====================

    async def create_skill(
        self,
        company_id: UUID,
        name: str,
        display_name: str,
        description: str,
        version: str,
        skill_type: SkillType,
        category: str,
        subcategory: Optional[str] = None,
        tags: Optional[List[str]] = None,
        source_type: str = "INTERNAL",
        source_url: Optional[str] = None,
        code_repo: Optional[str] = None,
        entry_point: Optional[str] = None,
        dependencies: Optional[List[Dict[str, Any]]] = None,
        python_version: str = ">=3.11",
        required_permissions: Optional[List[str]] = None,
        denied_permissions: Optional[List[str]] = None,
        risk_level: str = "low",
        resource_limits: Optional[Dict[str, Any]] = None,
        documentation: Optional[str] = None,
        examples: Optional[List[Dict[str, Any]]] = None,
        test_cases: Optional[List[Dict[str, Any]]] = None,
        evaluation_criteria: Optional[Dict[str, Any]] = None,
        learning_path: Optional[Dict[str, Any]] = None,
        estimated_learning_hours: Optional[float] = None,
        certification_available: bool = False,
    ) -> CompanySkill:
        """Create a skill in the company skill registry."""
        company = await self.get_company(company_id)
        if not company:
            raise ValueError(f"Company {company_id} not found")

        skill = CompanySkill(
            company_id=company_id,
            name=name,
            display_name=display_name,
            description=description,
            version=version,
            skill_type=skill_type,
            category=category,
            subcategory=subcategory,
            tags=tags or [],
            source_type=source_type,
            source_url=source_url,
            code_repo=code_repo,
            entry_point=entry_point,
            dependencies=dependencies or [],
            python_version=python_version,
            required_permissions=required_permissions or [],
            denied_permissions=denied_permissions or [],
            risk_level=risk_level,
            resource_limits=resource_limits or {},
            status="discovered",
            documentation=documentation,
            examples=examples or [],
            test_cases=test_cases or [],
            evaluation_criteria=evaluation_criteria or {},
            learning_path=learning_path,
            estimated_learning_hours=estimated_learning_hours,
            certification_available=certification_available,
            assigned_employees=[],
        )
        self.db.add(skill)
        await self.db.commit()
        await self.db.refresh(skill)
        logger.info(f"Created skill: {display_name} ({name}) v{version}")
        return skill

    async def get_skill(self, skill_id: UUID) -> Optional[CompanySkill]:
        """Get skill by ID."""
        result = await self.db.execute(
            select(CompanySkill).where(CompanySkill.id == skill_id)
        )
        return result.scalar_one_or_none()

    async def list_skills(
        self,
        company_id: UUID,
        skill_type: Optional[SkillType] = None,
        category: Optional[str] = None,
        status: Optional[str] = None,
        risk_level: Optional[str] = None,
        skip: int = 0,
        limit: int = 50,
    ) -> List[CompanySkill]:
        """List skills in the company registry."""
        query = select(CompanySkill).where(CompanySkill.company_id == company_id)
        if skill_type:
            query = query.where(CompanySkill.skill_type == skill_type)
        if category:
            query = query.where(CompanySkill.category == category)
        if status:
            query = query.where(CompanySkill.status == status)
        if risk_level:
            query = query.where(CompanySkill.risk_level == risk_level)
        query = query.offset(skip).limit(limit).order_by(CompanySkill.created_at.desc())
        result = await self.db.execute(query)
        return result.scalars().all()

    async def approve_skill(
        self,
        skill_id: UUID,
        approved_by_id: UUID,
    ) -> Optional[CompanySkill]:
        """Approve a skill for use in the company."""
        skill = await self.get_skill(skill_id)
        if not skill:
            return None
        # Verify approver is employee of same company
        approver = await self.get_employee(approved_by_id)
        if not approver or approver.company_id != skill.company_id:
            raise ValueError("Approver must be an employee of the same company")
        skill.status = "approved"
        skill.approved_by_id = approved_by_id
        skill.approved_at = datetime.now(timezone.utc)
        await self.db.commit()
        await self.db.refresh(skill)
        return skill

    async def install_skill(
        self,
        skill_id: UUID,
        installed_by_id: UUID,
    ) -> Optional[CompanySkill]:
        """Mark a skill as installed."""
        skill = await self.get_skill(skill_id)
        if not skill:
            return None
        installer = await self.get_employee(installed_by_id)
        if not installer or installer.company_id != skill.company_id:
            raise ValueError("Installer must be an employee of the same company")
        skill.status = "installed"
        skill.installed_by_id = installed_by_id
        skill.installed_at = datetime.now(timezone.utc)
        await self.db.commit()
        await self.db.refresh(skill)
        return skill

    async def assign_skill_to_employee(
        self,
        skill_id: UUID,
        employee_id: UUID,
    ) -> Optional[CompanySkill]:
        """Assign a skill to an employee."""
        skill = await self.get_skill(skill_id)
        if not skill:
            return None
        employee = await self.get_employee(employee_id)
        if not employee or employee.company_id != skill.company_id:
            raise ValueError("Employee must belong to the same company")
        if employee_id not in skill.assigned_employees:
            skill.assigned_employees.append(employee_id)
            await self.db.commit()
            await self.db.refresh(skill)
        return skill

    async def remove_skill_from_employee(
        self,
        skill_id: UUID,
        employee_id: UUID,
    ) -> Optional[CompanySkill]:
        """Remove a skill from an employee."""
        skill = await self.get_skill(skill_id)
        if not skill:
            return None
        if employee_id in skill.assigned_employees:
            skill.assigned_employees.remove(employee_id)
            await self.db.commit()
            await self.db.refresh(skill)
        return skill

    async def deprecate_skill(
        self,
        skill_id: UUID,
        deprecation_reason: str,
    ) -> Optional[CompanySkill]:
        """Deprecate a skill."""
        skill = await self.get_skill(skill_id)
        if not skill:
            return None
        skill.status = "deprecated"
        skill.deprecated_at = datetime.now(timezone.utc)
        skill.deprecation_reason = deprecation_reason
        await self.db.commit()
        await self.db.refresh(skill)
        return skill

    # ==================== SKILL RECOMMENDATIONS ====================

    async def create_skill_recommendation(
        self,
        employee_id: UUID,
        skill_id: UUID,
        recommended_by_id: Optional[UUID],
        reason: str,
        recommendation_type: str = "self_requested",
        project_context: Optional[str] = None,
        urgency: str = "normal",
    ) -> SkillRecommendation:
        """Create a skill recommendation for an employee."""
        employee = await self.get_employee(employee_id)
        if not employee:
            raise ValueError(f"Employee {employee_id} not found")

        skill = await self.get_skill(skill_id)
        if not skill or skill.company_id != employee.company_id:
            raise ValueError("Skill not found or not in same company")

        # Check if recommendation already exists
        existing = await self.db.execute(
            select(SkillRecommendation).where(
                SkillRecommendation.employee_id == employee_id,
                SkillRecommendation.skill_id == skill_id,
            )
        )
        if existing.scalar_one_or_none():
            raise ValueError("Recommendation already exists")

        recommendation = SkillRecommendation(
            employee_id=employee_id,
            skill_id=skill_id,
            recommended_by_id=recommended_by_id,
            recommendation_type=recommendation_type,
            reason=reason,
            project_context=project_context,
            urgency=urgency,
            installation_status="pending",
        )
        self.db.add(recommendation)
        await self.db.commit()
        await self.db.refresh(recommendation)
        return recommendation

    async def get_skill_recommendation(self, recommendation_id: UUID) -> Optional[SkillRecommendation]:
        """Get skill recommendation by ID."""
        result = await self.db.execute(
            select(SkillRecommendation).where(SkillRecommendation.id == recommendation_id)
        )
        return result.scalar_one_or_none()

    async def list_skill_recommendations(
        self,
        employee_id: Optional[UUID] = None,
        skill_id: Optional[UUID] = None,
        installation_status: Optional[str] = None,
    ) -> List[SkillRecommendation]:
        """List skill recommendations."""
        query = select(SkillRecommendation)
        if employee_id:
            query = query.where(SkillRecommendation.employee_id == employee_id)
        if skill_id:
            query = query.where(SkillRecommendation.skill_id == skill_id)
        if installation_status:
            query = query.where(SkillRecommendation.installation_status == installation_status)
        query = query.order_by(SkillRecommendation.created_at.desc())
        result = await self.db.execute(query)
        return result.scalars().all()

    async def evaluate_skill_recommendation(
        self,
        recommendation_id: UUID,
        approved: bool,
        approved_by_id: UUID,
        hr_evaluation: Optional[Dict[str, Any]] = None,
        rejection_reason: Optional[str] = None,
    ) -> Optional[SkillRecommendation]:
        """Evaluate a skill recommendation (approve/reject)."""
        recommendation = await self.get_skill_recommendation(recommendation_id)
        if not recommendation:
            return None
        approver = await self.get_employee(approved_by_id)
        if not approver or approver.company_id != recommendation.employee.company_id:
            raise ValueError("Approver must be an employee of the same company")
        recommendation.approved = approved
        recommendation.approved_by_id = approved_by_id
        recommendation.approved_at = datetime.now(timezone.utc)
        recommendation.hr_evaluation = hr_evaluation
        if not approved:
            recommendation.rejection_reason = rejection_reason
            recommendation.installation_status = "rejected"
        else:
            recommendation.installation_status = "approved"
        await self.db.commit()
        await self.db.refresh(recommendation)
        return recommendation

    # ==================== RECRUITMENT PROPOSALS ====================

    async def create_recruitment_proposal(
        self,
        company_id: UUID,
        capability_gap: str,
        required_skills: List[str],
        proposed_by_id: UUID,
        project_context: Optional[str] = None,
        department_id: Optional[UUID] = None,
        existing_employees_checked: Optional[List[Dict[str, Any]]] = None,
        github_sources_evaluated: Optional[List[Dict[str, Any]]] = None,
        recommended_approach: str = "new_hire",
        proposed_name: Optional[str] = None,
        proposed_title: Optional[str] = None,
        proposed_job_description: Optional[str] = None,
        proposed_responsibilities: Optional[List[str]] = None,
        proposed_skills: Optional[List[str]] = None,
        proposed_permissions: Optional[List[str]] = None,
        proposed_salary_usd: Optional[float] = None,
        employment_type: EmploymentType = EmploymentType.FULL_TIME,
        is_ai_agent: bool = False,
        llm_config: Optional[Dict[str, Any]] = None,
        priority: str = "normal",
    ) -> RecruitmentProposal:
        """Create a recruitment proposal for a new employee."""
        company = await self.get_company(company_id)
        if not company:
            raise ValueError(f"Company {company_id} not found")

        proposer = await self.get_employee(proposed_by_id)
        if not proposer or proposer.company_id != company_id:
            raise ValueError("Proposer must be an employee of the company")

        if department_id:
            dept = await self.get_department(department_id)
            if not dept or dept.company_id != company_id:
                raise ValueError("Department must belong to the same company")

        proposal = RecruitmentProposal(
            company_id=company_id,
            capability_gap=capability_gap,
            required_skills=required_skills,
            project_context=project_context,
            department_id=department_id,
            existing_employees_checked=existing_employees_checked or [],
            github_sources_evaluated=github_sources_evaluated or [],
            recommended_approach=recommended_approach,
            proposed_name=proposed_name,
            proposed_title=proposed_title,
            proposed_job_description=proposed_job_description,
            proposed_responsibilities=proposed_responsibilities or [],
            proposed_skills=proposed_skills or [],
            proposed_permissions=proposed_permissions or [],
            proposed_salary_usd=proposed_salary_usd,
            employment_type=employment_type,
            is_ai_agent=is_ai_agent,
            llm_config=llm_config,
            proposed_by_id=proposed_by_id,
            status="draft",
            priority=priority,
        )
        self.db.add(proposal)
        await self.db.commit()
        await self.db.refresh(proposal)
        logger.info(f"Created recruitment proposal: {proposed_title or 'Untitled'} by {proposer.full_name}")
        return proposal

    async def get_recruitment_proposal(self, proposal_id: UUID) -> Optional[RecruitmentProposal]:
        """Get recruitment proposal by ID."""
        result = await self.db.execute(
            select(RecruitmentProposal).where(RecruitmentProposal.id == proposal_id)
        )
        return result.scalar_one_or_none()

    async def list_recruitment_proposals(
        self,
        company_id: UUID,
        department_id: Optional[UUID] = None,
        status: Optional[str] = None,
        proposed_by_id: Optional[UUID] = None,
    ) -> List[RecruitmentProposal]:
        """List recruitment proposals."""
        query = select(RecruitmentProposal).where(RecruitmentProposal.company_id == company_id)
        if department_id:
            query = query.where(RecruitmentProposal.department_id == department_id)
        if status:
            query = query.where(RecruitmentProposal.status == status)
        if proposed_by_id:
            query = query.where(RecruitmentProposal.proposed_by_id == proposed_by_id)
        query = query.order_by(RecruitmentProposal.created_at.desc())
        result = await self.db.execute(query)
        return result.scalars().all()

    async def submit_recruitment_proposal(
        self,
        proposal_id: UUID,
    ) -> Optional[RecruitmentProposal]:
        """Submit a recruitment proposal for approval."""
        proposal = await self.get_recruitment_proposal(proposal_id)
        if not proposal:
            return None
        if proposal.status != "draft":
            raise ValueError("Only draft proposals can be submitted")
        proposal.status = "submitted"
        proposal.submitted_at = datetime.now(timezone.utc)
        await self.db.commit()
        await self.db.refresh(proposal)
        return proposal

    async def approve_recruitment_proposal(
        self,
        proposal_id: UUID,
        approved_by_id: UUID,
        approval_notes: Optional[str] = None,
    ) -> Optional[RecruitmentProposal]:
        """Approve a recruitment proposal."""
        proposal = await self.get_recruitment_proposal(proposal_id)
        if not proposal:
            return None
        approver = await self.get_employee(approved_by_id)
        if not approver or approver.company_id != proposal.company_id:
            raise ValueError("Approver must be an employee of the same company")
        proposal.status = "approved"
        proposal.approved_by_id = approved_by_id
        proposal.approved_at = datetime.now(timezone.utc)
        proposal.approval_notes = approval_notes
        await self.db.commit()
        await self.db.refresh(proposal)
        return proposal

    async def reject_recruitment_proposal(
        self,
        proposal_id: UUID,
        rejected_by_id: UUID,
        rejection_reason: str,
    ) -> Optional[RecruitmentProposal]:
        """Reject a recruitment proposal."""
        proposal = await self.get_recruitment_proposal(proposal_id)
        if not proposal:
            return None
        rejecter = await self.get_employee(rejected_by_id)
        if not rejecter or rejecter.company_id != proposal.company_id:
            raise ValueError("Rejecter must be an employee of the same company")
        proposal.status = "rejected"
        proposal.rejection_reason = rejection_reason
        await self.db.commit()
        await self.db.refresh(proposal)
        return proposal

    async def complete_recruitment_proposal(
        self,
        proposal_id: UUID,
        hired_employee_id: UUID,
    ) -> Optional[RecruitmentProposal]:
        """Mark recruitment proposal as completed with hired employee."""
        proposal = await self.get_recruitment_proposal(proposal_id)
        if not proposal:
            return None
        hired_employee = await self.get_employee(hired_employee_id)
        if not hired_employee or hired_employee.company_id != proposal.company_id:
            raise ValueError("Hired employee must belong to the same company")
        proposal.status = "completed"
        proposal.hired_employee_id = hired_employee_id
        proposal.completed_at = datetime.now(timezone.utc)
        await self.db.commit()
        await self.db.refresh(proposal)
        return proposal

    # ==================== COMPANY FINANCE ====================

    async def record_finance_transaction(
        self,
        company_id: UUID,
        transaction_type: str,
        category: str,
        amount_usd: float,
        description: str,
        transaction_date: datetime,
        period_start: datetime,
        period_end: datetime,
        project_id: Optional[UUID] = None,
        department_id: Optional[UUID] = None,
        employee_id: Optional[UUID] = None,
        currency: str = "USD",
        exchange_rate: float = 1.0,
        subcategory: Optional[str] = None,
        reference_id: Optional[str] = None,
        reference_type: Optional[str] = None,
        approved_by_id: Optional[UUID] = None,
    ) -> "CompanyFinance":
        """Record a financial transaction."""
        from app.models.company import CompanyFinance

        company = await self.get_company(company_id)
        if not company:
            raise ValueError(f"Company {company_id} not found")

        finance = CompanyFinance(
            company_id=company_id,
            project_id=project_id,
            department_id=department_id,
            employee_id=employee_id,
            transaction_type=transaction_type,
            category=category,
            subcategory=subcategory,
            amount_usd=amount_usd,
            currency=currency,
            exchange_rate=exchange_rate,
            description=description,
            reference_id=reference_id,
            reference_type=reference_type,
            transaction_date=transaction_date,
            period_start=period_start,
            period_end=period_end,
            approved_by_id=approved_by_id,
        )
        self.db.add(finance)
        await self.db.commit()
        await self.db.refresh(finance)
        return finance

    async def get_finance_summary(
        self,
        company_id: UUID,
        period_start: datetime,
        period_end: datetime,
        project_id: Optional[UUID] = None,
        department_id: Optional[UUID] = None,
    ) -> Dict[str, Any]:
        """Get financial summary for a period."""
        from app.models.company import CompanyFinance

        query = select(CompanyFinance).where(
            CompanyFinance.company_id == company_id,
            CompanyFinance.transaction_date >= period_start,
            CompanyFinance.transaction_date <= period_end,
        )
        if project_id:
            query = query.where(CompanyFinance.project_id == project_id)
        if department_id:
            query = query.where(CompanyFinance.department_id == department_id)

        result = await self.db.execute(query)
        transactions = result.scalars().all()

        summary = {
            "total_income": 0.0,
            "total_expenses": 0.0,
            "by_category": {},
            "by_type": {},
            "by_project": {},
            "by_department": {},
            "transaction_count": len(transactions),
        }

        for t in transactions:
            if t.amount_usd > 0:
                summary["total_income"] += t.amount_usd
            else:
                summary["total_expenses"] += abs(t.amount_usd)

            # By category
            if t.category not in summary["by_category"]:
                summary["by_category"][t.category] = 0.0
            summary["by_category"][t.category] += t.amount_usd

            # By type
            if t.transaction_type not in summary["by_type"]:
                summary["by_type"][t.transaction_type] = 0.0
            summary["by_type"][t.transaction_type] += t.amount_usd

            # By project
            if t.project_id:
                pid = str(t.project_id)
                if pid not in summary["by_project"]:
                    summary["by_project"][pid] = 0.0
                summary["by_project"][pid] += t.amount_usd

            # By department
            if t.department_id:
                did = str(t.department_id)
                if did not in summary["by_department"]:
                    summary["by_department"][did] = 0.0
                summary["by_department"][did] += t.amount_usd

        summary["net"] = summary["total_income"] - summary["total_expenses"]
        return summary