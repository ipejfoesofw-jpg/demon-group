"""Project Management Service - Projects, Tasks, Milestones, Budgets for DEMON GROUP."""
import logging
from datetime import datetime, timezone
from typing import Optional, List, Dict, Any
from uuid import UUID, uuid4

from sqlalchemy import select, and_, or_, func, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.company import (
    Company,
    Project,
    ProjectTask,
    ProjectMilestone,
    ProjectBudget,
    ProjectEmployee,
    CompanyDepartment,
    Employee,
    ProjectStatus,
    ProjectType,
    VerificationStatus,
    VerificationRiskLevel,
)
from app.services.hr_service import HRService

logger = logging.getLogger(__name__)


class ProjectService:
    """Project Management Service for DEMON GROUP."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.hr = HRService(db)

    # ==================== PROJECT MANAGEMENT ====================

    async def create_project(
        self,
        company_id: UUID,
        name: str,
        slug: str,
        display_name: str,
        project_type: ProjectType,
        description: Optional[str] = None,
        long_description: Optional[str] = None,
        primary_color: str = "#00d4aa",
        secondary_color: str = "#ffd600",
        icon: Optional[str] = None,
        product_url: Optional[str] = None,
        repository_url: Optional[str] = None,
        documentation_url: Optional[str] = None,
        project_manager_id: Optional[UUID] = None,
        executive_sponsor_id: Optional[UUID] = None,
        objectives: Optional[List[str]] = None,
        success_metrics: Optional[Dict[str, Any]] = None,
        roadmap: Optional[Dict[str, Any]] = None,
        database_schema: Optional[str] = None,
        api_namespace: Optional[str] = None,
        permissions_config: Optional[Dict[str, Any]] = None,
        allowed_roles: Optional[List[str]] = None,
        restricted_data_categories: Optional[List[str]] = None,
        budget_usd: Optional[float] = None,
        currency: str = "USD",
        start_date: Optional[datetime] = None,
        target_launch_date: Optional[datetime] = None,
    ) -> Project:
        """Create a new project."""
        company = await self.hr.get_company(company_id)
        if not company:
            raise ValueError(f"Company {company_id} not found")

        # Verify project manager if provided
        if project_manager_id:
            pm = await self.hr.get_employee(project_manager_id)
            if not pm or pm.company_id != company_id:
                raise ValueError("Project manager must be an employee of the company")

        # Verify executive sponsor if provided
        if executive_sponsor_id:
            es = await self.hr.get_employee(executive_sponsor_id)
            if not es or es.company_id != company_id:
                raise ValueError("Executive sponsor must be an employee of the company")

        project = Project(
            company_id=company_id,
            name=name,
            slug=slug,
            display_name=display_name,
            description=description,
            long_description=long_description,
            project_type=project_type,
            status=ProjectStatus.PLANNING,
            primary_color=primary_color,
            secondary_color=secondary_color,
            icon=icon,
            product_url=product_url,
            repository_url=repository_url,
            documentation_url=documentation_url,
            project_manager_id=project_manager_id,
            executive_sponsor_id=executive_sponsor_id,
            objectives=objectives or [],
            success_metrics=success_metrics or {},
            roadmap=roadmap or {},
            database_schema=database_schema,
            api_namespace=api_namespace,
            permissions_config=permissions_config or {},
            allowed_roles=allowed_roles or [],
            restricted_data_categories=restricted_data_categories or [],
            budget_usd=budget_usd,
            spent_usd=0.0,
            currency=currency,
            start_date=start_date,
            target_launch_date=target_launch_date,
        )
        self.db.add(project)
        await self.db.commit()
        await self.db.refresh(project)
        logger.info(f"Created project: {display_name} ({name}) in company {company_id}")
        return project

    async def get_project(self, project_id: UUID) -> Optional[Project]:
        """Get project by ID."""
        result = await self.db.execute(
            select(Project)
            .options(
                selectinload(Project.project_manager),
                selectinload(Project.executive_sponsor),
            )
            .where(Project.id == project_id)
        )
        return result.scalar_one_or_none()

    async def get_project_by_slug(self, company_id: UUID, slug: str) -> Optional[Project]:
        """Get project by slug within company."""
        result = await self.db.execute(
            select(Project).where(
                Project.company_id == company_id,
                Project.slug == slug
            )
        )
        return result.scalar_one_or_none()

    async def list_projects(
        self,
        company_id: UUID,
        status: Optional[ProjectStatus] = None,
        project_type: Optional[ProjectType] = None,
        project_manager_id: Optional[UUID] = None,
        skip: int = 0,
        limit: int = 50,
    ) -> List[Project]:
        """List projects for a company."""
        query = select(Project).where(Project.company_id == company_id)
        if status:
            query = query.where(Project.status == status)
        if project_type:
            query = query.where(Project.project_type == project_type)
        if project_manager_id:
            query = query.where(Project.project_manager_id == project_manager_id)
        query = query.offset(skip).limit(limit).order_by(Project.created_at.desc())
        result = await self.db.execute(query)
        return result.scalars().all()

    async def update_project(
        self,
        project_id: UUID,
        update_data: Dict[str, Any],
    ) -> Optional[Project]:
        """Update project."""
        project = await self.get_project(project_id)
        if not project:
            return None

        # Special handling for status changes
        if "status" in update_data:
            new_status = update_data["status"]
            if new_status == ProjectStatus.ACTIVE and project.status == ProjectStatus.PLANNING:
                project.start_date = project.start_date or datetime.now(timezone.utc)
            elif new_status == ProjectStatus.COMPLETED:
                project.actual_launch_date = datetime.now(timezone.utc)
            elif new_status == ProjectStatus.ARCHIVED:
                project.archived_at = datetime.now(timezone.utc)

        for key, value in update_data.items():
            if hasattr(project, key):
                setattr(project, key, value)

        await self.db.commit()
        await self.db.refresh(project)
        return project

    async def archive_project(self, project_id: UUID) -> Optional[Project]:
        """Archive a project."""
        return await self.update_project(project_id, {"status": ProjectStatus.ARCHIVED})

    # ==================== PROJECT TASK MANAGEMENT ====================

    async def create_task(
        self,
        project_id: UUID,
        title: str,
        description: str,
        objective: str,
        acceptance_criteria: List[str],
        task_type: str = "development",
        priority: str = "normal",
        estimated_hours: Optional[float] = None,
        assigned_to_id: Optional[UUID] = None,
        assigned_by_id: Optional[UUID] = None,
        required_skills: Optional[List[str]] = None,
        input_data: Optional[Dict[str, Any]] = None,
        expected_output: Optional[Dict[str, Any]] = None,
        verification_risk_level: VerificationRiskLevel = VerificationRiskLevel.LOW,
        requires_second_verifier: bool = False,
        parent_task_id: Optional[UUID] = None,
        depends_on: Optional[List[UUID]] = None,
        estimated_cost_usd: Optional[float] = None,
        deadline: Optional[datetime] = None,
    ) -> ProjectTask:
        """Create a new project task."""
        project = await self.get_project(project_id)
        if not project:
            raise ValueError(f"Project {project_id} not found")

        # Verify assignee if provided
        if assigned_to_id:
            employee = await self.hr.get_employee(assigned_to_id)
            if not employee or employee.company_id != project.company_id:
                raise ValueError("Assignee must be an employee of the project's company")
            # Check if assigned to project
            assignment = await self.hr.get_project_assignments(project_id)
            if not any(a.employee_id == assigned_to_id and a.is_active for a in assignment):
                raise ValueError("Employee must be assigned to this project")

        # Verify assigned_by if provided
        if assigned_by_id:
            employee = await self.hr.get_employee(assigned_by_id)
            if not employee or employee.company_id != project.company_id:
                raise ValueError("Assigner must be an employee of the project's company")

        # Verify parent task if provided
        if parent_task_id:
            parent = await self.get_task(parent_task_id)
            if not parent or parent.project_id != project_id:
                raise ValueError("Parent task must belong to the same project")

        # Verify dependencies
        if depends_on:
            for dep_id in depends_on:
                dep = await self.get_task(dep_id)
                if not dep or dep.project_id != project_id:
                    raise ValueError(f"Dependency task {dep_id} not found in this project")

        task = ProjectTask(
            project_id=project_id,
            title=title,
            description=description,
            objective=objective,
            acceptance_criteria=acceptance_criteria,
            task_type=task_type,
            priority=priority,
            estimated_hours=estimated_hours,
            actual_hours=0.0,
            assigned_to_id=assigned_to_id,
            assigned_by_id=assigned_by_id,
            required_skills=required_skills or [],
            input_data=input_data or {},
            expected_output=expected_output or {},
            verification_status=VerificationStatus.AWAITING_VERIFICATION,
            verification_risk_level=verification_risk_level,
            requires_second_verifier=requires_second_verifier,
            verification_evidence={},
            parent_task_id=parent_task_id,
            depends_on=depends_on or [],
            status="pending",
            estimated_cost_usd=estimated_cost_usd,
            actual_cost_usd=0.0,
            deadline=deadline,
        )
        self.db.add(task)
        await self.db.commit()
        await self.db.refresh(task)

        # Update assignee timestamp
        if assigned_to_id:
            task.assigned_at = datetime.now(timezone.utc)
            await self.db.commit()
            await self.db.refresh(task)

        logger.info(f"Created task: {title} in project {project_id}")
        return task

    async def get_task(self, task_id: UUID) -> Optional[ProjectTask]:
        """Get task by ID."""
        result = await self.db.execute(
            select(ProjectTask)
            .options(
                selectinload(ProjectTask.assigned_to),
                selectinload(ProjectTask.assigned_by),
                selectinload(ProjectTask.verifier),
                selectinload(ProjectTask.second_verifier),
                selectinload(ProjectTask.subtasks),
                selectinload(ProjectTask.parent_task),
            )
            .where(ProjectTask.id == task_id)
        )
        return result.scalar_one_or_none()

    async def list_tasks(
        self,
        project_id: UUID,
        status: Optional[str] = None,
        assigned_to_id: Optional[UUID] = None,
        verification_status: Optional[VerificationStatus] = None,
        task_type: Optional[str] = None,
        parent_task_id: Optional[UUID] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[ProjectTask]:
        """List tasks for a project."""
        query = select(ProjectTask).where(ProjectTask.project_id == project_id)
        if status:
            query = query.where(ProjectTask.status == status)
        if assigned_to_id:
            query = query.where(ProjectTask.assigned_to_id == assigned_to_id)
        if verification_status:
            query = query.where(ProjectTask.verification_status == verification_status)
        if task_type:
            query = query.where(ProjectTask.task_type == task_type)
        if parent_task_id:
            query = query.where(ProjectTask.parent_task_id == parent_task_id)
        elif parent_task_id is None:
            query = query.where(ProjectTask.parent_task_id.is_(None))
        query = query.offset(skip).limit(limit).order_by(ProjectTask.created_at.desc())
        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_task_tree(self, project_id: UUID) -> List[ProjectTask]:
        """Get full task hierarchy for a project."""
        result = await self.db.execute(
            select(ProjectTask)
            .where(ProjectTask.project_id == project_id)
            .order_by(ProjectTask.created_at)
        )
        return result.scalars().all()

    async def update_task(
        self,
        task_id: UUID,
        update_data: Dict[str, Any],
    ) -> Optional[ProjectTask]:
        """Update task."""
        task = await self.get_task(task_id)
        if not task:
            return None

        # Handle status transitions
        if "status" in update_data:
            new_status = update_data["status"]
            old_status = task.status
            if new_status == "in_progress" and old_status in ["pending", "assigned"]:
                task.started_at = datetime.now(timezone.utc)
            elif new_status == "completed" and old_status != "completed":
                task.completed_at = datetime.now(timezone.utc)
                task.verification_status = VerificationStatus.AWAITING_VERIFICATION
            elif new_status == "review" and old_status != "review":
                task.verification_status = VerificationStatus.UNDER_REVIEW

        for key, value in update_data.items():
            if hasattr(task, key):
                setattr(task, key, value)

        await self.db.commit()
        await self.db.refresh(task)
        return task

    async def assign_task(
        self,
        task_id: UUID,
        assigned_to_id: UUID,
        assigned_by_id: UUID,
    ) -> Optional[ProjectTask]:
        """Assign task to an employee."""
        task = await self.get_task(task_id)
        if not task:
            return None

        employee = await self.hr.get_employee(assigned_to_id)
        if not employee or employee.company_id != task.project.company_id:
            raise ValueError("Assignee must be an employee of the project's company")

        assigner = await self.hr.get_employee(assigned_by_id)
        if not assigner or assigner.company_id != task.project.company_id:
            raise ValueError("Assigner must be an employee of the project's company")

        # Check project assignment
        assignments = await self.hr.get_project_assignments(task.project_id)
        if not any(a.employee_id == assigned_to_id and a.is_active for a in assignments):
            raise ValueError("Employee must be assigned to this project")

        task.assigned_to_id = assigned_to_id
        task.assigned_by_id = assigned_by_id
        task.assigned_at = datetime.now(timezone.utc)
        task.status = "assigned"

        await self.db.commit()
        await self.db.refresh(task)
        return task

    async def start_task(self, task_id: UUID) -> Optional[ProjectTask]:
        """Mark task as started."""
        return await self.update_task(task_id, {"status": "in_progress"})

    async def complete_task(
        self,
        task_id: UUID,
        result: Optional[Dict[str, Any]] = None,
        actual_hours: Optional[float] = None,
    ) -> Optional[ProjectTask]:
        """Mark task as completed and ready for verification."""
        task = await self.get_task(task_id)
        if not task:
            return None

        update_data = {
            "status": "completed",
            "verification_status": VerificationStatus.AWAITING_VERIFICATION,
            "completed_at": datetime.now(timezone.utc),
        }
        if result is not None:
            update_data["result"] = result
        if actual_hours is not None:
            update_data["actual_hours"] = actual_hours

        return await self.update_task(task_id, update_data)

    async def get_tasks_awaiting_verification(self, project_id: UUID) -> List[ProjectTask]:
        """Get all tasks awaiting verification."""
        return await self.list_tasks(
            project_id=project_id,
            verification_status=VerificationStatus.AWAITING_VERIFICATION,
        )

    # ==================== PROJECT MILESTONES ====================

    async def create_milestone(
        self,
        project_id: UUID,
        name: str,
        target_date: datetime,
        description: Optional[str] = None,
        task_id: Optional[UUID] = None,
        success_criteria: Optional[List[str]] = None,
    ) -> ProjectMilestone:
        """Create a project milestone."""
        project = await self.get_project(project_id)
        if not project:
            raise ValueError(f"Project {project_id} not found")

        if task_id:
            task = await self.get_task(task_id)
            if not task or task.project_id != project_id:
                raise ValueError("Task must belong to the same project")

        milestone = ProjectMilestone(
            project_id=project_id,
            task_id=task_id,
            name=name,
            description=description,
            target_date=target_date,
            status="planned",
            completion_percentage=0,
            success_criteria=success_criteria or [],
        )
        self.db.add(milestone)
        await self.db.commit()
        await self.db.refresh(milestone)
        return milestone

    async def get_milestone(self, milestone_id: UUID) -> Optional[ProjectMilestone]:
        """Get milestone by ID."""
        result = await self.db.execute(
            select(ProjectMilestone)
            .options(selectinload(ProjectMilestone.task))
            .where(ProjectMilestone.id == milestone_id)
        )
        return result.scalar_one_or_none()

    async def list_milestones(
        self,
        project_id: UUID,
        status: Optional[str] = None,
    ) -> List[ProjectMilestone]:
        """List milestones for a project."""
        query = select(ProjectMilestone).where(ProjectMilestone.project_id == project_id)
        if status:
            query = query.where(ProjectMilestone.status == status)
        query = query.order_by(ProjectMilestone.target_date)
        result = await self.db.execute(query)
        return result.scalars().all()

    async def update_milestone(
        self,
        milestone_id: UUID,
        update_data: Dict[str, Any],
    ) -> Optional[ProjectMilestone]:
        """Update milestone."""
        milestone = await self.get_milestone(milestone_id)
        if not milestone:
            return None

        if "status" in update_data and update_data["status"] == "completed":
            update_data["actual_date"] = datetime.now(timezone.utc)
            update_data["completion_percentage"] = 100

        for key, value in update_data.items():
            if hasattr(milestone, key):
                setattr(milestone, key, value)

        await self.db.commit()
        await self.db.refresh(milestone)
        return milestone

    # ==================== PROJECT BUDGETS ====================

    async def create_budget(
        self,
        project_id: UUID,
        name: str,
        category: str,
        allocated_usd: float,
        period_start: datetime,
        period_end: datetime,
        description: Optional[str] = None,
    ) -> ProjectBudget:
        """Create a project budget."""
        project = await self.get_project(project_id)
        if not project:
            raise ValueError(f"Project {project_id} not found")

        budget = ProjectBudget(
            project_id=project_id,
            name=name,
            description=description,
            category=category,
            allocated_usd=allocated_usd,
            spent_usd=0.0,
            committed_usd=0.0,
            period_start=period_start,
            period_end=period_end,
            status="active",
        )
        self.db.add(budget)
        await self.db.commit()
        await self.db.refresh(budget)
        return budget

    async def get_budget(self, budget_id: UUID) -> Optional[ProjectBudget]:
        """Get budget by ID."""
        result = await self.db.execute(
            select(ProjectBudget).where(ProjectBudget.id == budget_id)
        )
        return result.scalar_one_or_none()

    async def list_budgets(
        self,
        project_id: UUID,
        category: Optional[str] = None,
        status: Optional[str] = None,
    ) -> List[ProjectBudget]:
        """List budgets for a project."""
        query = select(ProjectBudget).where(ProjectBudget.project_id == project_id)
        if category:
            query = query.where(ProjectBudget.category == category)
        if status:
            query = query.where(ProjectBudget.status == status)
        query = query.order_by(ProjectBudget.period_start)
        result = await self.db.execute(query)
        return result.scalars().all()

    async def update_budget_spending(
        self,
        budget_id: UUID,
        spent_usd: float,
        committed_usd: Optional[float] = None,
    ) -> Optional[ProjectBudget]:
        """Update budget spending."""
        budget = await self.get_budget(budget_id)
        if not budget:
            return None

        budget.spent_usd = spent_usd
        if committed_usd is not None:
            budget.committed_usd = committed_usd

        # Auto-update status
        if budget.spent_usd >= budget.allocated_usd:
            budget.status = "exceeded"
        elif budget.status == "exceeded" and budget.spent_usd < budget.allocated_usd:
            budget.status = "active"

        await self.db.commit()
        await self.db.refresh(budget)
        return budget

    async def get_project_budget_summary(self, project_id: UUID) -> Dict[str, Any]:
        """Get budget summary for a project."""
        budgets = await self.list_budgets(project_id)

        total_allocated = sum(b.allocated_usd for b in budgets)
        total_spent = sum(b.spent_usd for b in budgets)
        total_committed = sum(b.committed_usd for b in budgets)

        by_category = {}
        for b in budgets:
            if b.category not in by_category:
                by_category[b.category] = {
                    "allocated": 0.0,
                    "spent": 0.0,
                    "committed": 0.0,
                }
            by_category[b.category]["allocated"] += b.allocated_usd
            by_category[b.category]["spent"] += b.spent_usd
            by_category[b.category]["committed"] += b.committed_usd

        return {
            "total_allocated_usd": total_allocated,
            "total_spent_usd": total_spent,
            "total_committed_usd": total_committed,
            "remaining_usd": total_allocated - total_spent - total_committed,
            "utilization_percent": (total_spent / total_allocated * 100) if total_allocated > 0 else 0,
            "by_category": by_category,
            "budget_count": len(budgets),
        }

    # ==================== PROJECT MEMBERS & PERMISSIONS ====================

    async def add_project_member(
        self,
        project_id: UUID,
        employee_id: UUID,
        project_role: str,
        project_permissions: Optional[List[str]] = None,
        allocation_percentage: int = 100,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> ProjectEmployee:
        """Add a member to a project."""
        return await self.hr.assign_employee_to_project(
            project_id=project_id,
            employee_id=employee_id,
            project_role=project_role,
            project_permissions=project_permissions,
            allocation_percentage=allocation_percentage,
            start_date=start_date,
            end_date=end_date,
        )

    async def remove_project_member(
        self,
        project_id: UUID,
        employee_id: UUID,
    ) -> bool:
        """Remove a member from a project."""
        return await self.hr.remove_employee_from_project(project_id, employee_id)

    async def get_project_members(self, project_id: UUID) -> List[ProjectEmployee]:
        """Get all active project members."""
        return await self.hr.get_project_assignments(project_id, is_active=True)

    async def update_member_role(
        self,
        project_id: UUID,
        employee_id: UUID,
        project_role: str,
        project_permissions: Optional[List[str]] = None,
        allocation_percentage: Optional[int] = None,
    ) -> Optional[ProjectEmployee]:
        """Update a project member's role."""
        result = await self.db.execute(
            select(ProjectEmployee).where(
                ProjectEmployee.project_id == project_id,
                ProjectEmployee.employee_id == employee_id,
            )
        )
        assignment = result.scalar_one_or_none()
        if not assignment:
            return None

        assignment.project_role = project_role
        if project_permissions is not None:
            assignment.project_permissions = project_permissions
        if allocation_percentage is not None:
            assignment.allocation_percentage = allocation_percentage

        await self.db.commit()
        await self.db.refresh(assignment)
        return assignment

    # ==================== PROJECT REPORTING ====================

    async def get_project_dashboard(self, project_id: UUID) -> Dict[str, Any]:
        """Get comprehensive project dashboard data."""
        project = await self.get_project(project_id)
        if not project:
            return {}

        tasks = await self.list_tasks(project_id)
        milestones = await self.list_milestones(project_id)
        members = await self.get_project_members(project_id)
        budget_summary = await self.get_project_budget_summary(project_id)

        # Task statistics
        task_stats = {
            "total": len(tasks),
            "pending": len([t for t in tasks if t.status == "pending"]),
            "in_progress": len([t for t in tasks if t.status == "in_progress"]),
            "review": len([t for t in tasks if t.status == "review"]),
            "completed": len([t for t in tasks if t.status == "completed"]),
            "failed": len([t for t in tasks if t.status == "failed"]),
            "needs_changes": len([t for t in tasks if t.status == "needs_changes"]),
            "awaiting_verification": len([t for t in tasks if t.verification_status == VerificationStatus.AWAITING_VERIFICATION]),
            "under_review": len([t for t in tasks if t.verification_status == VerificationStatus.UNDER_REVIEW]),
            "verified_passed": len([t for t in tasks if t.verification_status in [VerificationStatus.PASSED, VerificationStatus.APPROVED_FOR_RELEASE]]),
            "verified_failed": len([t for t in tasks if t.verification_status == VerificationStatus.FAILED]),
        }

        # Upcoming milestones
        now = datetime.now(timezone.utc)
        upcoming_milestones = [
            m for m in milestones
            if m.target_date > now and m.status != "completed"
        ]
        upcoming_milestones.sort(key=lambda m: m.target_date)

        # Team allocation
        team_allocation = {}
        for member in members:
            employee = await self.hr.get_employee(member.employee_id)
            if employee:
                team_allocation[str(member.employee_id)] = {
                    "name": employee.full_name,
                    "role": member.project_role,
                    "allocation": member.allocation_percentage,
                }

        return {
            "project": {
                "id": str(project.id),
                "name": project.name,
                "display_name": project.display_name,
                "status": project.status.value,
                "project_type": project.project_type.value,
                "budget_usd": project.budget_usd,
                "spent_usd": project.spent_usd,
                "start_date": project.start_date.isoformat() if project.start_date else None,
                "target_launch_date": project.target_launch_date.isoformat() if project.target_launch_date else None,
            },
            "task_stats": task_stats,
            "milestones": [
                {
                    "id": str(m.id),
                    "name": m.name,
                    "target_date": m.target_date.isoformat(),
                    "status": m.status,
                    "completion_percentage": m.completion_percentage,
                }
                for m in upcoming_milestones[:5]
            ],
            "team": team_allocation,
            "budget": budget_summary,
        }

    async def get_employee_workload(self, project_id: UUID, employee_id: UUID) -> Dict[str, Any]:
        """Get workload for an employee on a project."""
        tasks = await self.list_tasks(project_id, assigned_to_id=employee_id)

        return {
            "total_tasks": len(tasks),
            "by_status": {
                "pending": len([t for t in tasks if t.status == "pending"]),
                "in_progress": len([t for t in tasks if t.status == "in_progress"]),
                "review": len([t for t in tasks if t.status == "review"]),
                "completed": len([t for t in tasks if t.status == "completed"]),
            },
            "total_estimated_hours": sum(t.estimated_hours or 0 for t in tasks),
            "total_actual_hours": sum(t.actual_hours for t in tasks),
            "tasks_awaiting_verification": len([t for t in tasks if t.verification_status == VerificationStatus.AWAITING_VERIFICATION]),
            "overdue_tasks": len([
                t for t in tasks
                if t.deadline and t.deadline < datetime.now(timezone.utc) and t.status not in ["completed", "failed"]
            ]),
        }