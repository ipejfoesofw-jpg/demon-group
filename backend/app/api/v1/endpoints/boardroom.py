"""Boardroom endpoints."""
from typing import List, Optional
from uuid import UUID
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel, Field
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.models.user import User
from app.core.security import get_current_active_user, require_permission
from app.models.boardroom import BoardroomSession, BoardroomTurn, BoardroomVote, BoardroomTemplate, Advisor, AdvisorRole, SessionStatus, VoteType

router = APIRouter()


# Schemas
class AdvisorCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    role: AdvisorRole
    title: str = Field(..., min_length=1, max_length=150)
    system_prompt: str = Field(..., min_length=1)
    personality_traits: Optional[List[str]] = None
    expertise_areas: Optional[List[str]] = None
    communication_style: str = "professional"
    model: str = "claude-3-5-sonnet-20241022"
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(default=4096, ge=1, le=100000)
    vote_weight: float = Field(default=1.0, ge=0.1, le=10.0)
    veto_power: bool = False
    avatar_config: Optional[dict] = None
    is_default: bool = False


class AdvisorUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    title: Optional[str] = Field(None, min_length=1, max_length=150)
    system_prompt: Optional[str] = None
    personality_traits: Optional[List[str]] = None
    expertise_areas: Optional[List[str]] = None
    communication_style: Optional[str] = None
    model: Optional[str] = None
    temperature: Optional[float] = Field(None, ge=0.0, le=2.0)
    max_tokens: Optional[int] = Field(None, ge=1, le=100000)
    vote_weight: Optional[float] = Field(None, ge=0.1, le=10.0)
    veto_power: Optional[bool] = None
    avatar_config: Optional[dict] = None
    is_active: Optional[bool] = None


class AdvisorResponse(BaseModel):
    id: UUID
    name: str
    role: AdvisorRole
    title: str
    system_prompt: str
    personality_traits: List[str]
    expertise_areas: List[str]
    communication_style: str
    model: str
    temperature: float
    max_tokens: int
    vote_weight: float
    veto_power: bool
    avatar_config: dict
    is_active: bool
    is_default: bool
    organization_id: Optional[UUID]
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class BoardroomSessionCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    topic: str = Field(..., min_length=1)
    advisors: List[dict] = Field(default_factory=list)
    require_unanimous: bool = False
    quorum: int = Field(default=3, ge=1)
    deadline: Optional[datetime] = None
    cross_examination_enabled: bool = True
    cross_examination_rounds: int = Field(default=2, ge=1, le=5)


class BoardroomSessionUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    topic: Optional[str] = None
    advisors: Optional[List[dict]] = None
    require_unanimous: Optional[bool] = None
    quorum: Optional[int] = Field(None, ge=1)
    deadline: Optional[datetime] = None
    status: Optional[SessionStatus] = None
    cross_examination_enabled: Optional[bool] = None
    cross_examination_rounds: Optional[int] = Field(None, ge=1, le=5)


class BoardroomSessionResponse(BaseModel):
    id: UUID
    title: str
    description: Optional[str]
    topic: str
    organization_id: UUID
    created_by: UUID
    advisors: List[dict]
    require_unanimous: bool
    quorum: int
    deadline: Optional[str]
    status: SessionStatus
    decision: Optional[str]
    decision_rationale: Optional[str]
    final_vote: Optional[dict]
    cross_examination_enabled: bool
    cross_examination_rounds: int
    created_at: str
    started_at: Optional[str]
    completed_at: Optional[str]

    class Config:
        from_attributes = True


class BoardroomSessionDetailResponse(BoardroomSessionResponse):
    turns: List[dict] = []
    votes: List[dict] = []


class BoardroomVoteCreate(BaseModel):
    vote: VoteType
    rationale: Optional[str] = None


class BoardroomVoteResponse(BaseModel):
    id: UUID
    session_id: UUID
    advisor_id: UUID
    vote: VoteType
    rationale: Optional[str]
    weight: float
    created_at: str

    class Config:
        from_attributes = True


class BoardroomTemplateCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    topic_template: str = Field(..., min_length=1)
    default_advisors: List[str] = Field(default_factory=list)
    default_require_unanimous: bool = False
    default_quorum: int = Field(default=3, ge=1)
    default_deadline_hours: int = Field(default=24, ge=1)
    default_cross_examination_rounds: int = Field(default=2, ge=1, le=5)


class BoardroomTemplateResponse(BaseModel):
    id: UUID
    name: str
    description: Optional[str]
    topic_template: str
    default_advisors: List[str]
    default_require_unanimous: bool
    default_quorum: int
    default_deadline_hours: int
    default_cross_examination_rounds: int
    organization_id: Optional[UUID]
    is_global: bool
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


# Advisors
@router.get("/advisors", response_model=List[AdvisorResponse])
async def list_advisors(
    organization_id: Optional[UUID] = Query(None),
    role: Optional[AdvisorRole] = Query(None),
    is_active: bool = Query(True),
    current_user: User = Depends(require_permission("boardroom:read")),
    db: AsyncSession = Depends(get_db),
):
    """List advisors."""
    query = select(Advisor).where(Advisor.is_active == is_active)

    if organization_id:
        query = query.where((Advisor.organization_id == organization_id) | (Advisor.organization_id.is_(None)))
    elif role:
        query = query.where(Advisor.role == role)

    query = query.order_by(Advisor.role, Advisor.name)
    result = await db.execute(query)
    advisors = result.scalars().all()
    return advisors


@router.post("/advisors", response_model=AdvisorResponse, status_code=status.HTTP_201_CREATED)
async def create_advisor(
    advisor_create: AdvisorCreate,
    organization_id: Optional[UUID] = Query(None),
    current_user: User = Depends(require_permission("boardroom:write")),
    db: AsyncSession = Depends(get_db),
):
    """Create a new advisor."""
    advisor = Advisor(
        organization_id=organization_id,
        name=advisor_create.name,
        role=advisor_create.role,
        title=advisor_create.title,
        system_prompt=advisor_create.system_prompt,
        personality_traits=advisor_create.personality_traits or [],
        expertise_areas=advisor_create.expertise_areas or [],
        communication_style=advisor_create.communication_style,
        model=advisor_create.model,
        temperature=advisor_create.temperature,
        max_tokens=advisor_create.max_tokens,
        vote_weight=advisor_create.vote_weight,
        veto_power=advisor_create.veto_power,
        avatar_config=advisor_create.avatar_config or {},
        is_default=advisor_create.is_default,
    )
    db.add(advisor)
    await db.commit()
    await db.refresh(advisor)
    return advisor


@router.get("/advisors/{advisor_id}", response_model=AdvisorResponse)
async def get_advisor(
    advisor_id: UUID,
    current_user: User = Depends(require_permission("boardroom:read")),
    db: AsyncSession = Depends(get_db),
):
    """Get advisor details."""
    result = await db.execute(select(Advisor).where(Advisor.id == advisor_id))
    advisor = result.scalar_one_or_none()

    if not advisor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Advisor not found",
        )

    return advisor


@router.patch("/advisors/{advisor_id}", response_model=AdvisorResponse)
async def update_advisor(
    advisor_id: UUID,
    advisor_update: AdvisorUpdate,
    current_user: User = Depends(require_permission("boardroom:write")),
    db: AsyncSession = Depends(get_db),
):
    """Update advisor."""
    result = await db.execute(select(Advisor).where(Advisor.id == advisor_id))
    advisor = result.scalar_one_or_none()

    if not advisor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Advisor not found",
        )

    update_data = advisor_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(advisor, field, value)

    await db.commit()
    await db.refresh(advisor)
    return advisor


