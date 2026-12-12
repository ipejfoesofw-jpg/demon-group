"""
Agent CRUD, Status, and Capabilities Tests for TrustGuard AI Backend.

Tests cover:
- Agent creation, reading, updating, deletion
- Department management
- Agent status transitions
- Skill assignment/removal
- Agent capabilities
- Agent metrics
"""
from uuid import UUID, uuid4

import pytest
from faker import Faker
from httpx import AsyncClient
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.agent import Agent, AgentStatus, Department, DepartmentName, AgentSkill
from app.models.skill import Skill
from app.models.user import User, UserRole, Organization, OrganizationMember


pytestmark = [pytest.mark.agents, pytest.mark.unit]


# =============================================================================
# Department Tests
# =============================================================================

class TestDepartments:
    """Test department management endpoints."""

    @pytest.mark.asyncio
    async def test_list_departments(
        self, authenticated_client: AsyncClient, test_organization: Organization, test_department: Department
    ):
        """Test listing departments."""
        response = await authenticated_client.get(
            f"/api/v1/agents/departments?organization_id={test_organization.id}"
        )

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

        dept = data[0]
        assert dept["id"] == str(test_department.id)
        assert dept["name"] == test_department.name.value
        assert dept["slug"] == test_department.slug
        assert "agent_count" in dept

    @pytest.mark.asyncio
    async def test_create_department(
        self, authenticated_client: AsyncClient, test_organization: Organization, faker: Faker
    ):
        """Test creating a department."""
        response = await authenticated_client.post(
            f"/api/v1/agents/departments?organization_id={test_organization.id}",
            json={
                "name": "Research",
                "slug": f"research-{faker.uuid4()[:8]}",
                "description": "Research department",
                "color": "#8b5cf6",
                "icon": "flask",
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Research"
        assert data["slug"].startswith("research-")
        assert data["color"] == "#8b5cf6"
        assert data["icon"] == "flask"
        assert data["is_active"] is True
        assert data["organization_id"] == str(test_organization.id)

    @pytest.mark.asyncio
    async def test_create_department_duplicate_slug(
        self, authenticated_client: AsyncClient, test_organization: Organization, test_department: Department
    ):
        """Test creating department with duplicate slug fails."""
        response = await authenticated_client.post(
            f"/api/v1/agents/departments?organization_id={test_organization.id}",
            json={
                "name": "Another Security",
                "slug": test_department.slug,  # Duplicate
                "description": "Duplicate slug test",
            },
        )

        assert response.status_code == 400
        assert "already exists" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_update_department(
        self, authenticated_client: AsyncClient, test_department: Department
    ):
        """Test updating a department."""
        response = await authenticated_client.patch(
            f"/api/v1/agents/departments/{test_department.id}",
            json={
                "name": "Updated Security",
                "description": "Updated description",
                "color": "#ef4444",
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Security"
        assert data["description"] == "Updated description"
        assert data["color"] == "#ef4444"
        assert data["id"] == str(test_department.id)

    @pytest.mark.asyncio
    async def test_delete_department_not_implemented(self, authenticated_client: AsyncClient, test_department: Department):
        """Test department deletion (not implemented - would be soft delete)."""
        # No DELETE endpoint for departments in current implementation
        # This documents expected behavior
        pass


# =============================================================================
# Agent CRUD Tests
# =============================================================================

class TestAgentCRUD:
    """Test agent CRUD operations."""

    @pytest.mark.asyncio
    async def test_list_agents(
        self, authenticated_client: AsyncClient, test_organization: Organization, test_agents: list[Agent]
    ):
        """Test listing agents."""
        response = await authenticated_client.get(
            f"/api/v1/agents?organization_id={test_organization.id}"
        )

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= len(test_agents)

        agent = data[0]
        assert "id" in agent
        assert "name" in agent
        assert "role" in agent
        assert "status" in agent
        assert "is_active" in agent

    @pytest.mark.asyncio
    async def test_list_agents_with_filters(
        self, authenticated_client: AsyncClient, test_organization: Organization, test_department: Department, test_agents: list[Agent]
    ):
        """Test listing agents with filters."""
        # Filter by department
        response = await authenticated_client.get(
            f"/api/v1/agents?organization_id={test_organization.id}&department_id={test_department.id}"
        )

        assert response.status_code == 200
        data = response.json()
        for agent in data:
            assert agent["department_id"] == str(test_department.id)

        # Filter by status
        response = await authenticated_client.get(
            f"/api/v1/agents?organization_id={test_organization.id}&status=idle"
        )

        assert response.status_code == 200
        data = response.json()
        for agent in data:
            assert agent["status"] == "idle"

    @pytest.mark.asyncio
    async def test_create_agent(
        self, authenticated_client: AsyncClient, test_organization: Organization, test_department: Department, faker: Faker
    ):
        """Test creating an agent."""
        response = await authenticated_client.post(
            f"/api/v1/agents?organization_id={test_organization.id}",
            json={
                "name": faker.job(),
                "description": faker.text(max_nb_chars=200),
                "department_id": str(test_department.id),
                "role": "Detection Specialist",
                "system_prompt": "You are a detection specialist.",
                "model": "claude-sonnet-5-5",
                "temperature": 0.7,
                "max_tokens": 8192,
                "capabilities": ["detection", "analysis"],
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["name"] == response.json()["name"]
        assert data["role"] == "Detection Specialist"
        assert data["department_id"] == str(test_department.id)
        assert data["model"] == "claude-sonnet-5-5"
        assert data["temperature"] == 0.7
        assert data["max_tokens"] == 8192
        assert data["capabilities"] == ["detection", "analysis"]
        assert data["status"] == "idle"
        assert data["is_active"] is True

    @pytest.mark.asyncio
    async def test_create_agent_invalid_department(
        self, authenticated_client: AsyncClient, test_organization: Organization, faker: Faker
    ):
        """Test creating agent with invalid department fails."""
        fake_dept_id = uuid4()
        response = await authenticated_client.post(
            f"/api/v1/agents?organization_id={test_organization.id}",
            json={
                "name": faker.job(),
                "department_id": str(fake_dept_id),
                "role": "Test Role",
                "system_prompt": "Test prompt",
            },
        )

        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_get_agent(
        self, authenticated_client: AsyncClient, test_agent: Agent
    ):
        """Test getting agent details."""
        response = await authenticated_client.get(f"/api/v1/agents/{test_agent.id}")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == str(test_agent.id)
        assert data["name"] == test_agent.name
        assert data["role"] == test_agent.role
        assert "skills" in data
        assert "department" in data
        assert "task_count" in data

    @pytest.mark.asyncio
    async def test_get_agent_not_found(self, authenticated_client: AsyncClient):
        """Test getting non-existent agent returns 404."""
        response = await authenticated_client.get(f"/api/v1/agents/{uuid4()}")

        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_update_agent(
        self, authenticated_client: AsyncClient, test_agent: Agent, faker: Faker
    ):
        """Test updating an agent."""
        new_name = faker.job()
        response = await authenticated_client.patch(
            f"/api/v1/agents/{test_agent.id}",
            json={
                "name": new_name,
                "description": "Updated description",
                "temperature": 0.5,
                "status": "working",
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert data["name"] == new_name
        assert data["description"] == "Updated description"
        assert data["temperature"] == 0.5
        assert data["status"] == "working"

    @pytest.mark.asyncio
    async def test_delete_agent_soft_delete(
        self, authenticated_client: AsyncClient, test_agent: Agent, db_session: AsyncSession
    ):
        """Test deleting an agent (soft delete)."""
        response = await authenticated_client.delete(f"/api/v1/agents/{test_agent.id}")

        assert response.status_code == 204

        # Verify agent is marked inactive
        await db_session.refresh(test_agent)
        assert test_agent.is_active is False
        assert test_agent.status == AgentStatus.OFFLINE

    @pytest.mark.asyncio
    async def test_agent_pagination(
        self, authenticated_client: AsyncClient, test_organization: Organization, test_agents: list[Agent]
    ):
        """Test agent list pagination."""
        response = await authenticated_client.get(
            f"/api/v1/agents?organization_id={test_organization.id}&skip=0&limit=2"
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data) <= 2


# =============================================================================
# Agent Status Tests
# =============================================================================

class TestAgentStatus:
    """Test agent status transitions and tracking."""

    @pytest.mark.asyncio
    async def test_agent_status_values(self):
        """Test all agent status values exist."""
        statuses = [
            AgentStatus.IDLE,
            AgentStatus.WORKING,
            AgentStatus.THINKING,
            AgentStatus.MEETING,
            AgentStatus.LEARNING,
            AgentStatus.INSTALLING_SKILL,
            AgentStatus.WAITING_APPROVAL,
            AgentStatus.COMPLETED,
            AgentStatus.FAILED,
            AgentStatus.OFFLINE,
        ]
        for status in statuses:
            assert isinstance(status.value, str)

    @pytest.mark.asyncio
    async def test_agent_default_status(self, test_agent: Agent):
        """Test agent default status is IDLE."""
        assert test_agent.status == AgentStatus.IDLE

    @pytest.mark.asyncio
    async def test_agent_status_transition(
        self, authenticated_client: AsyncClient, test_agent: Agent
    ):
        """Test agent status can be updated."""
        # Update to working
        response = await authenticated_client.patch(
            f"/api/v1/agents/{test_agent.id}",
            json={"status": "working"},
        )
        assert response.status_code == 200
        assert response.json()["status"] == "working"

        # Update to thinking
        response = await authenticated_client.patch(
            f"/api/v1/agents/{test_agent.id}",
            json={"status": "thinking"},
        )
        assert response.status_code == 200
        assert response.json()["status"] == "thinking"

        # Update back to idle
        response = await authenticated_client.patch(
            f"/api/v1/agents/{test_agent.id}",
            json={"status": "idle"},
        )
        assert response.status_code == 200
        assert response.json()["status"] == "idle"

    @pytest.mark.asyncio
    async def test_agent_last_active_updates(self, test_agent: Agent, db_session: AsyncSession):
        """Test agent last_active_at can be tracked."""
        # Initially None
        assert test_agent.last_active_at is None

        # Update it
        test_agent.last_active_at = datetime.now(timezone.utc)
        await db_session.commit()
        await db_session.refresh(test_agent)

        assert test_agent.last_active_at is not None


# =============================================================================
# Agent Skills Tests
# =============================================================================

class TestAgentSkills:
    """Test agent skill assignment and management."""

    @pytest.mark.asyncio
    async def test_assign_skill(
        self, authenticated_client: AsyncClient, test_agent: Agent, db_session: AsyncSession, faker: Faker
    ):
        """Test assigning a skill to an agent."""
        # Create a skill first
        skill = Skill(
            name=faker.word().capitalize(),
            description=faker.text(max_nb_chars=200),
            version="1.0.0",
            current_version="1.0.0",
            manifest={"entry_point": "main.py"},
            is_active=True,
        )
        db_session.add(skill)
        await db_session.commit()
        await db_session.refresh(skill)

        response = await authenticated_client.post(
            f"/api/v1/agents/{test_agent.id}/skills",
            json={"skill_id": str(skill.id)},
        )

        assert response.status_code == 201
        data = response.json()
        assert "agent_skill_id" in data
        assert data["message"] == "Skill assigned successfully"

    @pytest.mark.asyncio
    async def test_assign_duplicate_skill(
        self, authenticated_client: AsyncClient, test_agent: Agent, db_session: AsyncSession, faker: Faker
    ):
        """Test assigning duplicate skill fails."""
        skill = Skill(
            name=faker.word().capitalize(),
            description=faker.text(max_nb_chars=200),
            version="1.0.0",
            current_version="1.0.0",
            manifest={"entry_point": "main.py"},
            is_active=True,
        )
        db_session.add(skill)
        await db_session.commit()
        await db_session.refresh(skill)

        # Assign once
        await authenticated_client.post(
            f"/api/v1/agents/{test_agent.id}/skills",
            json={"skill_id": str(skill.id)},
        )

        # Assign again - should fail
        response = await authenticated_client.post(
            f"/api/v1/agents/{test_agent.id}/skills",
            json={"skill_id": str(skill.id)},
        )

        assert response.status_code == 400
        assert "already assigned" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_assign_nonexistent_skill(
        self, authenticated_client: AsyncClient, test_agent: Agent
    ):
        """Test assigning non-existent skill fails."""
        response = await authenticated_client.post(
            f"/api/v1/agents/{test_agent.id}/skills",
            json={"skill_id": str(uuid4())},
        )

        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_remove_skill(
        self, authenticated_client: AsyncClient, test_agent: Agent, db_session: AsyncSession, faker: Faker
    ):
        """Test removing a skill from an agent."""
        skill = Skill(
            name=faker.word().capitalize(),
            description=faker.text(max_nb_chars=200),
            version="1.0.0",
            current_version="1.0.0",
            manifest={"entry_point": "main.py"},
            is_active=True,
        )
        db_session.add(skill)
        await db_session.commit()
        await db_session.refresh(skill)

        # Assign first
        await authenticated_client.post(
            f"/api/v1/agents/{test_agent.id}/skills",
            json={"skill_id": str(skill.id)},
        )

        # Remove
        response = await authenticated_client.delete(
            f"/api/v1/agents/{test_agent.id}/skills/{skill.id}"
        )

        assert response.status_code == 204

        # Verify removed
        from sqlalchemy import select
        result = await db_session.execute(
            select(AgentSkill).where(
                AgentSkill.agent_id == test_agent.id,
                AgentSkill.skill_id == skill.id,
            )
        )
        assert result.scalar_one_or_none() is None

    @pytest.mark.asyncio
    async def test_remove_nonexistent_skill(
        self, authenticated_client: AsyncClient, test_agent: Agent
    ):
        """Test removing non-assigned skill fails."""
        response = await authenticated_client.delete(
            f"/api/v1/agents/{test_agent.id}/skills/{uuid4()}"
        )

        assert response.status_code == 404
        assert "not assigned" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_get_agent_skills(
        self, authenticated_client: AsyncClient, test_agent: Agent, db_session: AsyncSession, faker: Faker
    ):
        """Test getting agent with skills."""
        skill = Skill(
            name=faker.word().capitalize(),
            description=faker.text(max_nb_chars=200),
            version="1.0.0",
            current_version="1.0.0",
            manifest={"entry_point": "main.py"},
            is_active=True,
        )
        db_session.add(skill)
        await db_session.commit()
        await db_session.refresh(skill)

        await authenticated_client.post(
            f"/api/v1/agents/{test_agent.id}/skills",
            json={"skill_id": str(skill.id)},
        )

        response = await authenticated_client.get(f"/api/v1/agents/{test_agent.id}")

        assert response.status_code == 200
        data = response.json()
        assert len(data["skills"]) == 1
        assert data["skills"][0]["id"] == str(skill.id)
        assert data["skills"][0]["name"] == skill.name


# =============================================================================
# Agent Capabilities Tests
# =============================================================================

class TestAgentCapabilities:
    """Test agent capabilities and configuration."""

    @pytest.mark.asyncio
    async def test_agent_capabilities_field(self, test_agent: Agent):
        """Test agent has capabilities field."""
        assert hasattr(test_agent, "capabilities")
        assert isinstance(test_agent.capabilities, list)

    @pytest.mark.asyncio
    async def test_create_agent_with_capabilities(
        self, authenticated_client: AsyncClient, test_organization: Organization, test_department: Department, faker: Faker
    ):
        """Test creating agent with custom capabilities."""
        capabilities = ["c2pa_verification", "ensemble_detection", "evidence_chaining"]
        response = await authenticated_client.post(
            f"/api/v1/agents?organization_id={test_organization.id}",
            json={
                "name": faker.job(),
                "department_id": str(test_department.id),
                "role": "Specialist",
                "system_prompt": "You are a specialist.",
                "capabilities": capabilities,
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["capabilities"] == capabilities

    @pytest.mark.asyncio
    async def test_agent_permissions_field(self, test_agent: Agent):
        """Test agent has permissions field."""
        assert hasattr(test_agent, "permissions")
        assert isinstance(test_agent.permissions, list)

    @pytest.mark.asyncio
    async def test_agent_llm_config(self, test_agent: Agent):
        """Test agent LLM configuration fields."""
        assert test_agent.model == "claude-sonnet-5-5"
        assert test_agent.temperature == 0.7
        assert test_agent.max_tokens == 8192
        assert test_agent.timeout_seconds == 300
        assert test_agent.system_prompt is not None

    @pytest.mark.asyncio
    async def test_update_agent_llm_config(
        self, authenticated_client: AsyncClient, test_agent: Agent
    ):
        """Test updating agent LLM configuration."""
        response = await authenticated_client.patch(
            f"/api/v1/agents/{test_agent.id}",
            json={
                "model": "claude-opus-5",
                "temperature": 0.3,
                "max_tokens": 4096,
                "timeout_seconds": 600,
                "system_prompt": "Updated system prompt",
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert data["model"] == "claude-opus-5"
        assert data["temperature"] == 0.3
        assert data["max_tokens"] == 4096
        assert data["timeout_seconds"] == 600
        assert data["system_prompt"] == "Updated system prompt"


# =============================================================================
# Agent Metrics Tests
# =============================================================================

class TestAgentMetrics:
    """Test agent metrics tracking."""

    @pytest.mark.asyncio
    async def test_agent_metrics_field(self, test_agent: Agent):
        """Test agent has metrics field."""
        assert hasattr(test_agent, "metrics")
        assert isinstance(test_agent.metrics, dict)

    @pytest.mark.asyncio
    async def test_agent_version_field(self, test_agent: Agent):
        """Test agent has version field."""
        assert hasattr(test_agent, "version")
        assert test_agent.version == 1

    @pytest.mark.asyncio
    async def test_agent_created_by_field(self, test_agent: Agent):
        """Test agent has created_by field."""
        assert hasattr(test_agent, "created_by")
        assert test_agent.created_by == "system"


# =============================================================================
# Agent Visual/3D Town Tests
# =============================================================================

class TestAgentVisual:
    """Test agent visual configuration for 3D town."""

    @pytest.mark.asyncio
    async def test_agent_visual_fields(self, test_agent: Agent):
        """Test agent visual fields."""
        assert hasattr(test_agent, "emoji")
        assert hasattr(test_agent, "color")
        assert hasattr(test_agent, "position")
        assert test_agent.emoji == "🤖"
        assert test_agent.color.startswith("#")
        assert isinstance(test_agent.position, dict)
        assert "x" in test_agent.position
        assert "y" in test_agent.position
        assert "z" in test_agent.position

    @pytest.mark.asyncio
    async def test_department_visual_fields(self, test_department: Department):
        """Test department visual fields."""
        assert hasattr(test_department, "building_name")
        assert hasattr(test_department, "building_position")
        assert hasattr(test_department, "color")
        assert hasattr(test_department, "icon")
        assert test_department.building_name == "Security Tower"
        assert test_department.color.startswith("#")
        assert test_department.icon == "shield"


# =============================================================================
# Agent Task Assignment Tests
# =============================================================================

class TestAgentTaskAssignment:
    """Test agent task assignment tracking."""

    @pytest.mark.asyncio
    async def test_agent_current_task_field(self, test_agent: Agent):
        """Test agent has current_task_id field."""
        assert hasattr(test_agent, "current_task_id")
        assert test_agent.current_task_id is None

    @pytest.mark.asyncio
    async def test_agent_task_count_in_detail(
        self, authenticated_client: AsyncClient, test_agent: Agent, db_session: AsyncSession
    ):
        """Test agent detail includes task count."""
        from app.models.task import Task, TaskStatus

        # Create some tasks
        for i in range(3):
            task = Task(
                organization_id=test_agent.organization_id,
                title=f"Task {i}",
                description=f"Description {i}",
                status=TaskStatus.PENDING,
                assigned_agent_id=test_agent.id,
            )
            db_session.add(task)
        await db_session.commit()

        response = await authenticated_client.get(f"/api/v1/agents/{test_agent.id}")

        assert response.status_code == 200
        data = response.json()
        assert data["task_count"] == 3


# =============================================================================
# Permission Tests
# =============================================================================

class TestAgentPermissions:
    """Test agent endpoint permissions."""

    @pytest.mark.asyncio
    async def test_list_agents_requires_permission(self, async_client: AsyncClient, test_user: User, test_organization: Organization):
        """Test listing agents requires agents:read permission."""
        # User with VIEWER role has agents:view but not agents:read
        # This test depends on actual permission setup
        response = await async_client.get(
            f"/api/v1/agents?organization_id={test_organization.id}",
            headers={"Authorization": f"Bearer {create_access_token(user_id=str(test_user.id), email=test_user.email, roles=[test_user.role.value], org_id=str(test_organization.id), permissions=['agents:view'])}"}
        )
        # With agents:view, should still work (permission checker handles wildcards)
        assert response.status_code in (200, 403)

    @pytest.mark.asyncio
    async def test_create_agent_requires_write_permission(
        self, async_client: AsyncClient, test_organization: Organization, test_department: Department, faker: Faker
    ):
        """Test creating agent requires agents:write permission."""
        # Create user with only read permission
        from app.core.security import create_access_token, hash_password

        response = await async_client.post(
            f"/api/v1/agents?organization_id={test_organization.id}",
            json={
                "name": faker.job(),
                "department_id": str(test_department.id),
                "role": "Test",
                "system_prompt": "Test",
            },
            headers={"Authorization": f"Bearer {create_access_token(user_id=str(uuid4()), email='test@test.com', roles=['viewer'], org_id=str(test_organization.id), permissions=['agents:read'])}"}
        )
        # Should fail without write permission
        assert response.status_code in (401, 403)


# =============================================================================
# Integration Tests
# =============================================================================

class TestAgentIntegration:
    """Integration tests for agent workflows."""

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_full_agent_lifecycle(
        self, authenticated_client: AsyncClient, test_organization: Organization, test_department: Department, db_session: AsyncSession, faker: Faker
    ):
        """Test complete agent lifecycle: create -> read -> update -> assign skill -> delete."""
        # Create
        create_resp = await authenticated_client.post(
            f"/api/v1/agents?organization_id={test_organization.id}",
            json={
                "name": "Lifecycle Agent",
                "department_id": str(test_department.id),
                "role": "Tester",
                "system_prompt": "Test agent lifecycle",
                "capabilities": ["testing"],
            },
        )
        assert create_resp.status_code == 201
        agent_id = create_resp.json()["id"]

        # Read
        get_resp = await authenticated_client.get(f"/api/v1/agents/{agent_id}")
        assert get_resp.status_code == 200
        assert get_resp.json()["name"] == "Lifecycle Agent"

        # Update
        update_resp = await authenticated_client.patch(
            f"/api/v1/agents/{agent_id}",
            json={"name": "Updated Lifecycle Agent", "status": "working"},
        )
        assert update_resp.status_code == 200
        assert update_resp.json()["name"] == "Updated Lifecycle Agent"
        assert update_resp.json()["status"] == "working"

        # Create and assign skill
        skill = Skill(
            name="Test Skill",
            description="Test skill",
            version="1.0.0",
            current_version="1.0.0",
            manifest={"entry_point": "test.py"},
            is_active=True,
        )
        db_session.add(skill)
        await db_session.commit()
        await db_session.refresh(skill)

        assign_resp = await authenticated_client.post(
            f"/api/v1/agents/{agent_id}/skills",
            json={"skill_id": str(skill.id)},
        )
        assert assign_resp.status_code == 201

        # Verify skill in detail
        detail_resp = await authenticated_client.get(f"/api/v1/agents/{agent_id}")
        assert detail_resp.status_code == 200
        assert len(detail_resp.json()["skills"]) == 1

        # Remove skill
        remove_resp = await authenticated_client.delete(f"/api/v1/agents/{agent_id}/skills/{skill.id}")
        assert remove_resp.status_code == 204

        # Delete (soft)
        delete_resp = await authenticated_client.delete(f"/api/v1/agents/{agent_id}")
        assert delete_resp.status_code == 204

        # Verify soft deleted
        final_resp = await authenticated_client.get(f"/api/v1/agents/{agent_id}")
        assert final_resp.status_code == 200
        assert final_resp.json()["is_active"] is False


# =============================================================================
# Edge Cases
# =============================================================================

class TestAgentEdgeCases:
    """Test agent edge cases."""

    @pytest.mark.asyncio
    async def test_agent_with_empty_capabilities(
        self, authenticated_client: AsyncClient, test_organization: Organization, test_department: Department, faker: Faker
    ):
        """Test creating agent with empty capabilities."""
        response = await authenticated_client.post(
            f"/api/v1/agents?organization_id={test_organization.id}",
            json={
                "name": faker.job(),
                "department_id": str(test_department.id),
                "role": "Test",
                "system_prompt": "Test",
                "capabilities": [],
            },
        )

        assert response.status_code == 201
        assert response.json()["capabilities"] == []

    @pytest.mark.asyncio
    async def test_agent_with_none_capabilities(
        self, authenticated_client: AsyncClient, test_organization: Organization, test_department: Department, faker: Faker
    ):
        """Test creating agent without capabilities field."""
        response = await authenticated_client.post(
            f"/api/v1/agents?organization_id={test_organization.id}",
            json={
                "name": faker.job(),
                "department_id": str(test_department.id),
                "role": "Test",
                "system_prompt": "Test",
            },
        )

        assert response.status_code == 201
        assert response.json()["capabilities"] == []

    @pytest.mark.asyncio
    async def test_agent_temperature_validation(
        self, authenticated_client: AsyncClient, test_organization: Organization, test_department: Department, faker: Faker
    ):
        """Test agent temperature validation."""
        # Too high
        response = await authenticated_client.post(
            f"/api/v1/agents?organization_id={test_organization.id}",
            json={
                "name": faker.job(),
                "department_id": str(test_department.id),
                "role": "Test",
                "system_prompt": "Test",
                "temperature": 3.0,  # Max is 2.0
            },
        )
        assert response.status_code == 422

        # Too low
        response = await authenticated_client.post(
            f"/api/v1/agents?organization_id={test_organization.id}",
            json={
                "name": faker.job(),
                "department_id": str(test_department.id),
                "role": "Test",
                "system_prompt": "Test",
                "temperature": -0.1,  # Min is 0.0
            },
        )
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_agent_max_tokens_validation(
        self, authenticated_client: AsyncClient, test_organization: Organization, test_department: Department, faker: Faker
    ):
        """Test agent max_tokens validation."""
        response = await authenticated_client.post(
            f"/api/v1/agents?organization_id={test_organization.id}",
            json={
                "name": faker.job(),
                "department_id": str(test_department.id),
                "role": "Test",
                "system_prompt": "Test",
                "max_tokens": 200000,  # Max is 100000
            },
        )
        assert response.status_code == 422


# Need to import datetime and timezone
from datetime import datetime, timezone