"""Approval workflow endpoints."""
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
from app.models.approval import ApprovalRequest, ApprovalStep, ApprovalPolicy, ApprovalTemplate, ApprovalStatus, ApprovalType, ApprovalPriority

router = APIRouter()


# Schemas
class ApprovalRequestCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    approval_type: ApprovalType
    priority: ApprovalPriority = ApprovalPriority.NORMAL
    subject_type: str = Field(..., min_length=1, max_length=100)
    subject_id: UUID
    subject_data: Optional[dict] = None
    required_approvers: List[dict] = Field(default_factory=list)
    expires_at: Optional[datetime] = None
    metadata: Optional[dict] = None


class ApprovalRequestUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    priority: Optional[ApprovalPriority] = None
    required_approvers: Optional[List[dict]] = None
    expires_at: Optional[datetime] = None
    metadata: Optional[dict] = None


class ApprovalRequestResponse(BaseModel):
    id: UUID
    title: str
    description: Optional[str]
    approval_type: ApprovalType
    priority: ApprovalPriority
    subject_type: str
    subject_id: UUID
    subject_data: dict
    required_approvers: List[dict]
    current_approver_index: int
    status: ApprovalStatus
    decision: Optional[str]
    decided_by: Optional[UUID]
    decided_at: Optional[str]
    expires_at: Optional[str]
    metadata: dict
    organization_id: UUID
    requested_by: UUID
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class ApprovalRequestDetailResponse(ApprovalRequestResponse):
    steps: List[dict] = []


class ApprovalDecision(BaseModel):
    decision: ApprovalStatus = Field(..., pattern="^(approved|rejected|changes_requested)$")
    rationale: Optional[str] = None


class ApprovalStepResponse(BaseModel):
    id: UUID
    request_id: UUID
    step_number: int
    approver_id: UUID
    approver_role: str
    status: ApprovalStatus
    decision: Optional[str]
    decided_at: Optional[str]
    delegated_to: Optional[UUID]
    delegated_at: Optional[str]
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class ApprovalPolicyCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    approval_type: ApprovalType
    conditions: Optional[dict] = None
    required_approvers: List[dict] = Field(default_factory=list)
    auto_approve_threshold: Optional[dict] = None
    auto_reject_threshold: Optional[dict] = None
    escalation_hours: int = Field(default=24, ge=1)
    escalation_approver_role: Optional[str] = None
    default_expiry_hours: int = Field(default=72, ge=1)


class ApprovalPolicyUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    conditions: Optional[dict] = None
    required_approvers: Optional[List[dict]] = None
    auto_approve_threshold: Optional[dict] = None
    auto_reject_threshold: Optional[dict] = None
    escalation_hours: Optional[int] = Field(None, ge=1)
    escalation_approver_role: Optional[str] = None
    default_expiry_hours: Optional[int] = Field(None, ge=1)
    is_active: Optional[bool] = None


class ApprovalPolicyResponse(BaseModel):
    id: UUID
    name: str
    description: Optional[str]
    approval_type: ApprovalType
    conditions: dict
    required_approvers: List[dict]
    auto_approve_threshold: Optional[dict]
    auto_reject_threshold: Optional[dict]
    escalation_hours: int
    escalation_approver_role: Optional[str]
    default_expiry_hours: int
    is_active: bool
    is_default: bool
    organization_id: UUID
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class ApprovalTemplateCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    approval_type: ApprovalType
    title_template: str = Field(..., min_length=1, max_length=255)
    description_template: Optional[str] = None
    default_priority: ApprovalPriority = ApprovalPriority.NORMAL
    default_required_approvers: List[dict] = Field(default_factory=list)
    default_metadata: Optional[dict] = None
    default_expiry_hours: int = Field(default=72, ge=1)


class ApprovalTemplateResponse(BaseModel):
    id: UUID
    name: str
    description: Optional[str]
    approval_type: ApprovalType
    title_template: str
    description_template: Optional[str]
    default_priority: ApprovalPriority
    default_required_approvers: List[dict]
    default_metadata: dict
    default_expiry_hours: int
    organization_id: Optional[UUID]
    is_global: bool
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