@router.delete("/advisors/{advisor_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_advisor(
    advisor_id: UUID,
    current_user: User = Depends(require_permission("boardroom:delete")),
    db: AsyncSession = Depends(get_db),
):
    """Delete advisor (soft delete)."""
    result = await db.execute(select(Advisor).where(Advisor.id == advisor_id))
    advisor = result.scalar_one_or_none()

    if not advisor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Advisor not found",
        )

    advisor.is_active = False
    await db.commit()


# Sessions
@router.get("/sessions", response_model=List[BoardroomSessionResponse])
async def list_sessions(
    organization_id: UUID = Query(...),
    status: Optional[SessionStatus] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(require_permission("boardroom:read")),
    db: AsyncSession = Depends(get_db),
):
    """List boardroom sessions."""
    query = select(BoardroomSession).where(BoardroomSession.organization_id == organization_id)

    if status:
        query = query.where(BoardroomSession.status == status)

    query = query.offset(skip).limit(limit).order_by(BoardroomSession.created_at.desc())
    result = await db.execute(query)
    sessions = result.scalars().all()
    return sessions


@router.post("/sessions", response_model=BoardroomSessionResponse, status_code=status.HTTP_201_CREATED)
async def create_session(
    session_create: BoardroomSessionCreate,
    organization_id: UUID = Query(...),
    current_user: User = Depends(require_permission("boardroom:write")),
    db: AsyncSession = Depends(get_db),
):
    """Create a new boardroom session."""
    session = BoardroomSession(
        organization_id=organization_id,
        created_by=current_user.id,
        title=session_create.title,
        description=session_create.description,
        topic=session_create.topic,
        advisors=session_create.advisors,
        require_unanimous=session_create.require_unanimous,
        quorum=session_create.quorum,
        deadline=session_create.deadline,
        cross_examination_enabled=session_create.cross_examination_enabled,
        cross_examination_rounds=session_create.cross_examination_rounds,
    )
    db.add(session)
    await db.commit()
    await db.refresh(session)
    return session


@router.get("/sessions/{session_id}", response_model=BoardroomSessionDetailResponse)
async def get_session(
    session_id: UUID,
    current_user: User = Depends(require_permission("boardroom:read")),
    db: AsyncSession = Depends(get_db),
):
    """Get session details with turns and votes."""
    result = await db.execute(
        select(BoardroomSession)
        .options(
            selectinload(BoardroomSession.turns),
            selectinload(BoardroomSession.votes).selectinload(BoardroomVote.advisor),
        )
        .where(BoardroomSession.id == session_id)
    )
    session = result.scalar_one_or_none()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found",
        )

    turns_data = [
        {
            "id": str(t.id),
            "advisor_id": str(t.advisor_id),
            "turn_number": t.turn_number,
            "phase": t.phase,
            "content": t.content,
            "reasoning": t.reasoning,
            "is_cross_examination": t.is_cross_examination,
            "cross_examination_question": t.cross_examination_question,
            "tokens_used": t.tokens_used,
            "cost_usd": t.cost_usd,
            "created_at": t.created_at.isoformat(),
        }
        for t in session.turns
    ]

    votes_data = [
        {
            "id": str(v.id),
            "advisor_id": str(v.advisor_id),
            "advisor_name": v.advisor.name if v.advisor else "Unknown",
            "advisor_role": v.advisor.role.value if v.advisor else "Unknown",
            "vote": v.vote.value,
            "rationale": v.rationale,
            "weight": v.weight,
            "created_at": v.created_at.isoformat(),
        }
        for v in session.votes
    ]

    return BoardroomSessionDetailResponse(
        **session.__dict__,
        turns=turns_data,
        votes=votes_data,
    )


