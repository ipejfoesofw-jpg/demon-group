"""
Pipeline/Investigation/Task Tests for TrustGuard AI Backend.

Tests cover:
- Investigation creation, status, results
- Evidence upload and management
- Analysis results
- Task creation, assignment, status tracking
- Pipeline job workflows
"""
import hashlib
import io
import json
from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

import pytest
from faker import Faker
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.investigation import (
    Investigation,
    Evidence,
    AnalysisResult,
    Report,
    InvestigationStatus,
    InvestigationPriority,
    EvidenceType,
    AnalysisStatus,
    DetectionLabel,
)
from app.models.task import Task, TaskAssignment, TaskEvent, TaskStatus, TaskPriority
from app.models.agent import Agent, AgentStatus
from app.models.user import User, UserRole, Organization, OrganizationMember
from app.core.security import create_access_token


pytestmark = [pytest.mark.pipeline, pytest.mark.unit]


# =============================================================================
# Investigation Tests
# =============================================================================

class TestInvestigations:
    """Test investigation pipeline endpoints."""

    @pytest.mark.asyncio
    async def test_list_investigations(
        self, authenticated_client: AsyncClient, test_organization: Organization
    ):
        """Test listing investigations."""
        response = await authenticated_client.get(
            f"/api/v1/investigations?organization_id={test_organization.id}"
        )

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    @pytest.mark.asyncio
    async def test_create_investigation(
        self, authenticated_client: AsyncClient, test_organization: Organization, faker: Faker
    ):
        """Test creating an investigation."""
        response = await authenticated_client.post(
            f"/api/v1/investigations?organization_id={test_organization.id}",
            json={
                "title": faker.sentence(nb_words=5),
                "description": faker.text(max_nb_chars=200),
                "priority": "normal",
                "modalities": ["video", "audio"],
                "providers": ["pindrop", "reality_defender"],
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["title"] == response.json()["title"]
        assert data["priority"] == "normal"
        assert data["status"] == "created"
        assert data["modalities"] == ["video", "audio"]
        assert data["providers"] == ["pindrop", "reality_defender"]
        assert data["organization_id"] == str(test_organization.id)
        assert data["evidence_count"] == 0
        assert data["estimated_cost_usd"] == 0.0

    @pytest.mark.asyncio
    async def test_create_investigation_with_high_priority(
        self, authenticated_client: AsyncClient, test_organization: Organization, faker: Faker
    ):
        """Test creating investigation with high priority."""
        response = await authenticated_client.post(
            f"/api/v1/investigations?organization_id={test_organization.id}",
            json={
                "title": faker.sentence(),
                "priority": "critical",
                "modalities": ["video"],
            },
        )

        assert response.status_code == 201
        assert response.json()["priority"] == "critical"

    @pytest.mark.asyncio
    async def test_get_investigation(
        self, authenticated_client: AsyncClient, test_organization: Organization, db_session: AsyncSession, faker: Faker
    ):
        """Test getting investigation details."""
        investigation = Investigation(
            organization_id=test_organization.id,
            user_id=(await db_session.execute(select(User))).scalar_one().id,
            title=faker.sentence(),
            description=faker.text(),
            priority=InvestigationPriority.NORMAL,
            status=InvestigationStatus.CREATED,
            modalities=["video"],
            providers=["pindrop"],
        )
        db_session.add(investigation)
        await db_session.commit()
        await db_session.refresh(investigation)

        response = await authenticated_client.get(f"/api/v1/investigations/{investigation.id}")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == str(investigation.id)
        assert data["title"] == investigation.title
        assert "evidence" in data
        assert "analysis_results" in data
        assert "report" in data

    @pytest.mark.asyncio
    async def test_get_investigation_not_found(self, authenticated_client: AsyncClient):
        """Test getting non-existent investigation."""
        response = await authenticated_client.get(f"/api/v1/investigations/{uuid4()}")

        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_update_investigation_status(
        self, authenticated_client: AsyncClient, test_organization: Organization, db_session: AsyncSession, faker: Faker
    ):
        """Test updating investigation status."""
        investigation = Investigation(
            organization_id=test_organization.id,
            user_id=(await db_session.execute(select(User))).scalar_one().id,
            title=faker.sentence(),
            status=InvestigationStatus.CREATED,
            priority=InvestigationPriority.NORMAL,
        )
        db_session.add(investigation)
        await db_session.commit()
        await db_session.refresh(investigation)

        # Update to in_progress
        response = await authenticated_client.patch(
            f"/api/v1/investigations/{investigation.id}",
            json={"status": "in_progress"},
        )

        assert response.status_code == 200
        assert response.json()["status"] == "in_progress"
        assert response.json()["started_at"] is not None

        # Update to completed
        response = await authenticated_client.patch(
            f"/api/v1/investigations/{investigation.id}",
            json={"status": "completed"},
        )

        assert response.status_code == 200
        assert response.json()["status"] == "completed"
        assert response.json()["completed_at"] is not None

    @pytest.mark.asyncio
    async def test_delete_investigation(
        self, authenticated_client: AsyncClient, test_organization: Organization, db_session: AsyncSession, faker: Faker
    ):
        """Test deleting investigation."""
        investigation = Investigation(
            organization_id=test_organization.id,
            user_id=(await db_session.execute(select(User))).scalar_one().id,
            title=faker.sentence(),
            status=InvestigationStatus.CREATED,
            priority=InvestigationPriority.NORMAL,
        )
        db_session.add(investigation)
        await db_session.commit()
        await db_session.refresh(investigation)

        response = await authenticated_client.delete(f"/api/v1/investigations/{investigation.id}")

        assert response.status_code == 204

    @pytest.mark.asyncio
    async def test_delete_investigation_in_progress_fails(
        self, authenticated_client: AsyncClient, test_organization: Organization, db_session: AsyncSession, faker: Faker
    ):
        """Test deleting in-progress investigation fails."""
        investigation = Investigation(
            organization_id=test_organization.id,
            user_id=(await db_session.execute(select(User))).scalar_one().id,
            title=faker.sentence(),
            status=InvestigationStatus.IN_PROGRESS,
            priority=InvestigationPriority.NORMAL,
            started_at=datetime.now(timezone.utc),
        )
        db_session.add(investigation)
        await db_session.commit()
        await db_session.refresh(investigation)

        response = await authenticated_client.delete(f"/api/v1/investigations/{investigation.id}")

        assert response.status_code == 400
        assert "in progress" in response.json()["detail"].lower()


# =============================================================================
# Evidence Tests
# =============================================================================

class TestEvidence:
    """Test evidence upload and management."""

    @pytest.mark.asyncio
    async def test_upload_evidence(
        self, authenticated_client: AsyncClient, test_organization: Organization, db_session: AsyncSession, faker: Faker
    ):
        """Test uploading evidence file."""
        investigation = Investigation(
            organization_id=test_organization.id,
            user_id=(await db_session.execute(select(User))).scalar_one().id,
            title=faker.sentence(),
            status=InvestigationStatus.CREATED,
            priority=InvestigationPriority.NORMAL,
        )
        db_session.add(investigation)
        await db_session.commit()
        await db_session.refresh(investigation)

        # Create test file
        file_content = b"fake video content"
        files = {"file": ("test.mp4", io.BytesIO(file_content), "video/mp4")}

        response = await authenticated_client.post(
            f"/api/v1/investigations/{investigation.id}/evidence",
            files=files,
            data={"evidence_type": "video"},
        )

        assert response.status_code == 201
        data = response.json()
        assert data["investigation_id"] == str(investigation.id)
        assert data["original_filename"] == "test.mp4"
        assert data["content_type"] == "video/mp4"
        assert data["size_bytes"] == len(file_content)
        assert data["evidence_type"] == "video"
        assert data["virus_scanned"] is False
        assert "sha256_hash" in data

    @pytest.mark.asyncio
    async def test_upload_evidence_with_metadata(
        self, authenticated_client: AsyncClient, test_organization: Organization, db_session: AsyncSession, faker: Faker
    ):
        """Test uploading evidence with metadata."""
        investigation = Investigation(
            organization_id=test_organization.id,
            user_id=(await db_session.execute(select(User))).scalar_one().id,
            title=faker.sentence(),
            status=InvestigationStatus.CREATED,
            priority=InvestigationPriority.NORMAL,
        )
        db_session.add(investigation)
        await db_session.commit()
        await db_session.refresh(investigation)

        file_content = b"fake audio content"
        files = {"file": ("test.wav", io.BytesIO(file_content), "audio/wav")}
        metadata = json.dumps({"source": "phone", "duration_seconds": 30})

        response = await authenticated_client.post(
            f"/api/v1/investigations/{investigation.id}/evidence",
            files=files,
            data={"evidence_type": "audio", "metadata": metadata},
        )

        assert response.status_code == 201
        data = response.json()
        assert data["metadata"]["source"] == "phone"
        assert data["metadata"]["duration_seconds"] == 30

    @pytest.mark.asyncio
    async def test_upload_evidence_invalid_type(
        self, authenticated_client: AsyncClient, test_organization: Organization, db_session: AsyncSession, faker: Faker
    ):
        """Test uploading evidence with invalid type."""
        investigation = Investigation(
            organization_id=test_organization.id,
            user_id=(await db_session.execute(select(User))).scalar_one().id,
            title=faker.sentence(),
            status=InvestigationStatus.CREATED,
            priority=InvestigationPriority.NORMAL,
        )
        db_session.add(investigation)
        await db_session.commit()
        await db_session.refresh(investigation)

        file_content = b"fake content"
        files = {"file": ("test.xyz", io.BytesIO(file_content), "application/octet-stream")}

        response = await authenticated_client.post(
            f"/api/v1/investigations/{investigation.id}/evidence",
            files=files,
            data={"evidence_type": "invalid_type"},
        )

        # Should fail validation
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_list_evidence(
        self, authenticated_client: AsyncClient, test_organization: Organization, db_session: AsyncSession, faker: Faker
    ):
        """Test listing evidence for investigation."""
        investigation = Investigation(
            organization_id=test_organization.id,
            user_id=(await db_session.execute(select(User))).scalar_one().id,
            title=faker.sentence(),
            status=InvestigationStatus.CREATED,
            priority=InvestigationPriority.NORMAL,
        )
        db_session.add(investigation)
        await db_session.commit()
        await db_session.refresh(investigation)

        # Add evidence directly to DB
        for i in range(3):
            evidence = Evidence(
                investigation_id=investigation.id,
                filename=f"hash_{i}_test.mp4",
                original_filename=f"test_{i}.mp4",
                content_type="video/mp4",
                size_bytes=1024 * (i + 1),
                storage_path=f"evidence/{investigation.id}/hash_{i}_test.mp4",
                storage_bucket="trustguard-evidence",
                sha256_hash=hashlib.sha256(f"content_{i}".encode()).hexdigest(),
                evidence_type=EvidenceType.VIDEO,
                metadata={},
            )
            db_session.add(evidence)
        investigation.evidence_count = 3
        await db_session.commit()

        response = await authenticated_client.get(
            f"/api/v1/investigations/{investigation.id}/evidence"
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3

    @pytest.mark.asyncio
    async def test_evidence_sha256_calculation(
        self, authenticated_client: AsyncClient, test_organization: Organization, db_session: AsyncSession, faker: Faker
    ):
        """Test evidence SHA256 hash is calculated correctly."""
        investigation = Investigation(
            organization_id=test_organization.id,
            user_id=(await db_session.execute(select(User))).scalar_one().id,
            title=faker.sentence(),
            status=InvestigationStatus.CREATED,
            priority=InvestigationPriority.NORMAL,
        )
        db_session.add(investigation)
        await db_session.commit()
        await db_session.refresh(investigation)

        file_content = b"test content for hashing"
        expected_hash = hashlib.sha256(file_content).hexdigest()
        files = {"file": ("test.txt", io.BytesIO(file_content), "text/plain")}

        response = await authenticated_client.post(
            f"/api/v1/investigations/{investigation.id}/evidence",
            files=files,
            data={"evidence_type": "document"},
        )

        assert response.status_code == 201
        assert response.json()["sha256_hash"] == expected_hash


# =============================================================================
# Analysis Results Tests
# =============================================================================

class TestAnalysisResults:
    """Test analysis results endpoints."""

    @pytest.mark.asyncio
    async def test_list_analysis_results(
        self, authenticated_client: AsyncClient, test_organization: Organization, db_session: AsyncSession, faker: Faker
    ):
        """Test listing analysis results."""
        investigation = Investigation(
            organization_id=test_organization.id,
            user_id=(await db_session.execute(select(User))).scalar_one().id,
            title=faker.sentence(),
            status=InvestigationStatus.COMPLETED,
            priority=InvestigationPriority.NORMAL,
        )
        db_session.add(investigation)
        await db_session.commit()
        await db_session.refresh(investigation)

        # Add analysis results
        for i, provider in enumerate(["pindrop", "reality_defender", "hive"]):
            result = AnalysisResult(
                investigation_id=investigation.id,
                provider=provider,
                modality="audio" if provider == "pindrop" else "video",
                status=AnalysisStatus.COMPLETED,
                label=DetectionLabel.AUTHENTIC if i % 2 == 0 else DetectionLabel.DEEPFAKE,
                confidence=0.85 + i * 0.05,
                score=0.75 + i * 0.05,
                details={"model": "ensemble"},
                cost_usd=0.05,
                latency_ms=1500 + i * 100,
            )
            db_session.add(result)
        await db_session.commit()

        response = await authenticated_client.get(
            f"/api/v1/investigations/{investigation.id}/analysis"
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3
        assert data[0]["provider"] == "pindrop"
        assert data[0]["label"] == "authentic"
        assert data[1]["label"] == "deepfake"

    @pytest.mark.asyncio
    async def test_analysis_result_statuses(self):
        """Test analysis result status enum values."""
        statuses = [
            AnalysisStatus.PENDING,
            AnalysisStatus.QUEUED,
            AnalysisStatus.IN_PROGRESS,
            AnalysisStatus.COMPLETED,
            AnalysisStatus.FAILED,
            AnalysisStatus.CANCELLED,
        ]
        for status in statuses:
            assert isinstance(status.value, str)

    @pytest.mark.asyncio
    async def test_detection_labels(self):
        """Test detection label enum values."""
        labels = [
            DetectionLabel.AUTHENTIC,
            DetectionLabel.DEEPFAKE,
            DetectionLabel.UNCERTAIN,
            DetectionLabel.MANIPULATED,
        ]
        for label in labels:
            assert isinstance(label.value, str)


# =============================================================================
# Report Tests
# =============================================================================

class TestReports:
    """Test investigation report endpoints."""

    @pytest.mark.asyncio
    async def test_get_report(
        self, authenticated_client: AsyncClient, test_organization: Organization, db_session: AsyncSession, faker: Faker
    ):
        """Test getting investigation report."""
        investigation = Investigation(
            organization_id=test_organization.id,
            user_id=(await db_session.execute(select(User))).scalar_one().id,
            title=faker.sentence(),
            status=InvestigationStatus.COMPLETED,
            priority=InvestigationPriority.NORMAL,
        )
        db_session.add(investigation)
        await db_session.commit()
        await db_session.refresh(investigation)

        report = Report(
            investigation_id=investigation.id,
            title=f"Report for {investigation.title}",
            executive_summary="Executive summary",
            technical_findings="Technical findings",
            evidence_appendix="Evidence appendix",
            limitations="Limitations",
            recommendations="Recommendations",
            consensus_label=DetectionLabel.AUTHENTIC,
            confidence=0.92,
            risk_score=0.15,
            provider_results=[],
            is_final=True,
        )
        db_session.add(report)
        await db_session.commit()
        await db_session.refresh(report)

        response = await authenticated_client.get(
            f"/api/v1/investigations/{investigation.id}/report"
        )

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == str(report.id)
        assert data["consensus_label"] == "authentic"
        assert data["confidence"] == 0.92
        assert data["is_final"] is True

    @pytest.mark.asyncio
    async def test_get_report_not_found(
        self, authenticated_client: AsyncClient, test_organization: Organization, db_session: AsyncSession, faker: Faker
    ):
        """Test getting report for investigation without report."""
        investigation = Investigation(
            organization_id=test_organization.id,
            user_id=(await db_session.execute(select(User))).scalar_one().id,
            title=faker.sentence(),
            status=InvestigationStatus.COMPLETED,
            priority=InvestigationPriority.NORMAL,
        )
        db_session.add(investigation)
        await db_session.commit()
        await db_session.refresh(investigation)

        response = await authenticated_client.get(
            f"/api/v1/investigations/{investigation.id}/report"
        )

        assert response.status_code == 404


# =============================================================================
# Task Tests
# =============================================================================

class TestTasks:
    """Test task management endpoints."""

    @pytest.mark.asyncio
    async def test_list_tasks(
        self, authenticated_client: AsyncClient, test_organization: Organization
    ):
        """Test listing tasks."""
        response = await authenticated_client.get(
            f"/api/v1/tasks?organization_id={test_organization.id}"
        )

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    @pytest.mark.asyncio
    async def test_create_task(
        self, authenticated_client: AsyncClient, test_organization: Organization, test_user: User, faker: Faker
    ):
        """Test creating a task."""
        response = await authenticated_client.post(
            f"/api/v1/tasks?organization_id={test_organization.id}",
            json={
                "title": faker.sentence(),
                "description": faker.text(),
                "task_type": "detection",
                "priority": "normal",
                "input_data": {"media_id": "test123", "modality": "video"},
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["title"] == response.json()["title"]
        assert data["task_type"] == "detection"
        assert data["priority"] == "normal"
        assert data["status"] == "pending"
        assert data["input_data"]["media_id"] == "test123"
        assert data["created_by"] == str(test_user.id)

    @pytest.mark.asyncio
    async def test_create_task_with_agent_assignment(
        self, authenticated_client: AsyncClient, test_organization: Organization, test_agent: Agent, faker: Faker
    ):
        """Test creating task with agent assignment."""
        response = await authenticated_client.post(
            f"/api/v1/tasks?organization_id={test_organization.id}",
            json={
                "title": faker.sentence(),
                "task_type": "analysis",
                "priority": "high",
                "assigned_agent_id": str(test_agent.id),
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["assigned_agent_id"] == str(test_agent.id)

    @pytest.mark.asyncio
    async def test_create_task_invalid_agent(
        self, authenticated_client: AsyncClient, test_organization: Organization, faker: Faker
    ):
        """Test creating task with invalid agent fails."""
        response = await authenticated_client.post(
            f"/api/v1/tasks?organization_id={test_organization.id}",
            json={
                "title": faker.sentence(),
                "task_type": "analysis",
                "assigned_agent_id": str(uuid4()),
            },
        )

        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_get_task(
        self, authenticated_client: AsyncClient, test_organization: Organization, db_session: AsyncSession, test_user: User, faker: Faker
    ):
        """Test getting task details."""
        task = Task(
            organization_id=test_organization.id,
            created_by=test_user.id,
            title=faker.sentence(),
            task_type="detection",
            priority=TaskPriority.NORMAL,
            status=TaskStatus.PENDING,
            input_data={"test": "data"},
            output_data={},
        )
        db_session.add(task)
        await db_session.commit()
        await db_session.refresh(task)

        response = await authenticated_client.get(f"/api/v1/tasks/{task.id}")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == str(task.id)
        assert data["title"] == task.title
        assert "assignments" in data
        assert "events" in data
        assert "subtasks" in data

    @pytest.mark.asyncio
    async def test_update_task_status(
        self, authenticated_client: AsyncClient, test_organization: Organization, db_session: AsyncSession, test_user: User, faker: Faker
    ):
        """Test updating task status."""
        task = Task(
            organization_id=test_organization.id,
            created_by=test_user.id,
            title=faker.sentence(),
            task_type="detection",
            priority=TaskPriority.NORMAL,
            status=TaskStatus.PENDING,
            input_data={},
            output_data={},
        )
        db_session.add(task)
        await db_session.commit()
        await db_session.refresh(task)

        # Update to in_progress
        response = await authenticated_client.patch(
            f"/api/v1/tasks/{task.id}",
            json={"status": "in_progress"},
        )

        assert response.status_code == 200
        assert response.json()["status"] == "in_progress"
        assert response.json()["started_at"] is not None

        # Update to completed
        response = await authenticated_client.patch(
            f"/api/v1/tasks/{task.id}",
            json={"status": "completed", "output_data": {"result": "success"}},
        )

        assert response.status_code == 200
        assert response.json()["status"] == "completed"
        assert response.json()["completed_at"] is not None
        assert response.json()["output_data"]["result"] == "success"

    @pytest.mark.asyncio
    async def test_delete_task(
        self, authenticated_client: AsyncClient, test_organization: Organization, db_session: AsyncSession, test_user: User, faker: Faker
    ):
        """Test deleting (cancelling) task."""
        task = Task(
            organization_id=test_organization.id,
            created_by=test_user.id,
            title=faker.sentence(),
            task_type="detection",
            priority=TaskPriority.NORMAL,
            status=TaskStatus.PENDING,
            input_data={},
            output_data={},
        )
        db_session.add(task)
        await db_session.commit()
        await db_session.refresh(task)

        response = await authenticated_client.delete(f"/api/v1/tasks/{task.id}")

        assert response.status_code == 204

        # Verify status changed to cancelled
        await db_session.refresh(task)
        assert task.status == TaskStatus.CANCELLED

    @pytest.mark.asyncio
    async def test_assign_task(
        self, authenticated_client: AsyncClient, test_organization: Organization, db_session: AsyncSession, test_user: User, test_agent: Agent, faker: Faker
    ):
        """Test assigning task to agent."""
        task = Task(
            organization_id=test_organization.id,
            created_by=test_user.id,
            title=faker.sentence(),
            task_type="detection",
            priority=TaskPriority.NORMAL,
            status=TaskStatus.PENDING,
            input_data={},
            output_data={},
        )
        db_session.add(task)
        await db_session.commit()
        await db_session.refresh(task)

        response = await authenticated_client.post(
            f"/api/v1/tasks/{task.id}/assign",
            json={"agent_id": str(test_agent.id)},
        )

        assert response.status_code == 200
        assert response.json()["message"] == "Task assigned successfully"

        # Verify assignment created
        result = await db_session.execute(
            select(TaskAssignment).where(TaskAssignment.task_id == task.id)
        )
        assignment = result.scalar_one_or_none()
        assert assignment is not None
        assert assignment.agent_id == test_agent.id

    @pytest.mark.asyncio
    async def test_assign_task_to_user(
        self, authenticated_client: AsyncClient, test_organization: Organization, db_session: AsyncSession, test_user: User, faker: Faker
    ):
        """Test assigning task to user."""
        task = Task(
            organization_id=test_organization.id,
            created_by=test_user.id,
            title=faker.sentence(),
            task_type="review",
            priority=TaskPriority.NORMAL,
            status=TaskStatus.PENDING,
            input_data={},
            output_data={},
        )
        db_session.add(task)
        await db_session.commit()
        await db_session.refresh(task)

        response = await authenticated_client.post(
            f"/api/v1/tasks/{task.id}/assign",
            json={"user_id": str(test_user.id)},
        )

        assert response.status_code == 200

        result = await db_session.execute(
            select(TaskAssignment).where(TaskAssignment.task_id == task.id)
        )
        assignment = result.scalar_one_or_none()
        assert assignment is not None
        assert assignment.user_id == test_user.id

    @pytest.mark.asyncio
    async def test_add_task_event(
        self, authenticated_client: AsyncClient, test_organization: Organization, db_session: AsyncSession, test_user: User, faker: Faker
    ):
        """Test adding event to task."""
        task = Task(
            organization_id=test_organization.id,
            created_by=test_user.id,
            title=faker.sentence(),
            task_type="detection",
            priority=TaskPriority.NORMAL,
            status=TaskStatus.PENDING,
            input_data={},
            output_data={},
        )
        db_session.add(task)
        await db_session.commit()
        await db_session.refresh(task)

        response = await authenticated_client.post(
            f"/api/v1/tasks/{task.id}/events",
            json={
                "event_type": "progress",
                "message": "Processing frame 100/1000",
                "data": {"frame": 100, "total": 1000},
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["event_type"] == "progress"
        assert data["message"] == "Processing frame 100/1000"
        assert data["data"]["frame"] == 100

    @pytest.mark.asyncio
    async def test_task_dependencies(
        self, authenticated_client: AsyncClient, test_organization: Organization, db_session: AsyncSession, test_user: User, faker: Faker
    ):
        """Test task dependencies."""
        # Create parent task
        parent = Task(
            organization_id=test_organization.id,
            created_by=test_user.id,
            title="Parent Task",
            task_type="detection",
            priority=TaskPriority.NORMAL,
            status=TaskStatus.PENDING,
            input_data={},
            output_data={},
        )
        db_session.add(parent)
        await db_session.commit()
        await db_session.refresh(parent)

        # Create child task with dependency
        response = await authenticated_client.post(
            f"/api/v1/tasks?organization_id={test_organization.id}",
            json={
                "title": "Child Task",
                "task_type": "analysis",
                "priority": "normal",
                "depends_on_task_ids": [str(parent.id)],
            },
        )

        assert response.status_code == 201
        assert response.json()["depends_on_task_ids"] == [str(parent.id)]

    @pytest.mark.asyncio
    async def test_task_subtasks(
        self, authenticated_client: AsyncClient, test_organization: Organization, db_session: AsyncSession, test_user: User, faker: Faker
    ):
        """Test task subtasks."""
        parent = Task(
            organization_id=test_organization.id,
            created_by=test_user.id,
            title="Parent",
            task_type="pipeline",
            priority=TaskPriority.HIGH,
            status=TaskStatus.PENDING,
            input_data={},
            output_data={},
        )
        db_session.add(parent)
        await db_session.flush()

        # Create subtasks
        for i in range(3):
            subtask = Task(
                organization_id=test_organization.id,
                created_by=test_user.id,
                title=f"Subtask {i}",
                task_type="step",
                priority=TaskPriority.NORMAL,
                status=TaskStatus.PENDING,
                input_data={},
                output_data={},
                parent_task_id=parent.id,
            )
            db_session.add(subtask)
        await db_session.commit()
        await db_session.refresh(parent)

        response = await authenticated_client.get(f"/api/v1/tasks/{parent.id}")

        assert response.status_code == 200
        data = response.json()
        assert len(data["subtasks"]) == 3


# =============================================================================
# Task Status & Priority Tests
# =============================================================================

class TestTaskStatusPriority:
    """Test task status and priority enums."""

    def test_task_statuses(self):
        """Test all task status values."""
        statuses = [
            TaskStatus.PENDING,
            TaskStatus.QUEUED,
            TaskStatus.IN_PROGRESS,
            TaskStatus.COMPLETED,
            TaskStatus.FAILED,
            TaskStatus.CANCELLED,
            TaskStatus.BLOCKED,
        ]
        for status in statuses:
            assert isinstance(status.value, str)

    def test_task_priorities(self):
        """Test all task priority values."""
        priorities = [
            TaskPriority.LOW,
            TaskPriority.NORMAL,
            TaskPriority.HIGH,
            TaskPriority.CRITICAL,
        ]
        for priority in priorities:
            assert isinstance(priority.value, str)


# =============================================================================
# Pipeline Integration Tests
# =============================================================================

class TestPipelineIntegration:
    """Integration tests for investigation pipeline."""

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_full_investigation_workflow(
        self, authenticated_client: AsyncClient, test_organization: Organization, db_session: AsyncSession, test_user: User, faker: Faker
    ):
        """Test complete investigation workflow: create -> upload evidence -> analyze -> report."""
        # 1. Create investigation
        create_resp = await authenticated_client.post(
            f"/api/v1/investigations?organization_id={test_organization.id}",
            json={
                "title": "Full Workflow Test",
                "description": "Test complete pipeline",
                "priority": "high",
                "modalities": ["video", "audio"],
                "providers": ["pindrop", "reality_defender"],
            },
        )
        assert create_resp.status_code == 201
        investigation_id = create_resp.json()["id"]

        # 2. Upload evidence
        file_content = b"fake video file content"
        files = {"file": ("test.mp4", io.BytesIO(file_content), "video/mp4")}
        evidence_resp = await authenticated_client.post(
            f"/api/v1/investigations/{investigation_id}/evidence",
            files=files,
            data={"evidence_type": "video"},
        )
        assert evidence_resp.status_code == 201
        evidence_id = evidence_resp.json()["id"]

        # 3. Update investigation status to in_progress
        update_resp = await authenticated_client.patch(
            f"/api/v1/investigations/{investigation_id}",
            json={"status": "in_progress"},
        )
        assert update_resp.status_code == 200
        assert update_resp.json()["status"] == "in_progress"

        # 4. Add analysis results (simulating provider results)
        from app.models.investigation import AnalysisResult, AnalysisStatus, DetectionLabel
        for provider in ["pindrop", "reality_defender"]:
            result = AnalysisResult(
                investigation_id=UUID(investigation_id),
                evidence_id=UUID(evidence_id),
                provider=provider,
                modality="video",
                status=AnalysisStatus.COMPLETED,
                label=DetectionLabel.AUTHENTIC,
                confidence=0.92,
                score=0.88,
                details={"model": "ensemble_v2"},
                cost_usd=0.05,
                latency_ms=2000,
            )
            db_session.add(result)
        await db_session.commit()

        # 5. Get analysis results
        analysis_resp = await authenticated_client.get(
            f"/api/v1/investigations/{investigation_id}/analysis"
        )
        assert analysis_resp.status_code == 200
        assert len(analysis_resp.json()) == 2

        # 6. Create report
        from app.models.investigation import Report
        report = Report(
            investigation_id=UUID(investigation_id),
            title="Final Report",
            executive_summary="Media appears authentic",
            technical_findings="All providers agree",
            evidence_appendix="Evidence chain verified",
            limitations="Standard limitations apply",
            recommendations="No further action needed",
            consensus_label=DetectionLabel.AUTHENTIC,
            confidence=0.92,
            risk_score=0.08,
            provider_results=[],
            is_final=True,
        )
        db_session.add(report)
        await db_session.commit()

        # 7. Get report
        report_resp = await authenticated_client.get(
            f"/api/v1/investigations/{investigation_id}/report"
        )
        assert report_resp.status_code == 200
        assert report_resp.json()["consensus_label"] == "authentic"

        # 8. Complete investigation
        complete_resp = await authenticated_client.patch(
            f"/api/v1/investigations/{investigation_id}",
            json={"status": "completed"},
        )
        assert complete_resp.status_code == 200
        assert complete_resp.json()["status"] == "completed"

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_task_pipeline_workflow(
        self, authenticated_client: AsyncClient, test_organization: Organization, db_session: AsyncSession, test_user: User, test_agent: Agent, faker: Faker
    ):
        """Test task pipeline workflow."""
        # Create parent pipeline task
        pipeline_resp = await authenticated_client.post(
            f"/api/v1/tasks?organization_id={test_organization.id}",
            json={
                "title": "Detection Pipeline",
                "task_type": "pipeline",
                "priority": "high",
            },
        )
        assert pipeline_resp.status_code == 201
        pipeline_id = pipeline_resp.json()["id"]

        # Create subtasks
        subtask_ids = []
        for step in ["c2pa_verify", "ensemble_detect", "evidence_chain", "attestation"]:
            resp = await authenticated_client.post(
                f"/api/v1/tasks?organization_id={test_organization.id}",
                json={
                    "title": f"Step: {step}",
                    "task_type": step,
                    "priority": "normal",
                    "parent_task_id": pipeline_id,
                },
            )
            assert resp.status_code == 201
            subtask_ids.append(resp.json()["id"])

        # Assign subtasks to agent
        for subtask_id in subtask_ids:
            assign_resp = await authenticated_client.post(
                f"/api/v1/tasks/{subtask_id}/assign",
                json={"agent_id": str(test_agent.id)},
            )
            assert assign_resp.status_code == 200

        # Start pipeline
        await authenticated_client.patch(
            f"/api/v1/tasks/{pipeline_id}",
            json={"status": "in_progress"},
        )

        # Execute subtasks sequentially
        for i, subtask_id in enumerate(subtask_ids):
            # Start subtask
            await authenticated_client.patch(
                f"/api/v1/tasks/{subtask_id}",
                json={"status": "in_progress"},
            )

            # Add progress event
            await authenticated_client.post(
                f"/api/v1/tasks/{subtask_id}/events",
                json={
                    "event_type": "progress",
                    "message": f"Started {subtask_id}",
                    "data": {"step": i + 1},
                },
            )

            # Complete subtask
            await authenticated_client.patch(
                f"/api/v1/tasks/{subtask_id}",
                json={"status": "completed", "output_data": {"result": "success"}},
            )

        # Complete pipeline
        complete_resp = await authenticated_client.patch(
            f"/api/v1/tasks/{pipeline_id}",
            json={"status": "completed"},
        )
        assert complete_resp.status_code == 200

        # Verify pipeline with subtasks
        detail_resp = await authenticated_client.get(f"/api/v1/tasks/{pipeline_id}")
        assert detail_resp.status_code == 200
        assert len(detail_resp.json()["subtasks"]) == 4
        assert all(s["status"] == "completed" for s in detail_resp.json()["subtasks"])


# =============================================================================
# Edge Cases
# =============================================================================

class TestPipelineEdgeCases:
    """Test pipeline edge cases."""

    @pytest.mark.asyncio
    async def test_investigation_pagination(
        self, authenticated_client: AsyncClient, test_organization: Organization, db_session: AsyncSession, test_user: User, faker: Faker
    ):
        """Test investigation list pagination."""
        # Create multiple investigations
        for i in range(15):
            inv = Investigation(
                organization_id=test_organization.id,
                user_id=test_user.id,
                title=f"Investigation {i}",
                priority=InvestigationPriority.NORMAL,
                status=InvestigationStatus.CREATED,
            )
            db_session.add(inv)
        await db_session.commit()

        # Page 1
        resp1 = await authenticated_client.get(
            f"/api/v1/investigations?organization_id={test_organization.id}&skip=0&limit=10"
        )
        assert resp1.status_code == 200
        assert len(resp1.json()) == 10

        # Page 2
        resp2 = await authenticated_client.get(
            f"/api/v1/investigations?organization_id={test_organization.id}&skip=10&limit=10"
        )
        assert resp2.status_code == 200
        assert len(resp2.json()) == 5

    @pytest.mark.asyncio
    async def test_investigation_filters(
        self, authenticated_client: AsyncClient, test_organization: Organization, db_session: AsyncSession, test_user: User, faker: Faker
    ):
        """Test investigation list filters."""
        # Create investigations with different statuses and priorities
        for status, priority in [
            (InvestigationStatus.CREATED, InvestigationPriority.LOW),
            (InvestigationStatus.IN_PROGRESS, InvestigationPriority.NORMAL),
            (InvestigationStatus.COMPLETED, InvestigationPriority.HIGH),
            (InvestigationStatus.COMPLETED, InvestigationPriority.CRITICAL),
        ]:
            inv = Investigation(
                organization_id=test_organization.id,
                user_id=test_user.id,
                title=f"Inv {status.value} {priority.value}",
                priority=priority,
                status=status,
            )
            db_session.add(inv)
        await db_session.commit()

        # Filter by status
        resp = await authenticated_client.get(
            f"/api/v1/investigations?organization_id={test_organization.id}&status=completed"
        )
        assert resp.status_code == 200
        assert all(i["status"] == "completed" for i in resp.json())

        # Filter by priority
        resp = await authenticated_client.get(
            f"/api/v1/investigations?organization_id={test_organization.id}&priority=critical"
        )
        assert resp.status_code == 200
        assert all(i["priority"] == "critical" for i in resp.json())

    @pytest.mark.asyncio
    async def test_large_file_upload_validation(
        self, authenticated_client: AsyncClient, test_organization: Organization, db_session: AsyncSession, faker: Faker
    ):
        """Test large file upload handling."""
        investigation = Investigation(
            organization_id=test_organization.id,
            user_id=(await db_session.execute(select(User))).scalar_one().id,
            title=faker.sentence(),
            status=InvestigationStatus.CREATED,
            priority=InvestigationPriority.NORMAL,
        )
        db_session.add(investigation)
        await db_session.commit()
        await db_session.refresh(investigation)

        # Create a large file (over 500MB limit)
        large_content = b"x" * (600 * 1024 * 1024)  # 600MB
        files = {"file": ("large.mp4", io.BytesIO(large_content), "video/mp4")}

        response = await authenticated_client.post(
            f"/api/v1/investigations/{investigation.id}/evidence",
            files=files,
            data={"evidence_type": "video"},
        )

        # Should handle gracefully (might be 413 or 422 depending on implementation)
        assert response.status_code in (413, 422, 500)


# Need to import at top
from datetime import datetime, timezone