@router.get("", response_model=List[ApprovalRequestResponse])
async def list_approval_requests(
    organization_id: UUID = Query(...),
    status: Optional[ApprovalStatus] = Query(None),
    approval_type: Optional[ApprovalType] = Query(None),
    requested_by: Optional[UUID] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(require_permission("approvals:read")),
    db: AsyncSession = Depends(get_db),
):
    """List approval requests."""
    query = select(ApprovalRequest).where(ApprovalRequest.organization_id == organization_id)

    if status:
        query = query.where(ApprovalRequest.status == status)
    if approval_type:
        query = query.where(ApprovalRequest.approval_type == approval_type)
    if requested_by:
        query = query.where(ApprovalRequest.requested_by == requested_by)

    query = query.offset(skip).limit(limit).order_by(ApprovalRequest.created_at.desc())
    result = await db.execute(query)
    requests = result.scalars().all()
    return requests


@router.post("", response_model=ApprovalRequestResponse, status_code=status.HTTP_201_CREATED)
async def create_approval_request(
    request_create: ApprovalRequestCreate,
    organization_id: UUID = Query(...),
    current_user: User = Depends(require_permission("approvals:write")),
    db: AsyncSession = Depends(get_db),
):
    """Create a new approval request."""
    # Apply policy if exists
    result = await db.execute(
        select(ApprovalPolicy).where(
            ApprovalPolicy.organization_id == organization_id,
            ApprovalPolicy.approval_type == request_create.approval_type,
            ApprovalPolicy.is_active == True,
        )
    )
    policy = result.scalar_one_or_none()

    required_approvers = request_create.required_approvers
    if policy and not required_approvers:
        required_approvers = policy.required_approvers

    expires_at = request_create.expires_at
    if policy and not expires_at:
        expires_at = datetime.now(timezone.utc) + timedelta(hours=policy.default_expiry_hours)

    approval_request = ApprovalRequest(
        organization_id=organization_id,
        requested_by=current_user.id,
        title=request_create.title,
        description=request_create.description,
        approval_type=request_create.approval_type,
        priority=request_create.priority,
        subject_type=request_create.subject_type,
        subject_id=request_create.subject_id,
        subject_data=request_create.subject_data or {},
        required_approvers=required_approvers,
        expires_at=expires_at,
        metadata=request_create.metadata or {},
    )
    db.add(approval_request)
    await db.flush()

    # Create approval steps
    for i, approver_config in enumerate(required_approvers):
        step = ApprovalStep(
            request_id=approval_request.id,
            step_number=i + 1,
            approver_id=approver_config.get("user_id") or UUID(approver_config.get("role")),  # TODO: resolve role to user
            approver_role=approver_config.get("role", "approver"),
        )
        db.add(step)

    await db.commit()
    await db.refresh(approval_request)
    return approval_request


@router.get("/{request_id}", response_model=ApprovalRequestDetailResponse)
async def get_approval_request(
    request_id: UUID,
    current_user: User = Depends(require_permission("approvals:read")),
    db: AsyncSession = Depends(get_db),
):
    """Get approval request details."""
    result = await db.execute(
        select(ApprovalRequest)
        .options(selectinload(ApprovalRequest.steps).selectinload(ApprovalStep.approver))
        .where(ApprovalRequest.id == request_id)
    )
    approval_request = result.scalar_one_or_none()

    if not approval_request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Approval request not found",
        )

    steps_data = [
        {
            "id": str(s.id),
            "step_number": s.step_number,
            "approver_id": str(s.approver_id),
            "approver_name": s.approver.full_name if s.approver else "Unknown",
            "approver_role": s.approver_role,
            "status": s.status.value,
            "decision": s.decision,
            "decided_at": s.decided_at.isoformat() if s.decided_at else None,
            "delegated_to": str(s.delegated_to) if s.delegated_to else None,
        }
        for s in approval_request.steps
    ]

    return ApprovalRequestDetailResponse(
        **approval_request.__dict__,
        steps=steps_data,
    )


