"""
BoardroomAgent - Human-in-the-Loop Decision Support

Provides human-in-the-loop decision support for critical pipeline decisions:
- Escalation handling for uncertain results
- Boardroom session management
- Advisor consultation
- Vote collection and tallying
- Decision audit trail
"""

import asyncio
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Optional
from enum import Enum

from app.agents.base import BaseAgent, AgentConfig, Task
from app.agents.message_bus import MessagePriority
from app.agents.registry import AgentCapability
from app.agents.correlation import CorrelationContext
from app.core.logging import get_logger

logger = get_logger("agents.boardroom")


class SessionStatus(Enum):
    """Boardroom session status."""
    PENDING = "pending"
    ACTIVE = "active"
    VOTING = "voting"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class VoteType(Enum):
    """Vote types."""
    APPROVE = "approve"
    REJECT = "reject"
    ABSTAIN = "abstain"
    REQUEST_INFO = "request_info"


class AdvisorRole(Enum):
    """Advisor roles in boardroom."""
    CEO = "ceo"
    CTO = "cto"
    CISO = "ciso"
    CLO = "clo"
    CFO = "cfo"
    CAIO = "caio"
    EXTERNAL_EXPERT = "external_expert"


@dataclass
class BoardroomAdvisor:
    """Boardroom advisor."""
    advisor_id: str
    name: str
    role: AdvisorRole
    expertise: list[str]
    weight: float = 1.0


@dataclass
class BoardroomVote:
    """Vote from an advisor."""
    vote_id: str
    session_id: str
    advisor_id: str
    vote_type: VoteType
    rationale: str
    timestamp: datetime


@dataclass
class BoardroomSession:
    """Boardroom decision session."""
    session_id: str
    title: str
    description: str
    pipeline_id: str
    context: dict[str, Any]
    status: SessionStatus
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    advisors: list[BoardroomAdvisor] = field(default_factory=list)
    votes: list[BoardroomVote] = field(default_factory=list)
    decision: Optional[str] = None
    decision_rationale: Optional[str] = None


