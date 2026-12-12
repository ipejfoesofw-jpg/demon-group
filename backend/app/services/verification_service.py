"""Verification Service - Independent Review Workflow for DEMON GROUP."""
import logging
from datetime import datetime, timezone
from typing import Optional, List, Dict, Any
from uuid import UUID, uuid4

from sqlalchemy import select, and_, or_, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.company import (
    VerificationTask,
    ProjectTask,
    Employee,
    Project,
    Company,
    VerificationStatus,
    VerificationRiskLevel,
)

logger = logging.getLogger(__name__)


class VerificationService:
    """Independent Verification Department Service."""

    def __init__(self, db: AsyncSession):
        self.db = db

    # ==================== VERIFICATION TASK CREATION ====================

    async def create_verification_task(
        self,
        company_id: UUID,
        title: str,
        description: str,
        source_type: str,
        source_id: UUID,
        requirements_checked: List[str],
        project_id: Optional[UUID] = None,
        project_task_id: Optional[UUID] = None,
        risk_level: VerificationRiskLevel = VerificationRiskLevel.LOW,
        priority: str = "normal",
        requires_second_verifier: bool = False,
        assigned_by_id: Optional[UUID] = None,
        completed_by_id: Optional[UUID] = None,
    ) -> VerificationTask:
        """Create a new verification task from the Verification Department."""
        # Verify company exists
        company = await self.db.execute(
            select(Company).where(Company.id == company_id)
        )
        if not company.scalar_one_or_none():
            raise ValueError(f"Company {company_id} not found")

        # Verify project if provided
        if project_id:
            project = await self.db.execute(
                select(Project).where(Project.id == project_id)
            )
            if not project.scalar_one_or_none():
                raise ValueError(f"Project {project_id} not found")

        # Verify project task if provided
        if project_task_id:
            project_task = await self.db.execute(
                select(ProjectTask).where(ProjectTask.id == project_task_id)
            )
            if not project_task.scalar_one_or_none():
                raise ValueError(f"ProjectTask {project_task_id} not found")

        verification_task = VerificationTask(
            company_id=company_id,
            project_id=project_id,
            source_type=source_type,
            source_id=source_id,
            project_task_id=project_task_id,
            title=title,
            description=description,
            requirements_checked=requirements_checked,
            risk_level=risk_level,
            priority=priority,
            requires_second_verifier=requires_second_verifier,
            assigned_by_id=assigned_by_id,
            completed_by_id=completed_by_id,
            status=VerificationStatus.AWAITING_VERIFICATION,
            files_inspected=[],
            tests_executed=[],
            test_results={},
            screenshots=[],
            logs=[],
            security_findings=[],
            remaining_problems=[],
            approved_for_release=False,
        )
        self.db.add(verification_task)
        await self.db.commit()
        await self.db.refresh(verification_task)
        logger.info(f"Created verification task: {title} (risk: {risk_level.value})")
        return verification_task

    async def create_verification_from_project_task(
        self,
        project_task_id: UUID,
        verifier_id: UUID,
        assigned_by_id: UUID,
        requires_second_verifier: bool = False,
        second_verifier_id: Optional[UUID] = None,
    ) -> VerificationTask:
        """Create a verification task from a completed project task."""
        project_task = await self.db.execute(
            select(ProjectTask).where(ProjectTask.id == project_task_id)
        )
        project_task = project_task.scalar_one_or_none()
        if not project_task:
            raise ValueError(f"ProjectTask {project_task_id} not found")

        if project_task.verification_status != VerificationStatus.AWAITING_VERIFICATION:
            raise ValueError("Project task is not awaiting verification")

        # Update project task verification status
        project_task.verification_status = VerificationStatus.UNDER_REVIEW
        project_task.verifier_id = verifier_id
        project_task.requires_second_verifier = requires_second_verifier
        project_task.second_verifier_id = second_verifier_id

        # Create verification task
        verification = await self.create_verification_task(
            company_id=project_task.project.company_id,
            project_id=project_task.project_id,
            project_task_id=project_task_id,
            title=f"Verification: {project_task.title}",
            description=f"Independent verification of project task: {project_task.description}",
            source_type="project_task",
            source_id=project_task_id,
            requirements_checked=project_task.acceptance_criteria,
            risk_level=project_task.verification_risk_level,
            priority="high" if project_task.verification_risk_level in [VerificationRiskLevel.HIGH, VerificationRiskLevel.CRITICAL] else "normal",
            requires_second_verifier=requires_second_verifier,
            assigned_by_id=assigned_by_id,
            completed_by_id=project_task.assigned_to_id,
        )

        # Link verifiers
        verification.verifier_id = verifier_id
        verification.second_verifier_id = second_verifier_id
        verification.assigned_by_id = assigned_by_id
        verification.status = VerificationStatus.UNDER_REVIEW
        verification.assigned_at = datetime.now(timezone.utc)
        verification.started_at = datetime.now(timezone.utc)

        await self.db.commit()
        await self.db.refresh(verification)
        return verification

    # ==================== VERIFICATION TASK MANAGEMENT ====================

    async def get_verification_task(self, task_id: UUID) -> Optional[VerificationTask]:
        """Get verification task by ID."""
        result = await self.db.execute(
            select(VerificationTask)
            .options(
                selectinload(VerificationTask.verifier),
                selectinload(VerificationTask.second_verifier),
                selectinload(VerificationTask.project_task),
                selectinload(VerificationTask.project),
            )
            .where(VerificationTask.id == task_id)
        )
        return result.scalar_one_or_none()

    async def list_verification_tasks(
        self,
        company_id: UUID,
        project_id: Optional[UUID] = None,
        status: Optional[VerificationStatus] = None,
        risk_level: Optional[VerificationRiskLevel] = None,
        verifier_id: Optional[UUID] = None,
        assigned_by_id: Optional[UUID] = None,
        skip: int = 0,
        limit: int = 50,
    ) -> List[VerificationTask]:
        """List verification tasks with filters."""
        query = select(VerificationTask).where(VerificationTask.company_id == company_id)
        if project_id:
            query = query.where(VerificationTask.project_id == project_id)
        if status:
            query = query.where(VerificationTask.status == status)
        if risk_level:
            query = query.where(VerificationTask.risk_level == risk_level)
        if verifier_id:
            query = query.where(
                or_(
                    VerificationTask.verifier_id == verifier_id,
                    VerificationTask.second_verifier_id == verifier_id,
                )
            )
        if assigned_by_id:
            query = query.where(VerificationTask.assigned_by_id == assigned_by_id)
        query = query.offset(skip).limit(limit).order_by(VerificationTask.created_at.desc())
        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_verification_queue(
        self,
        company_id: UUID,
        verifier_id: Optional[UUID] = None,
    ) -> List[VerificationTask]:
        """Get verification queue (awaiting or under review)."""
        query = select(VerificationTask).where(
            VerificationTask.company_id == company_id,
            VerificationTask.status.in_([
                VerificationStatus.AWAITING_VERIFICATION,
                VerificationStatus.UNDER_REVIEW,
            ])
        )
        if verifier_id:
            query = query.where(
                or_(
                    VerificationTask.verifier_id == verifier_id,
                    VerificationTask.second_verifier_id == verifier_id,
                )
            )
        query = query.order_by(
            VerificationTask.risk_level.desc(),
            VerificationTask.priority.desc(),
            VerificationTask.created_at.asc(),
        )
        result = await self.db.execute(query)
        return result.scalars().all()

    # ==================== VERIFICATION EXECUTION ====================

    async def start_verification(
        self,
        verification_id: UUID,
        verifier_id: UUID,
    ) -> Optional[VerificationTask]:
        """Start working on a verification task."""
        verification = await self.get_verification_task(verification_id)
        if not verification:
            return None

        # Verify verifier is assigned
        if verification.verifier_id != verifier_id and verification.second_verifier_id != verifier_id:
            raise ValueError("Verifier not assigned to this task")

        if verification.status == VerificationStatus.AWAITING_VERIFICATION:
            verification.status = VerificationStatus.UNDER_REVIEW
            verification.started_at = datetime.now(timezone.utc)
        elif verification.status != VerificationStatus.UNDER_REVIEW:
            raise ValueError(f"Cannot start verification in status: {verification.status.value}")

        await self.db.commit()
        await self.db.refresh(verification)
        return verification

    async def add_verification_evidence(
        self,
        verification_id: UUID,
        verifier_id: UUID,
        files_inspected: Optional[List[str]] = None,
        tests_executed: Optional[List[Dict[str, Any]]] = None,
        test_results: Optional[Dict[str, Any]] = None,
        screenshots: Optional[List[str]] = None,
        logs: Optional[List[str]] = None,
        security_findings: Optional[List[Dict[str, Any]]] = None,
    ) -> Optional[VerificationTask]:
        """Add evidence to a verification task."""
        verification = await self.get_verification_task(verification_id)
        if not verification:
            return None

        if verification.verifier_id != verifier_id and verification.second_verifier_id != verifier_id:
            raise ValueError("Verifier not assigned to this task")

        if files_inspected:
            verification.files_inspected.extend(files_inspected)
        if tests_executed:
            verification.tests_executed.extend(tests_executed)
        if test_results:
            verification.test_results.update(test_results)
        if screenshots:
            verification.screenshots.extend(screenshots)
        if logs:
            verification.logs.extend(logs)
        if security_findings:
            verification.security_findings.extend(security_findings)

        await self.db.commit()
        await self.db.refresh(verification)
        return verification

    async def make_verification_decision(
        self,
        verification_id: UUID,
        verifier_id: UUID,
        decision: str,
        notes: Optional[str] = None,
        remaining_problems: Optional[List[str]] = None,
    ) -> Optional[VerificationTask]:
        """Make a verification decision (pass/fail/needs_changes/blocked)."""
        verification = await self.get_verification_task(verification_id)
        if not verification:
            return None

        if verification.verifier_id != verifier_id and verification.second_verifier_id != verifier_id:
            raise ValueError("Verifier not assigned to this task")

        verification.verification_decision = decision
        verification.verification_notes = notes
        if remaining_problems:
            verification.remaining_problems = remaining_problems

        # Update status based on decision
        decision_lower = decision.lower()
        if decision_lower == "passed":
            verification.status = VerificationStatus.PASSED
        elif decision_lower == "failed":
            verification.status = VerificationStatus.FAILED
        elif decision_lower == "needs_changes":
            verification.status = VerificationStatus.NEEDS_CHANGES
        elif decision_lower == "blocked":
            verification.status = VerificationStatus.BLOCKED
        elif decision_lower == "approved_for_release":
            verification.status = VerificationStatus.APPROVED_FOR_RELEASE
            verification.approved_for_release = True
        else:
            raise ValueError(f"Invalid decision: {decision}")

        verification.verified_at = datetime.now(timezone.utc)
        verification.completed_at = datetime.now(timezone.utc)

        # If second verifier required, wait for their decision
        if verification.requires_second_verifier:
            if verification.verifier_id == verifier_id:
                # First verifier done, wait for second
                pass  # Status remains as set, second verifier will make final decision
            elif verification.second_verifier_id == verifier_id:
                # Second verifier made decision - this is final
                pass

        # Update linked project task if exists
        if verification.project_task_id:
            project_task = await self.db.execute(
                select(ProjectTask).where(ProjectTask.id == verification.project_task_id)
            )
            project_task = project_task.scalar_one_or_none()
            if project_task:
                project_task.verification_status = verification.status
                project_task.verification_notes = notes
                project_task.verification_decision = decision
                project_task.verified_at = verification.verified_at
                if remaining_problems:
                    project_task.error = "; ".join(remaining_problems)

        await self.db.commit()
        await self.db.refresh(verification)
        return verification

    async def make_final_verification_decision(
        self,
        verification_id: UUID,
        verifier_id: UUID,
        final_decision: str,
        approved_for_release: bool = False,
        notes: Optional[str] = None,
    ) -> Optional[VerificationTask]:
        """Make the final verification decision (typically by second verifier or lead)."""
        verification = await self.get_verification_task(verification_id)
        if not verification:
            return None

        # Only second verifier or assigned_by can make final decision
        if verification.second_verifier_id != verifier_id and verification.assigned_by_id != verifier_id:
            raise ValueError("Only second verifier or assigner can make final decision")

        verification.final_decision = final_decision
        verification.approved_for_release = approved_for_release
        verification.verification_notes = notes
        verification.verified_at = datetime.now(timezone.utc)
        verification.completed_at = datetime.now(timezone.utc)

        if approved_for_release:
            verification.status = VerificationStatus.APPROVED_FOR_RELEASE
        elif final_decision.lower() == "passed":
            verification.status = VerificationStatus.PASSED
        elif final_decision.lower() == "failed":
            verification.status = VerificationStatus.FAILED
        else:
            verification.status = VerificationStatus.NEEDS_CHANGES

        # Update linked project task
        if verification.project_task_id:
            project_task = await self.db.execute(
                select(ProjectTask).where(ProjectTask.id == verification.project_task_id)
            )
            project_task = project_task.scalar_one_or_none()
            if project_task:
                project_task.verification_status = verification.status
                project_task.verification_notes = notes
                project_task.verification_decision = final_decision
                project_task.verified_at = verification.verified_at

        await self.db.commit()
        await self.db.refresh(verification)
        logger.info(f"Final verification decision for {verification_id}: {final_decision}")
        return verification

    async def request_changes(
        self,
        verification_id: UUID,
        verifier_id: UUID,
        required_changes: List[str],
        notes: Optional[str] = None,
    ) -> Optional[VerificationTask]:
        """Request changes to the work being verified."""
        verification = await self.get_verification_task(verification_id)
        if not verification:
            return None

        if verification.verifier_id != verifier_id and verification.second_verifier_id != verifier_id:
            raise ValueError("Verifier not assigned to this task")

        verification.status = VerificationStatus.NEEDS_CHANGES
        verification.verification_decision = "needs_changes"
        verification.remaining_problems = required_changes
        verification.verification_notes = notes

        # Update linked project task
        if verification.project_task_id:
            project_task = await self.db.execute(
                select(ProjectTask).where(ProjectTask.id == verification.project_task_id)
            )
            project_task = project_task.scalar_one_or_none()
            if project_task:
                project_task.verification_status = VerificationStatus.NEEDS_CHANGES
                project_task.verification_notes = notes
                project_task.error = "; ".join(required_changes)
                project_task.status = "needs_changes"

        await self.db.commit()
        await self.db.refresh(verification)
        return verification

    async def reopen_verification(
        self,
        verification_id: UUID,
        reopened_by_id: UUID,
        reason: str,
    ) -> Optional[VerificationTask]:
        """Reopen a completed verification for re-review."""
        verification = await self.get_verification_task(verification_id)
        if not verification:
            return None

        if verification.status not in [VerificationStatus.PASSED, VerificationStatus.FAILED, VerificationStatus.APPROVED_FOR_RELEASE]:
            raise ValueError("Can only reopen completed verifications")

        verification.status = VerificationStatus.UNDER_REVIEW
        verification.verification_notes = f"Reopened: {reason}"
        verification.verification_decision = None
        verification.final_decision = None
        verification.approved_for_release = False
        verification.verified_at = None
        verification.completed_at = None
        verification.started_at = datetime.now(timezone.utc)

        # Update linked project task
        if verification.project_task_id:
            project_task = await self.db.execute(
                select(ProjectTask).where(ProjectTask.id == verification.project_task_id)
            )
            project_task = project_task.scalar_one_or_none()
            if project_task:
                project_task.verification_status = VerificationStatus.UNDER_REVIEW
                project_task.verification_notes = f"Reopened: {reason}"
                project_task.verification_decision = None
                project_task.verified_at = None

        await self.db.commit()
        await self.db.refresh(verification)
        return verification

    # ==================== SECOND VERIFIER WORKFLOW ====================

    async def assign_second_verifier(
        self,
        verification_id: UUID,
        second_verifier_id: UUID,
        assigned_by_id: UUID,
    ) -> Optional[VerificationTask]:
        """Assign a second verifier for high-risk tasks."""
        verification = await self.get_verification_task(verification_id)
        if not verification:
            return None

        if verification.assigned_by_id != assigned_by_id:
            raise ValueError("Only the assigner can add a second verifier")

        # Verify second verifier is employee of same company
        from app.services.hr_service import HRService
        hr = HRService(self.db)
        second_verifier = await hr.get_employee(second_verifier_id)
        if not second_verifier or second_verifier.company_id != verification.company_id:
            raise ValueError("Second verifier must be an employee of the same company")

        verification.second_verifier_id = second_verifier_id
        verification.requires_second_verifier = True

        await self.db.commit()
        await self.db.refresh(verification)
        return verification

    async def second_verifier_decision(
        self,
        verification_id: UUID,
        second_verifier_id: UUID,
        decision: str,
        notes: Optional[str] = None,
    ) -> Optional[VerificationTask]:
        """Second verifier makes their decision."""
        return await self.make_final_verification_decision(
            verification_id=verification_id,
            verifier_id=second_verifier_id,
            final_decision=decision,
            notes=notes,
        )

    # ==================== STATISTICS & REPORTING ====================

    async def get_verification_statistics(
        self,
        company_id: UUID,
        project_id: Optional[UUID] = None,
        period_start: Optional[datetime] = None,
        period_end: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """Get verification statistics for a company/project."""
        query = select(VerificationTask).where(VerificationTask.company_id == company_id)
        if project_id:
            query = query.where(VerificationTask.project_id == project_id)
        if period_start:
            query = query.where(VerificationTask.created_at >= period_start)
        if period_end:
            query = query.where(VerificationTask.created_at <= period_end)

        result = await self.db.execute(query)
        tasks = result.scalars().all()

        stats = {
            "total": len(tasks),
            "by_status": {},
            "by_risk_level": {},
            "by_verifier": {},
            "average_time_to_complete_hours": 0,
            "pass_rate": 0,
            "requires_second_verifier_count": 0,
        }

        completed_tasks = []
        for task in tasks:
            # By status
            status_key = task.status.value
            stats["by_status"][status_key] = stats["by_status"].get(status_key, 0) + 1

            # By risk level
            risk_key = task.risk_level.value
            stats["by_risk_level"][risk_key] = stats["by_risk_level"].get(risk_key, 0) + 1

            # By verifier
            if task.verifier_id:
                verifier_key = str(task.verifier_id)
                stats["by_verifier"][verifier_key] = stats["by_verifier"].get(verifier_key, 0) + 1

            # Second verifier
            if task.requires_second_verifier:
                stats["requires_second_verifier_count"] += 1

            # Time to complete
            if task.completed_at and task.started_at:
                completed_tasks.append(task)

        # Calculate average time and pass rate
        if completed_tasks:
            total_hours = sum(
                (t.completed_at - t.started_at).total_seconds() / 3600
                for t in completed_tasks
            )
            stats["average_time_to_complete_hours"] = total_hours / len(completed_tasks)

            passed = sum(1 for t in completed_tasks if t.status in [VerificationStatus.PASSED, VerificationStatus.APPROVED_FOR_RELEASE])
            stats["pass_rate"] = passed / len(completed_tasks) * 100

        return stats

    async def get_verifier_workload(
        self,
        company_id: UUID,
        verifier_id: UUID,
    ) -> Dict[str, Any]:
        """Get workload for a specific verifier."""
        result = await self.db.execute(
            select(VerificationTask).where(
                VerificationTask.company_id == company_id,
                or_(
                    VerificationTask.verifier_id == verifier_id,
                    VerificationTask.second_verifier_id == verifier_id,
                ),
                VerificationTask.status.in_([
                    VerificationStatus.AWAITING_VERIFICATION,
                    VerificationStatus.UNDER_REVIEW,
                ])
            )
        )
        tasks = result.scalars().all()

        return {
            "pending_count": len([t for t in tasks if t.status == VerificationStatus.AWAITING_VERIFICATION]),
            "in_progress_count": len([t for t in tasks if t.status == VerificationStatus.UNDER_REVIEW]),
            "high_risk_count": len([t for t in tasks if t.risk_level in [VerificationRiskLevel.HIGH, VerificationRiskLevel.CRITICAL]]),
            "tasks": [
                {
                    "id": str(t.id),
                    "title": t.title,
                    "status": t.status.value,
                    "risk_level": t.risk_level.value,
                    "is_primary_verifier": t.verifier_id == verifier_id,
                    "created_at": t.created_at.isoformat(),
                }
                for t in tasks
            ],
        }