@router.post("/{request_id}/decide", response_model=ApprovalRequestResponse)
async def decide_approval_request(
    request_id: UUID,
    decision: ApprovalDecision,
    current_user: User = Depends(require_permission("approvals:approve")),
    db: AsyncSession = Depends(get_db),
):
    """Make a decision on an approval request."""
    result = await db.execute(
        select(ApprovalRequest)
        .options(selectinload(ApprovalRequest.steps))
        .where(ApprovalRequest.id == request_id)
    )
    approval_request = result.scalar_one_or_none()

    if not approval_request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Approval request not found",
        )

    if approval_request.status != ApprovalStatus.PENDING and approval_request.status != ApprovalStatus.IN_REVIEW:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Request is not pending review (status: {approval_request.status.value})",
        )

    # Find current step
    current_step = None
    for step in approval_request.steps:
        if step.step_number == approval_request.current_approver_index + 1:
            current_step = step
            break

    if not current_step:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No current approver step found",
        )

    # Check if current user is the approver
    if current_step.approver_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not the current approver for this request",
        )

    # Update step
    current_step.status = decision.decision
    current_step.decision = decision.rationale
    current_step.decided_at = datetime.now(timezone.utc)

    # Update request based on decision
    if decision.decision == ApprovalStatus.REJECTED:
        approval_request.status = ApprovalStatus.REJECTED
        approval_request.decision = decision.rationale
        approval_request.decided_by = current_user.id
        approval_request.decided_at = datetime.now(timezone.utc)
    elif decision.decision == ApprovalStatus.APPROVED:
        # Check if this was the last step
        if approval_request.current_approver_index + 1 >= len(approval_request.steps):
            approval_request.status = ApprovalStatus.APPROVED
            approval_request.decision = decision.rationale
            approval_request.decided_by = current_user.id
            approval_request.decided_at = datetime.now(timezone.utc)
        else:
            # Move to next approver
            approval_request.current_approver_index += 1
            approval_request.status = ApprovalStatus.IN_REVIEW
    elif decision.decision == ApprovalStatus.CHANGES_REQUESTED:
        approval_request.status = ApprovalStatus.CHANGES_REQUESTED
        approval_request.decision = decision.rationale
        approval_request.decided_by = current_user.id
        approval_request.decided_at = datetime.now(timezone.utc)

    await db.commit()
    await db.refresh(approval_request)
    return approval_request


@router.post("/{request_id}/delegate", response_model=ApprovalStepResponse)
async def delegate_approval(
    request_id: UUID,
    delegate_to: UUID,
    current_user: User = Depends(require_permission("approvals:approve")),
    db: AsyncSession = Depends(get_db),
):
    """Delegate approval to another user."""
    result = await db.execute(
        select(ApprovalRequest)
        .options(selectinload(ApprovalRequest.steps))
        .where(ApprovalRequest.id == request_id)
    )
    approval_request = result.scalar_one_or_none()

    if not approval_request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Approval request not found",
        )

    # Find current step
    current_step = None
    for step in approval_request.steps:
        if step.step_number == approval_request.current_approver_index + 1:
            current_step = step
            break

    if not current_step:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No current approver step found",
        )

    # Check if current user is the approver
    if current_step.approver_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not the current approver for this request",
        )

    current_step.delegated_to = delegate_to
    current_step.delegated_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(current_step)
    return current_step