class BoardroomAgent(BaseAgent):
    """
    Boardroom Specialist Agent.

    Manages human-in-the-loop decision sessions for critical pipeline decisions.
    Coordinates advisors, collects votes, and produces audit trails.
    """

    def __init__(self, config: AgentConfig, message_bus, registry):
        super().__init__(config, message_bus, registry)
        self._sessions: dict[str, BoardroomSession] = {}
        self._advisors: dict[str, BoardroomAdvisor] = {}
        self._initialize_default_advisors()

    def get_capabilities(self) -> list[AgentCapability]:
        return [AgentCapability.BOARDROOM]

    def _initialize_default_advisors(self) -> None:
        """Initialize default boardroom advisors."""
        default_advisors = [
            BoardroomAdvisor("advisor-ceo", "Chief Executive Officer", AdvisorRole.CEO, ["strategy", "risk"], 1.5),
            BoardroomAdvisor("advisor-cto", "Chief Technology Officer", AdvisorRole.CTO, ["technology", "architecture"], 1.3),
            BoardroomAdvisor("advisor-ciso", "Chief Information Security Officer", AdvisorRole.CISO, ["security", "threats"], 1.4),
            BoardroomAdvisor("advisor-clo", "Chief Legal Officer", AdvisorRole.CLO, ["legal", "compliance"], 1.3),
            BoardroomAdvisor("advisor-cfo", "Chief Financial Officer", AdvisorRole.CFO, ["finance", "risk"], 1.2),
            BoardroomAdvisor("advisor-caio", "Chief AI Officer", AdvisorRole.CAIO, ["ai", "models", "ethics"], 1.4),
        ]

        for advisor in default_advisors:
            self._advisors[advisor.advisor_id] = advisor

    async def on_start(self) -> None:
        """Initialize boardroom agent."""
        logger.info("BoardroomAgent initialized", agent_id=self.agent_id, advisors=len(self._advisors))

    async def analyze(self, payload: dict[str, Any]) -> dict[str, Any]:
        """
        Create or manage boardroom session.

        Args:
            payload: Contains action, session_id, pipeline_id, context

        Returns:
            Session status or decision
        """
        action = payload.get("action", "create_session")

        if action == "create_session":
            return await self._create_session(payload)
        elif action == "start_session":
            return await self._start_session(payload.get("session_id"))
        elif action == "cast_vote":
            return await self._cast_vote(payload)
        elif action == "get_session":
            return await self._get_session(payload.get("session_id"))
        elif action == "list_sessions":
            return await self._list_sessions(payload.get("status"))
        else:
            raise ValueError(f"Unknown action: {action}")

    async def _create_session(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Create a new boardroom session."""
        pipeline_id = payload.get("pipeline_id")
        title = payload.get("title", f"Pipeline Decision: {pipeline_id}")
        description = payload.get("description", "Critical pipeline decision required")
        context = payload.get("context", {})
        advisor_ids = payload.get("advisor_ids", list(self._advisors.keys()))

        session_id = f"BRD-{pipeline_id[:8]}-{uuid.uuid4().hex[:8]}"

        advisors = [self._advisors[aid] for aid in advisor_ids if aid in self._advisors]

        session = BoardroomSession(
            session_id=session_id,
            title=title,
            description=description,
            pipeline_id=pipeline_id,
            context=context,
            status=SessionStatus.PENDING,
            created_at=datetime.utcnow(),
            advisors=advisors,
        )

        self._sessions[session_id] = session

        logger.info(
            "Boardroom session created",
            agent_id=self.agent_id,
            session_id=session_id,
            pipeline_id=pipeline_id,
            advisors=len(advisors),
        )

        return {
            "session_id": session_id,
            "title": title,
            "status": session.status.value,
            "advisors": [{"id": a.advisor_id, "name": a.name, "role": a.role.value} for a in advisors],
            "created_at": session.created_at.isoformat(),
        }

    async def _start_session(self, session_id: str) -> dict[str, Any]:
        """Start a boardroom session (begin voting)."""
        session = self._sessions.get(session_id)
        if not session:
            raise ValueError(f"Session not found: {session_id}")

        if session.status != SessionStatus.PENDING:
            raise ValueError(f"Session not in pending state: {session.status.value}")

        session.status = SessionStatus.ACTIVE
        session.started_at = datetime.utcnow()

        # Notify advisors (in production, send notifications)
        for advisor in session.advisors:
            logger.info("Advisor notified", session_id=session_id, advisor=advisor.advisor_id)

        return {
            "session_id": session_id,
            "status": session.status.value,
            "started_at": session.started_at.isoformat(),
        }

    async def _cast_vote(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Cast a vote in a session."""
        session_id = payload.get("session_id")
        advisor_id = payload.get("advisor_id")
        vote_type = VoteType(payload.get("vote_type"))
        rationale = payload.get("rationale", "")

        session = self._sessions.get(session_id)
        if not session:
            raise ValueError(f"Session not found: {session_id}")

        if session.status not in (SessionStatus.ACTIVE, SessionStatus.VOTING):
            raise ValueError(f"Session not in voting state: {session.status.value}")

        # Verify advisor is part of session
        if not any(a.advisor_id == advisor_id for a in session.advisors):
            raise ValueError(f"Advisor not part of session: {advisor_id}")

        vote = BoardroomVote(
            vote_id=f"VOTE-{session_id[:8]}-{uuid.uuid4().hex[:8]}",
            session_id=session_id,
            advisor_id=advisor_id,
            vote_type=vote_type,
            rationale=rationale,
            timestamp=datetime.utcnow(),
        )

        session.votes.append(vote)
        session.status = SessionStatus.VOTING

        # Check if all advisors have voted
        voted_advisors = {v.advisor_id for v in session.votes}
        all_advisors = {a.advisor_id for a in session.advisors}

        if voted_advisors >= all_advisors:
            # All votes cast, finalize
            return await self._finalize_session(session_id)

        return {
            "vote_id": vote.vote_id,
            "session_id": session_id,
            "status": "vote_recorded",
            "votes_cast": len(session.votes),
            "votes_needed": len(session.advisors),
        }

    async def _finalize_session(self, session_id: str) -> dict[str, Any]:
        """Finalize session and compute decision."""
        session = self._sessions.get(session_id)
        if not session:
            raise ValueError(f"Session not found: {session_id}")

        # Tally votes with weights
        vote_weights = {
            VoteType.APPROVE: 0,
            VoteType.REJECT: 0,
            VoteType.ABSTAIN: 0,
            VoteType.REQUEST_INFO: 0,
        }

        advisor_weights = {a.advisor_id: a.weight for a in session.advisors}

        for vote in session.votes:
            weight = advisor_weights.get(vote.advisor_id, 1.0)
            vote_weights[vote.vote_type] += weight

        # Determine decision
        if vote_weights[VoteType.APPROVE] > vote_weights[VoteType.REJECT]:
            decision = "APPROVED"
        elif vote_weights[VoteType.REJECT] > vote_weights[VoteType.APPROVE]:
            decision = "REJECTED"
        else:
            decision = "TIED - ESCALATED"

        session.status = SessionStatus.COMPLETED
        session.completed_at = datetime.utcnow()
        session.decision = decision
        session.decision_rationale = self._generate_rationale(session, vote_weights)

        logger.info(
            "Boardroom session completed",
            agent_id=self.agent_id,
            session_id=session_id,
            decision=decision,
            vote_weights=vote_weights,
        )

        return {
            "session_id": session_id,
            "status": session.status.value,
            "decision": decision,
            "rationale": session.decision_rationale,
            "vote_tally": {k.value: v for k, v in vote_weights.items()},
            "completed_at": session.completed_at.isoformat(),
        }

    def _generate_rationale(self, session: BoardroomSession, vote_weights: dict) -> str:
        """Generate decision rationale."""
        lines = [
            f"Boardroom Decision for Session: {session.session_id}",
            f"Pipeline: {session.pipeline_id}",
            f"Decision: {session.decision}",
            "",
            "Vote Tally (weighted):",
        ]

        for vote_type, weight in vote_weights.items():
            lines.append(f"  {vote_type.value}: {weight:.1f}")

        lines.append("")
        lines.append("Individual Votes:")
        for vote in session.votes:
            advisor = next((a for a in session.advisors if a.advisor_id == vote.advisor_id), None)
            name = advisor.name if advisor else vote.advisor_id
            lines.append(f"  {name} ({vote.advisor_id}): {vote.vote_type.value} - {vote.rationale}")

        return "\n".join(lines)

    async def _get_session(self, session_id: str) -> dict[str, Any]:
        """Get session details."""
        session = self._sessions.get(session_id)
        if not session:
            raise ValueError(f"Session not found: {session_id}")

        return {
            "session_id": session.session_id,
            "title": session.title,
            "description": session.description,
            "pipeline_id": session.pipeline_id,
            "status": session.status.value,
            "advisors": [{"id": a.advisor_id, "name": a.name, "role": a.role.value, "weight": a.weight} for a in session.advisors],
            "votes": [
                {
                    "vote_id": v.vote_id,
                    "advisor_id": v.advisor_id,
                    "vote_type": v.vote_type.value,
                    "rationale": v.rationale,
                    "timestamp": v.timestamp.isoformat(),
                }
                for v in session.votes
            ],
            "decision": session.decision,
            "decision_rationale": session.decision_rationale,
            "created_at": session.created_at.isoformat(),
            "started_at": session.started_at.isoformat() if session.started_at else None,
            "completed_at": session.completed_at.isoformat() if session.completed_at else None,
        }

    async def _list_sessions(self, status_filter: Optional[str] = None) -> dict[str, Any]:
        """List boardroom sessions."""
        sessions = []

        for session in self._sessions.values():
            if status_filter and session.status.value != status_filter:
                continue

            sessions.append({
                "session_id": session.session_id,
                "title": session.title,
                "pipeline_id": session.pipeline_id,
                "status": session.status.value,
                "advisor_count": len(session.advisors),
                "vote_count": len(session.votes),
                "decision": session.decision,
                "created_at": session.created_at.isoformat(),
            })

        # Sort by creation time (newest first)
        sessions.sort(key=lambda s: s["created_at"], reverse=True)

        return {"sessions": sessions}

    async def handle_task(self, task: Task) -> dict[str, Any]:
        """Handle boardroom task."""
        if task.type == "stage:boardroom":
            return await self.analyze(task.payload)
        elif task.type == "create_session":
            return await self._create_session(task.payload)
        elif task.type == "cast_vote":
            return await self._cast_vote(task.payload)
        elif task.type == "get_session":
            return await self._get_session(task.payload.get("session_id"))
        else:
            raise ValueError(f"Unknown task type: {task.type}")

    async def on_health_check(self) -> dict[str, Any]:
        """Health check for boardroom agent."""
        active = sum(1 for s in self._sessions.values() if s.status in (SessionStatus.ACTIVE, SessionStatus.VOTING))

        return {
            "status": "healthy",
            "total_sessions": len(self._sessions),
            "active_sessions": active,
            "advisors_configured": len(self._advisors),
        }