@router.patch("/sessions/{session_id}", response_model=BoardroomSessionResponse)
async def update_session(
    session_id: UUID,
    session_update: BoardroomSessionUpdate,
    current_user: User = Depends(require_permission("boardroom:write")),
    db: AsyncSession = Depends(get_db),
):
    """Update session."""
    result = await db.execute(select(BoardroomSession).where(BoardroomSession.id == session_id))
    session = result.scalar_one_or_none()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found",
        )

    update_data = session_update.model_dump(exclude_unset=True)

    # Handle status transitions
    if "status" in update_data:
        old_status = session.status
        new_status = update_data["status"]

        if new_status == SessionStatus.IN_PROGRESS and old_status == SessionStatus.SCHEDULED:
            session.started_at = datetime.now(timezone.utc)
        elif new_status in (SessionStatus.COMPLETED, SessionStatus.CANCELLED) and not session.completed_at:
            session.completed_at = datetime.now(timezone.utc)

    for field, value in update_data.items():
        setattr(session, field, value)

    await db.commit()
    await db.refresh(session)
    return session


@router.post("/sessions/{session_id}/vote", response_model=BoardroomVoteResponse, status_code=status.HTTP_201_CREATED)
async def cast_vote(
    session_id: UUID,
    vote_create: BoardroomVoteCreate,
    advisor_id: UUID = Query(...),
    current_user: User = Depends(require_permission("boardroom:write")),
    db: AsyncSession = Depends(get_db),
):
    """Cast a vote in a session."""
    result = await db.execute(select(BoardroomSession).where(BoardroomSession.id == session_id))
    session = result.scalar_one_or_none()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found",
        )

    if session.status != SessionStatus.IN_PROGRESS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Session is not in progress",
        )

    # Check if advisor is part of session
    advisor_ids = [a.get("advisor_id") for a in session.advisors]
    if str(advisor_id) not in advisor_ids:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Advisor not part of this session",
        )

    # Check if already voted
    result = await db.execute(
        select(BoardroomVote).where(
            BoardroomVote.session_id == session_id,
            BoardroomVote.advisor_id == advisor_id,
        )
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Advisor has already voted",
        )

    # Get advisor for weight
    result = await db.execute(select(Advisor).where(Advisor.id == advisor_id))
    advisor = result.scalar_one_or_none()
    weight = advisor.vote_weight if advisor else 1.0

    vote = BoardroomVote(
        session_id=session_id,
        advisor_id=advisor_id,
        vote=vote_create.vote,
        rationale=vote_create.rationale,
        weight=weight,
    )
    db.add(vote)
    await db.commit()
    await db.refresh(vote)
    return vote


# Templates
@router.get("/templates", response_model=List[BoardroomTemplateResponse])
async def list_templates(
    organization_id: Optional[UUID] = Query(None),
    current_user: User = Depends(require_permission("boardroom:read")),
    db: AsyncSession = Depends(get_db),
):
    """List boardroom templates."""
    query = select(BoardroomTemplate)

    if organization_id:
        query = query.where(
            (BoardroomTemplate.organization_id == organization_id) | (BoardroomTemplate.is_global == True)
        )
    else:
        query = query.where(BoardroomTemplate.is_global == True)

    query = query.order_by(BoardroomTemplate.name)
    result = await db.execute(query)
    templates = result.scalars().all()
    return templates


@router.post("/templates", response_model=BoardroomTemplateResponse, status_code=status.HTTP_201_CREATED)
async def create_template(
    template_create: BoardroomTemplateCreate,
    organization_id: Optional[UUID] = Query(None),
    current_user: User = Depends(require_permission("boardroom:write")),
    db: AsyncSession = Depends(get_db),
):
    """Create a boardroom template."""
    template = BoardroomTemplate(
        organization_id=organization_id,
        name=template_create.name,
        description=template_create.description,
        topic_template=template_create.topic_template,
        default_advisors=template_create.default_advisors,
        default_require_unanimous=template_create.default_require_unanimous,
        default_quorum=template_create.default_quorum,
        default_deadline_hours=template_create.default_deadline_hours,
        default_cross_examination_rounds=template_create.default_cross_examination_rounds,
        is_global=organization_id is None,
    )
    db.add(template)
    await db.commit()
    await db.refresh(template)
    return template