# Policies
@router.get("/policies", response_model=List[ApprovalPolicyResponse])
async def list_approval_policies(
    organization_id: UUID = Query(...),
    approval_type: Optional[ApprovalType] = Query(None),
    is_active: Optional[bool] = Query(None),
    current_user: User = Depends(require_permission("approvals:read")),
    db: AsyncSession = Depends(get_db),
):
    """List approval policies."""
    query = select(ApprovalPolicy).where(ApprovalPolicy.organization_id == organization_id)

    if approval_type:
        query = query.where(ApprovalPolicy.approval_type == approval_type)
    if is_active is not None:
        query = query.where(ApprovalPolicy.is_active == is_active)

    query = query.order_by(ApprovalPolicy.approval_type, ApprovalPolicy.name)
    result = await db.execute(query)
    policies = result.scalars().all()
    return policies


@router.post("/policies", response_model=ApprovalPolicyResponse, status_code=status.HTTP_201_CREATED)
async def create_approval_policy(
    policy_create: ApprovalPolicyCreate,
    organization_id: UUID = Query(...),
    current_user: User = Depends(require_permission("approvals:write")),
    db: AsyncSession = Depends(get_db),
):
    """Create an approval policy."""
    policy = ApprovalPolicy(
        organization_id=organization_id,
        name=policy_create.name,
        description=policy_create.description,
        approval_type=policy_create.approval_type,
        conditions=policy_create.conditions or {},
        required_approvers=policy_create.required_approvers,
        auto_approve_threshold=policy_create.auto_approve_threshold,
        auto_reject_threshold=policy_create.auto_reject_threshold,
        escalation_hours=policy_create.escalation_hours,
        escalation_approver_role=policy_create.escalation_approver_role,
        default_expiry_hours=policy_create.default_expiry_hours,
    )
    db.add(policy)
    await db.commit()
    await db.refresh(policy)
    return policy


@router.patch("/policies/{policy_id}", response_model=ApprovalPolicyResponse)
async def update_approval_policy(
    policy_id: UUID,
    policy_update: ApprovalPolicyUpdate,
    current_user: User = Depends(require_permission("approvals:write")),
    db: AsyncSession = Depends(get_db),
):
    """Update approval policy."""
    result = await db.execute(select(ApprovalPolicy).where(ApprovalPolicy.id == policy_id))
    policy = result.scalar_one_or_none()

    if not policy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Policy not found",
        )

    update_data = policy_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(policy, field, value)

    await db.commit()
    await db.refresh(policy)
    return policy


# Templates
@router.get("/templates", response_model=List[ApprovalTemplateResponse])
async def list_approval_templates(
    organization_id: Optional[UUID] = Query(None),
    approval_type: Optional[ApprovalType] = Query(None),
    current_user: User = Depends(require_permission("approvals:read")),
    db: AsyncSession = Depends(get_db),
):
    """List approval templates."""
    query = select(ApprovalTemplate)

    if organization_id:
        query = query.where(
            (ApprovalTemplate.organization_id == organization_id) | (ApprovalTemplate.is_global == True)
        )
    else:
        query = query.where(ApprovalTemplate.is_global == True)

    if approval_type:
        query = query.where(ApprovalTemplate.approval_type == approval_type)

    query = query.order_by(ApprovalTemplate.approval_type, ApprovalTemplate.name)
    result = await db.execute(query)
    templates = result.scalars().all()
    return templates


@router.post("/templates", response_model=ApprovalTemplateResponse, status_code=status.HTTP_201_CREATED)
async def create_approval_template(
    template_create: ApprovalTemplateCreate,
    organization_id: Optional[UUID] = Query(None),
    current_user: User = Depends(require_permission("approvals:write")),
    db: AsyncSession = Depends(get_db),
):
    """Create an approval template."""
    template = ApprovalTemplate(
        organization_id=organization_id,
        name=template_create.name,
        description=template_create.description,
        approval_type=template_create.approval_type,
        title_template=template_create.title_template,
        description_template=template_create.description_template,
        default_priority=template_create.default_priority,
        default_required_approvers=template_create.default_required_approvers,
        default_metadata=template_create.default_metadata or {},
        default_expiry_hours=template_create.default_expiry_hours,
        is_global=organization_id is None,
    )
    db.add(template)
    await db.commit()
    await db.refresh(template)
    return template