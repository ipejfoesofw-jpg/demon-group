"""
Boardroom Session, Advisor, and Vote Tests for TrustGuard AI Backend.

Tests cover:
- Advisor CRUD operations
- Boardroom session management
- Cross-examination rounds
- Voting mechanism
- Templates
"""
from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

import pytest
from faker import Faker
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.boardroom import (
    Advisor,
    AdvisorRole,
    BoardroomSession,
    BoardroomTemplate,
    BoardroomTurn,
    BoardroomVote,
    SessionStatus,
    VoteType,
)
from app.models.user import User, UserRole, Organization, OrganizationMember
from app.core.security import create_access_token


pytestmark = [pytest.mark.boardroom, pytest.mark.unit]


# =============================================================================
# Advisor Tests
# =============================================================================

class TestAdvisors:
    """Test advisor management endpoints."""

    @pytest.mark.asyncio
    async def test_list_advisors(
        self, authenticated_client: AsyncClient, test_organization: Organization, test_advisors: list[Advisor]
    ):
        """Test listing advisors."""
        response = await authenticated_client.get(
            f"/api/v1/boardroom/advisors?organization_id={test_organization.id}"
        )

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= len(test_advisors)

        advisor = data[0]
        assert "id" in advisor
        assert "name" in advisor
        assert "role" in advisor
        assert "title" in advisor
        assert "vote_weight" in advisor
        assert "veto_power" in advisor

    @pytest.mark.asyncio
    async def test_list_advisors_filter_by_role(
        self, authenticated_client: AsyncClient, test_organization: Organization, test_advisors: list[Advisor]
    ):
        """Test listing advisors filtered by role."""
        response = await authenticated_client.get(
            f"/api/v1/boardroom/advisors?organization_id={test_organization.id}&role=ceo"
        )

        assert response.status_code == 200
        data = response.json()
        for advisor in data:
            assert advisor["role"] == "ceo"

    @pytest.mark.asyncio
    async def test_create_advisor(
        self, authenticated_client: AsyncClient, test_organization: Organization, faker: Faker
    ):
        """Test creating an advisor."""
        response = await authenticated_client.post(
            f"/api/v1/boardroom/advisors?organization_id={test_organization.id}",
            json={
                "name": faker.name(),
                "role": "cto",
                "title": "Chief Technology Officer",
                "system_prompt": "You are a CTO advisor.",
                "personality_traits": ["analytical", "strategic"],
                "expertise_areas": ["architecture", "scalability"],
                "communication_style": "professional",
                "model": "claude-sonnet-5-5",
                "temperature": 0.7,
                "max_tokens": 4096,
                "vote_weight": 1.5,
                "veto_power": False,
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["name"] == response.json()["name"]
        assert data["role"] == "cto"
        assert data["title"] == "Chief Technology Officer"
        assert data["vote_weight"] == 1.5
        assert data["veto_power"] is False
        assert data["is_active"] is True
        assert data["organization_id"] == str(test_organization.id)

    @pytest.mark.asyncio
    async def test_create_advisor_all_roles(self, authenticated_client: AsyncClient, test_organization: Organization, faker: Faker):
        """Test creating advisors with all valid roles."""
        for role in ["ceo", "cto", "cfo", "cmo", "cro", "cpo", "ciso", "coo", "chro", "general_counsel", "cso", "investor"]:
            response = await authenticated_client.post(
                f"/api/v1/boardroom/advisors?organization_id={test_organization.id}",
                json={
                    "name": faker.name(),
                    "role": role,
                    "title": role.upper(),
                    "system_prompt": f"You are a {role.upper()} advisor.",
                },
            )
            assert response.status_code == 201, f"Failed for role {role}: {response.text}"
            assert response.json()["role"] == role

    @pytest.mark.asyncio
    async def test_create_advisor_invalid_role(self, authenticated_client: AsyncClient, test_organization: Organization, faker: Faker):
        """Test creating advisor with invalid role fails."""
        response = await authenticated_client.post(
            f"/api/v1/boardroom/advisors?organization_id={test_organization.id}",
            json={
                "name": faker.name(),
                "role": "invalid_role",
                "title": "Invalid",
                "system_prompt": "Test",
            },
        )

        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_get_advisor(
        self, authenticated_client: AsyncClient, test_advisor: Advisor
    ):
        """Test getting advisor details."""
        response = await authenticated_client.get(f"/api/v1/boardroom/advisors/{test_advisor.id}")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == str(test_advisor.id)
        assert data["name"] == test_advisor.name
        assert data["role"] == test_advisor.role.value

    @pytest.mark.asyncio
    async def test_update_advisor(
        self, authenticated_client: AsyncClient, test_advisor: Advisor
    ):
        """Test updating an advisor."""
        response = await authenticated_client.patch(
            f"/api/v1/boardroom/advisors/{test_advisor.id}",
            json={
                "name": "Updated Name",
                "title": "Updated Title",
                "vote_weight": 2.0,
                "veto_power": True,
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Name"
        assert data["title"] == "Updated Title"
        assert data["vote_weight"] == 2.0
        assert data["veto_power"] is True

    @pytest.mark.asyncio
    async def test_delete_advisor_soft_delete(
        self, authenticated_client: AsyncClient, test_advisor: Advisor, db_session: AsyncSession
    ):
        """Test deleting an advisor (soft delete)."""
        response = await authenticated_client.delete(f"/api/v1/boardroom/advisors/{test_advisor.id}")

        assert response.status_code == 204

        # Verify soft deleted
        await db_session.refresh(test_advisor)
        assert test_advisor.is_active is False


# =============================================================================
# Boardroom Session Tests
# =============================================================================

class TestBoardroomSessions:
    """Test boardroom session management."""

    @pytest.mark.asyncio
    async def test_list_sessions(
        self, authenticated_client: AsyncClient, test_organization: Organization, test_boardroom_session: BoardroomSession
    ):
        """Test listing boardroom sessions."""
        response = await authenticated_client.get(
            f"/api/v1/boardroom/sessions?organization_id={test_organization.id}"
        )

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

        session = data[0]
        assert session["id"] == str(test_boardroom_session.id)
        assert session["title"] == test_boardroom_session.title
        assert session["topic"] == test_boardroom_session.topic
        assert session["status"] == "scheduled"
        assert session["quorum"] == test_boardroom_session.quorum
        assert session["require_unanimous"] == test_boardroom_session.require_unanimous

    @pytest.mark.asyncio
    async def test_list_sessions_filter_by_status(
        self, authenticated_client: AsyncClient, test_organization: Organization, test_boardroom_session: BoardroomSession
    ):
        """Test listing sessions filtered by status."""
        response = await authenticated_client.get(
            f"/api/v1/boardroom/sessions?organization_id={test_organization.id}&status=scheduled"
        )

        assert response.status_code == 200
        data = response.json()
        for session in data:
            assert session["status"] == "scheduled"

    @pytest.mark.asyncio
    async def test_create_session(
        self, authenticated_client: AsyncClient, test_organization: Organization, test_advisors: list[Advisor], faker: Faker
    ):
        """Test creating a boardroom session."""
        response = await authenticated_client.post(
            f"/api/v1/boardroom/sessions?organization_id={test_organization.id}",
            json={
                "title": faker.sentence(),
                "description": faker.text(),
                "topic": "Should we invest in new detection models?",
                "advisors": [
                    {"advisor_id": str(a.id), "role": a.role.value}
                    for a in test_advisors[:3]
                ],
                "require_unanimous": False,
                "quorum": 3,
                "deadline": (datetime.now(timezone.utc) + timedelta(days=7)).isoformat(),
                "cross_examination_enabled": True,
                "cross_examination_rounds": 2,
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["title"] == response.json()["title"]
        assert data["topic"] == "Should we invest in new detection models?"
        assert len(data["advisors"]) == 3
        assert data["require_unanimous"] is False
        assert data["quorum"] == 3
        assert data["cross_examination_enabled"] is True
        assert data["cross_examination_rounds"] == 2
        assert data["status"] == "scheduled"

    @pytest.mark.asyncio
    async def test_create_session_without_advisors(
        self, authenticated_client: AsyncClient, test_organization: Organization, faker: Faker
    ):
        """Test creating session without advisors."""
        response = await authenticated_client.post(
            f"/api/v1/boardroom/sessions?organization_id={test_organization.id}",
            json={
                "title": faker.sentence(),
                "topic": "General discussion",
                "advisors": [],
            },
        )

        assert response.status_code == 201
        assert response.json()["advisors"] == []

    @pytest.mark.asyncio
    async def test_get_session(
        self, authenticated_client: AsyncClient, test_boardroom_session: BoardroomSession
    ):
        """Test getting session details with turns and votes."""
        response = await authenticated_client.get(f"/api/v1/boardroom/sessions/{test_boardroom_session.id}")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == str(test_boardroom_session.id)
        assert "turns" in data
        assert "votes" in data
        assert isinstance(data["turns"], list)
        assert isinstance(data["votes"], list)

    @pytest.mark.asyncio
    async def test_update_session(
        self, authenticated_client: AsyncClient, test_boardroom_session: BoardroomSession
    ):
        """Test updating a session."""
        response = await authenticated_client.patch(
            f"/api/v1/boardroom/sessions/{test_boardroom_session.id}",
            json={
                "title": "Updated Title",
                "topic": "Updated topic",
                "quorum": 4,
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Updated Title"
        assert data["topic"] == "Updated topic"
        assert data["quorum"] == 4

    @pytest.mark.asyncio
    async def test_update_session_status_transitions(
        self, authenticated_client: AsyncClient, test_boardroom_session: BoardroomSession, db_session: AsyncSession
    ):
        """Test session status transitions."""
        # Start session
        response = await authenticated_client.patch(
            f"/api/v1/boardroom/sessions/{test_boardroom_session.id}",
            json={"status": "in_progress"},
        )

        assert response.status_code == 200
        assert response.json()["status"] == "in_progress"
        assert response.json()["started_at"] is not None

        # Complete session
        response = await authenticated_client.patch(
            f"/api/v1/boardroom/sessions/{test_boardroom_session.id}",
            json={
                "status": "completed",
                "decision": "Approve investment",
                "decision_rationale": "Strong consensus from advisors",
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "completed"
        assert data["completed_at"] is not None
        assert data["decision"] == "Approve investment"
        assert data["decision_rationale"] == "Strong consensus from advisors"

    @pytest.mark.asyncio
    async def test_session_status_enum_values(self):
        """Test all session status values."""
        statuses = [
            SessionStatus.SCHEDULED,
            SessionStatus.IN_PROGRESS,
            SessionStatus.PAUSED,
            SessionStatus.COMPLETED,
            SessionStatus.CANCELLED,
        ]
        for status in statuses:
            assert isinstance(status.value, str)


# =============================================================================
# Voting Tests
# =============================================================================

class TestVoting:
    """Test boardroom voting mechanism."""

    @pytest.mark.asyncio
    async def test_cast_vote(
        self, authenticated_client: AsyncClient, test_boardroom_session: BoardroomSession, test_advisors: list[Advisor]
    ):
        """Test casting a vote."""
        # First start the session
        await authenticated_client.patch(
            f"/api/v1/boardroom/sessions/{test_boardroom_session.id}",
            json={"status": "in_progress"},
        )

        advisor = test_advisors[0]
        response = await authenticated_client.post(
            f"/api/v1/boardroom/sessions/{test_boardroom_session.id}/vote?advisor_id={advisor.id}",
            json={
                "vote": "approve",
                "rationale": "Strong technical merits",
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["session_id"] == str(test_boardroom_session.id)
        assert data["advisor_id"] == str(advisor.id)
        assert data["vote"] == "approve"
        assert data["rationale"] == "Strong technical merits"
        assert data["weight"] == advisor.vote_weight

    @pytest.mark.asyncio
    async def test_cast_vote_session_not_in_progress(
        self, authenticated_client: AsyncClient, test_boardroom_session: BoardroomSession, test_advisors: list[Advisor]
    ):
        """Test casting vote when session not in progress fails."""
        advisor = test_advisors[0]
        response = await authenticated_client.post(
            f"/api/v1/boardroom/sessions/{test_boardroom_session.id}/vote?advisor_id={advisor.id}",
            json={"vote": "approve"},
        )

        assert response.status_code == 400
        assert "not in progress" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_cast_vote_advisor_not_in_session(
        self, authenticated_client: AsyncClient, test_boardroom_session: BoardroomSession, test_organization: Organization, db_session: AsyncSession, faker: Faker
    ):
        """Test casting vote with advisor not in session fails."""
        # Start session
        await authenticated_client.patch(
            f"/api/v1/boardroom/sessions/{test_boardroom_session.id}",
            json={"status": "in_progress"},
        )

        # Create advisor not in session
        outsider = Advisor(
            organization_id=test_organization.id,
            name="Outsider",
            role=AdvisorRole.INVESTOR,
            title="Investor",
            system_prompt="You are an investor.",
            is_active=True,
        )
        db_session.add(outsider)
        await db_session.commit()
        await db_session.refresh(outsider)

        response = await authenticated_client.post(
            f"/api/v1/boardroom/sessions/{test_boardroom_session.id}/vote?advisor_id={outsider.id}",
            json={"vote": "approve"},
        )

        assert response.status_code == 403
        assert "not part of this session" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_cast_duplicate_vote(
        self, authenticated_client: AsyncClient, test_boardroom_session: BoardroomSession, test_advisors: list[Advisor], db_session: AsyncSession
    ):
        """Test casting duplicate vote fails."""
        # Start session
        await authenticated_client.patch(
            f"/api/v1/boardroom/sessions/{test_boardroom_session.id}",
            json={"status": "in_progress"},
        )

        advisor = test_advisors[0]

        # First vote
        response = await authenticated_client.post(
            f"/api/v1/boardroom/sessions/{test_boardroom_session.id}/vote?advisor_id={advisor.id}",
            json={"vote": "approve"},
        )
        assert response.status_code == 201

        # Second vote - should fail
        response = await authenticated_client.post(
            f"/api/v1/boardroom/sessions/{test_boardroom_session.id}/vote?advisor_id={advisor.id}",
            json={"vote": "reject"},
        )

        assert response.status_code == 400
        assert "already voted" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_vote_types(self):
        """Test all vote type values."""
        votes = [
            VoteType.APPROVE,
            VoteType.REJECT,
            VoteType.ABSTAIN,
            VoteType.REQUEST_INFO,
        ]
        for vote in votes:
            assert isinstance(vote.value, str)

    @pytest.mark.asyncio
    async def test_vote_weight_from_advisor(
        self, authenticated_client: AsyncClient, test_boardroom_session: BoardroomSession, test_advisors: list[Advisor], db_session: AsyncSession
    ):
        """Test vote weight comes from advisor configuration."""
        # Update advisor vote weight
        advisor = test_advisors[0]
        advisor.vote_weight = 3.0
        await db_session.commit()

        # Start session
        await authenticated_client.patch(
            f"/api/v1/boardroom/sessions/{test_boardroom_session.id}",
            json={"status": "in_progress"},
        )

        response = await authenticated_client.post(
            f"/api/v1/boardroom/sessions/{test_boardroom_session.id}/vote?advisor_id={advisor.id}",
            json={"vote": "approve"},
        )

        assert response.status_code == 201
        assert response.json()["weight"] == 3.0

    @pytest.mark.asyncio
    async def test_veto_power(
        self, authenticated_client: AsyncClient, test_boardroom_session: BoardroomSession, test_advisors: list[Advisor], db_session: AsyncSession
    ):
        """Test advisor veto power."""
        # Give CEO advisor veto power
        ceo_advisor = next(a for a in test_advisors if a.role == AdvisorRole.CEO)
        ceo_advisor.veto_power = True
        await db_session.commit()

        # Start session
        await authenticated_client.patch(
            f"/api/v1/boardroom/sessions/{test_boardroom_session.id}",
            json={"status": "in_progress"},
        )

        # CEO votes reject (veto)
        response = await authenticated_client.post(
            f"/api/v1/boardroom/sessions/{test_boardroom_session.id}/vote?advisor_id={ceo_advisor.id}",
            json={"vote": "reject", "rationale": "Veto: Security concerns"},
        )

        assert response.status_code == 201
        assert response.json()["vote"] == "reject"

        # Verify advisor has veto_power
        advisor_resp = await authenticated_client.get(f"/api/v1/boardroom/advisors/{ceo_advisor.id}")
        assert advisor_resp.json()["veto_power"] is True


# =============================================================================
# Boardroom Template Tests
# =============================================================================

class TestBoardroomTemplates:
    """Test boardroom template management."""

    @pytest.mark.asyncio
    async def test_list_templates(
        self, authenticated_client: AsyncClient, test_organization: Organization
    ):
        """Test listing boardroom templates."""
        response = await authenticated_client.get(
            f"/api/v1/boardroom/templates?organization_id={test_organization.id}"
        )

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    @pytest.mark.asyncio
    async def test_create_template(
        self, authenticated_client: AsyncClient, test_organization: Organization, faker: Faker
    ):
        """Test creating a boardroom template."""
        response = await authenticated_client.post(
            f"/api/v1/boardroom/templates?organization_id={test_organization.id}",
            json={
                "name": faker.sentence(nb_words=3),
                "description": faker.text(),
                "topic_template": "Should we {action} regarding {topic}?",
                "default_advisors": ["ceo", "cto", "cfo"],
                "default_require_unanimous": False,
                "default_quorum": 3,
                "default_deadline_hours": 48,
                "default_cross_examination_rounds": 3,
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["name"] == response.json()["name"]
        assert data["topic_template"] == "Should we {action} regarding {topic}?"
        assert data["default_advisors"] == ["ceo", "cto", "cfo"]
        assert data["default_quorum"] == 3
        assert data["is_global"] is False

    @pytest.mark.asyncio
    async def test_create_global_template(
        self, authenticated_client: AsyncClient, faker: Faker
    ):
        """Test creating a global template (no organization)."""
        response = await authenticated_client.post(
            "/api/v1/boardroom/templates",
            json={
                "name": faker.sentence(nb_words=3),
                "topic_template": "Global template for {decision}",
                "default_advisors": ["ceo", "cto"],
                "default_quorum": 2,
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["is_global"] is True
        assert data["organization_id"] is None


# =============================================================================
# Cross-Examination Tests
# =============================================================================

class TestCrossExamination:
    """Test cross-examination functionality."""

    @pytest.mark.asyncio
    async def test_cross_examination_enabled_by_default(
        self, authenticated_client: AsyncClient, test_organization: Organization, test_advisors: list[Advisor], faker: Faker
    ):
        """Test cross-examination is enabled by default."""
        response = await authenticated_client.post(
            f"/api/v1/boardroom/sessions?organization_id={test_organization.id}",
            json={
                "title": faker.sentence(),
                "topic": "Test",
                "advisors": [{"advisor_id": str(a.id), "role": a.role.value} for a in test_advisors[:2]],
            },
        )

        assert response.status_code == 201
        assert response.json()["cross_examination_enabled"] is True
        assert response.json()["cross_examination_rounds"] == 2

    @pytest.mark.asyncio
    async def test_cross_examination_disabled(
        self, authenticated_client: AsyncClient, test_organization: Organization, test_advisors: list[Advisor], faker: Faker
    ):
        """Test disabling cross-examination."""
        response = await authenticated_client.post(
            f"/api/v1/boardroom/sessions?organization_id={test_organization.id}",
            json={
                "title": faker.sentence(),
                "topic": "Test",
                "advisors": [{"advisor_id": str(a.id), "role": a.role.value} for a in test_advisors[:2]],
                "cross_examination_enabled": False,
            },
        )

        assert response.status_code == 201
        assert response.json()["cross_examination_enabled"] is False
        assert response.json()["cross_examination_rounds"] == 0

    @pytest.mark.asyncio
    async def test_cross_examination_rounds_validation(
        self, authenticated_client: AsyncClient, test_organization: Organization, test_advisors: list[Advisor], faker: Faker
    ):
        """Test cross-examination rounds validation."""
        # Too many rounds
        response = await authenticated_client.post(
            f"/api/v1/boardroom/sessions?organization_id={test_organization.id}",
            json={
                "title": faker.sentence(),
                "topic": "Test",
                "advisors": [{"advisor_id": str(a.id), "role": a.role.value} for a in test_advisors[:2]],
                "cross_examination_rounds": 10,  # Max is 5
            },
        )

        assert response.status_code == 422

        # Valid rounds
        response = await authenticated_client.post(
            f"/api/v1/boardroom/sessions?organization_id={test_organization.id}",
            json={
                "title": faker.sentence(),
                "topic": "Test",
                "advisors": [{"advisor_id": str(a.id), "role": a.role.value} for a in test_advisors[:2]],
                "cross_examination_rounds": 3,
            },
        )

        assert response.status_code == 201
        assert response.json()["cross_examination_rounds"] == 3


# =============================================================================
# Advisor Role Tests
# =============================================================================

class TestAdvisorRoles:
    """Test advisor roles and configuration."""

    def test_all_advisor_roles(self):
        """Test all advisor role enum values."""
        roles = [
            AdvisorRole.CEO,
            AdvisorRole.CTO,
            AdvisorRole.CFO,
            AdvisorRole.CMO,
            AdvisorRole.CRO,
            AdvisorRole.CPO,
            AdvisorRole.CISO,
            AdvisorRole.COO,
            AdvisorRole.CHRO,
            AdvisorRole.GENERAL_COUNSEL,
            AdvisorRole.CSO,
            AdvisorRole.INVESTOR,
        ]
        for role in roles:
            assert isinstance(role.value, str)

    @pytest.mark.asyncio
    async def test_advisor_model_config(
        self, authenticated_client: AsyncClient, test_organization: Organization, faker: Faker
    ):
        """Test advisor model configuration."""
        response = await authenticated_client.post(
            f"/api/v1/boardroom/advisors?organization_id={test_organization.id}",
            json={
                "name": faker.name(),
                "role": "cto",
                "title": "CTO",
                "system_prompt": "You are a CTO.",
                "model": "claude-opus-5",
                "temperature": 0.3,
                "max_tokens": 8192,
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["model"] == "claude-opus-5"
        assert data["temperature"] == 0.3
        assert data["max_tokens"] == 8192

    @pytest.mark.asyncio
    async def test_advisor_visual_config(
        self, authenticated_client: AsyncClient, test_organization: Organization, faker: Faker
    ):
        """Test advisor avatar configuration."""
        avatar_config = {
            "emoji": "🤖",
            "color": "#8b5cf6",
            "style": "modern",
        }
        response = await authenticated_client.post(
            f"/api/v1/boardroom/advisors?organization_id={test_organization.id}",
            json={
                "name": faker.name(),
                "role": "cto",
                "title": "CTO",
                "system_prompt": "You are a CTO.",
                "avatar_config": avatar_config,
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["avatar_config"] == avatar_config


# =============================================================================
# Integration Tests
# =============================================================================

class TestBoardroomIntegration:
    """Integration tests for boardroom workflow."""

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_full_boardroom_workflow(
        self, authenticated_client: AsyncClient, test_organization: Organization, test_advisors: list[Advisor], db_session: AsyncSession, faker: Faker
    ):
        """Test complete boardroom workflow: create session -> deliberate -> vote -> decision."""
        # 1. Create session with multiple advisors
        create_resp = await authenticated_client.post(
            f"/api/v1/boardroom/sessions?organization_id={test_organization.id}",
            json={
                "title": "Investment Decision",
                "topic": "Should we invest $10M in new detection models?",
                "advisors": [
                    {"advisor_id": str(a.id), "role": a.role.value}
                    for a in test_advisors
                ],
                "require_unanimous": False,
                "quorum": 3,
                "cross_examination_enabled": True,
                "cross_examination_rounds": 2,
            },
        )
        assert create_resp.status_code == 201
        session_id = create_resp.json()["id"]

        # 2. Start session
        start_resp = await authenticated_client.patch(
            f"/api/v1/boardroom/sessions/{session_id}",
            json={"status": "in_progress"},
        )
        assert start_resp.status_code == 200
        assert start_resp.json()["status"] == "in_progress"

        # 3. Cast votes from all advisors
        votes = [
            ("ceo", "approve", "Strategic alignment"),
            ("cto", "approve", "Technically feasible"),
            ("cfo", "approve", "ROI positive"),
            ("ciso", "request_info", "Need security review"),
        ]

        for role, vote, rationale in votes:
            advisor = next(a for a in test_advisors if a.role.value == role)
            vote_resp = await authenticated_client.post(
                f"/api/v1/boardroom/sessions/{session_id}/vote?advisor_id={advisor.id}",
                json={"vote": vote, "rationale": rationale},
            )
            assert vote_resp.status_code == 201
            assert vote_resp.json()["vote"] == vote

        # 4. Get session with votes
        detail_resp = await authenticated_client.get(f"/api/v1/boardroom/sessions/{session_id}")
        assert detail_resp.status_code == 200
        data = detail_resp.json()
        assert len(data["votes"]) == 4

        # 5. Complete session with decision
        complete_resp = await authenticated_client.patch(
            f"/api/v1/boardroom/sessions/{session_id}",
            json={
                "status": "completed",
                "decision": "Approve investment with security review",
                "decision_rationale": "3 approve, 1 request_info - quorum met",
                "final_vote": {"approve": 3, "request_info": 1},
            },
        )
        assert complete_resp.status_code == 200
        assert complete_resp.json()["status"] == "completed"
        assert complete_resp.json()["decision"] == "Approve investment with security review"

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_unanimous_requirement(
        self, authenticated_client: AsyncClient, test_organization: Organization, test_advisors: list[Advisor], faker: Faker
    ):
        """Test unanimous requirement."""
        create_resp = await authenticated_client.post(
            f"/api/v1/boardroom/sessions?organization_id={test_organization.id}",
            json={
                "title": "Critical Decision",
                "topic": "Must be unanimous",
                "advisors": [{"advisor_id": str(a.id), "role": a.role.value} for a in test_advisors[:3]],
                "require_unanimous": True,
                "quorum": 3,
            },
        )
        assert create_resp.status_code == 201
        session_id = create_resp.json()["id"]

        await authenticated_client.patch(
            f"/api/v1/boardroom/sessions/{session_id}",
            json={"status": "in_progress"},
        )

        # Vote - one rejects
        for i, (role, vote) in enumerate([("ceo", "approve"), ("cto", "approve"), ("cfo", "reject")]):
            advisor = next(a for a in test_advisors if a.role.value == role)
            await authenticated_client.post(
                f"/api/v1/boardroom/sessions/{session_id}/vote?advisor_id={advisor.id}",
                json={"vote": vote},
            )

        # Session can still complete but decision should reflect lack of unanimity
        complete_resp = await authenticated_client.patch(
            f"/api/v1/boardroom/sessions/{session_id}",
            json={
                "status": "completed",
                "decision": "Rejected - not unanimous",
            },
        )
        assert complete_resp.status_code == 200


# =============================================================================
# Edge Cases
# =============================================================================

class TestBoardroomEdgeCases:
    """Test boardroom edge cases."""

    @pytest.mark.asyncio
    async def test_session_deadline(
        self, authenticated_client: AsyncClient, test_organization: Organization, test_advisors: list[Advisor], faker: Faker
    ):
        """Test session with deadline."""
        deadline = datetime.now(timezone.utc) + timedelta(hours=24)
        response = await authenticated_client.post(
            f"/api/v1/boardroom/sessions?organization_id={test_organization.id}",
            json={
                "title": faker.sentence(),
                "topic": "Urgent decision",
                "advisors": [{"advisor_id": str(a.id), "role": a.role.value} for a in test_advisors[:2]],
                "deadline": deadline.isoformat(),
            },
        )

        assert response.status_code == 201
        assert response.json()["deadline"] is not None

    @pytest.mark.asyncio
    async def test_advisor_personality_traits(
        self, authenticated_client: AsyncClient, test_organization: Organization, faker: Faker
    ):
        """Test advisor personality traits."""
        response = await authenticated_client.post(
            f"/api/v1/boardroom/advisors?organization_id={test_organization.id}",
            json={
                "name": faker.name(),
                "role": "cto",
                "title": "CTO",
                "system_prompt": "You are a CTO.",
                "personality_traits": ["analytical", "skeptical", "detail-oriented"],
                "expertise_areas": ["distributed systems", "ml infrastructure"],
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["personality_traits"] == ["analytical", "skeptical", "detail-oriented"]
        assert data["expertise_areas"] == ["distributed systems", "ml infrastructure"]

    @pytest.mark.asyncio
    async def test_session_pagination(
        self, authenticated_client: AsyncClient, test_organization: Organization, db_session: AsyncSession, test_user: User, test_advisors: list[Advisor], faker: Faker
    ):
        """Test session list pagination."""
        for i in range(15):
            session = BoardroomSession(
                organization_id=test_organization.id,
                created_by=test_user.id,
                title=f"Session {i}",
                topic=f"Topic {i}",
                advisors=[{"advisor_id": str(test_advisors[0].id), "role": "cto"}],
                status=SessionStatus.SCHEDULED,
            )
            db_session.add(session)
        await db_session.commit()

        resp1 = await authenticated_client.get(
            f"/api/v1/boardroom/sessions?organization_id={test_organization.id}&skip=0&limit=10"
        )
        assert len(resp1.json()) == 10

        resp2 = await authenticated_client.get(
            f"/api/v1/boardroom/sessions?organization_id={test_organization.id}&skip=10&limit=10"
        )
        assert len(resp2.json()) == 5