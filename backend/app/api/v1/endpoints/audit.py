"""Audit logging endpoints."""
from typing import List, Optional
from uuid import UUID
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel, Field
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.user import User
from app.core.security import get_current_active_user, require_permission
from app.models.audit import AuditLog, AuditRetentionPolicy, ComplianceReport, DataAccessLog, AuditEventType, AuditSeverity

router = APIRouter()


# Schemas
class AuditLogResponse(BaseModel):
    id: UUID
    event_type: AuditEventType
    severity: AuditSeverity
    category: str
    actor_type: str
    actor_id: Optional[UUID]
    actor_name: Optional[str]
    actor_ip: Optional[str]
    organization_id: Optional[UUID]
    resource_type: Optional[str]
    resource_id: Optional[UUID]
    resource_name: Optional[str]
    action: str
    description: str
    old_values: Optional[dict]
    new_values: Optional[dict]
    request_id: Optional[str]
    session_id: Optional[str]
    success: bool
    error_code: Optional[str]
    error_message: Optional[str]
    metadata: dict
    risk_score: Optional[float]
    tags: List[str]
    timestamp: str

    class Config:
        from_attributes = True


class AuditLogFilter(BaseModel):
    event_types: Optional[List[AuditEventType]] = None
    categories: Optional[List[str]] = None
    severities: Optional[List[AuditSeverity]] = None
    actor_type: Optional[str] = None
    actor_id: Optional[UUID] = None
    organization_id: Optional[UUID] = None
    resource_type: Optional[str] = None
    resource_id: Optional[UUID] = None
    success: Optional[bool] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    search: Optional[str] = None


class AuditStatsResponse(BaseModel):
    total_events: int
    by_category: dict
    by_severity: dict
    by_event_type: dict
    by_actor_type: dict
    failed_events: int
    high_risk_events: int


class AuditRetentionPolicyCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    event_types: Optional[List[AuditEventType]] = None
    categories: Optional[List[str]] = None
    severities: Optional[List[AuditSeverity]] = None
    retention_days: int = Field(..., ge=1)
    archive_after_days: Optional[int] = Field(None, ge=1)
    delete_after_days: Optional[int] = Field(None, ge=1)
    compliance_frameworks: Optional[List[str]] = None
    legal_hold: bool = False


class AuditRetentionPolicyUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    event_types: Optional[List[AuditEventType]] = None
    categories: Optional[List[str]] = None
    severities: Optional[List[AuditSeverity]] = None
    retention_days: Optional[int] = Field(None, ge=1)
    archive_after_days: Optional[int] = Field(None, ge=1)
    delete_after_days: Optional[int] = Field(None, ge=1)
    compliance_frameworks: Optional[List[str]] = None
    legal_hold: Optional[bool] = None
    is_active: Optional[bool] = None


class AuditRetentionPolicyResponse(BaseModel):
    id: UUID
    name: str
    description: Optional[str]
    event_types: Optional[List[AuditEventType]]
    categories: Optional[List[str]]
    severities: Optional[List[AuditSeverity]]
    retention_days: int
    archive_after_days: Optional[int]
    delete_after_days: Optional[int]
    compliance_frameworks: List[str]
    legal_hold: bool
    is_active: bool
    organization_id: Optional[UUID]
    is_global: bool
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class ComplianceReportCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    framework: str = Field(..., min_length=1, max_length=50)
    period_start: datetime
    period_end: datetime


class ComplianceReportResponse(BaseModel):
    id: UUID
    name: str
    framework: str
    period_start: str
    period_end: str
    organization_id: UUID
    generated_by: UUID
    status: str
    summary: Optional[str]
    findings: List[dict]
    evidence: List[dict]
    pdf_path: Optional[str]
    json_path: Optional[str]
    error: Optional[str]
    created_at: str
    completed_at: Optional[str]

    class Config:
        from_attributes = True


class DataAccessLogResponse(BaseModel):
    id: UUID
    organization_id: UUID
    user_id: UUID
    resource_type: str
    resource_id: UUID
    access_type: str
    fields_accessed: Optional[List[str]]
    query: Optional[str]
    purpose: Optional[str]
    approved_by: Optional[UUID]
    approval_id: Optional[UUID]
    ip_address: Optional[str]
    user_agent: Optional[str]
    request_id: Optional[str]
    accessed_at: str

    class Config:
        from_attributes = True


@router.get("/logs", response_model=List[AuditLogResponse])
async def list_audit_logs(
    organization_id: Optional[UUID] = Query(None),
    event_types: Optional[List[AuditEventType]] = Query(None),
    categories: Optional[List[str]] = Query(None),
    severities: Optional[List[AuditSeverity]] = Query(None),
    actor_type: Optional[str] = Query(None),
    actor_id: Optional[UUID] = Query(None),
    resource_type: Optional[str] = Query(None),
    resource_id: Optional[UUID] = Query(None),
    success: Optional[bool] = Query(None),
    start_time: Optional[datetime] = Query(None),
    end_time: Optional[datetime] = Query(None),
    search: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    current_user: User = Depends(require_permission("audit:read")),
    db: AsyncSession = Depends(get_db),
):
    """List audit logs with filtering."""
    query = select(AuditLog)

    # Apply organization filter if not superuser
    if organization_id:
        query = query.where(AuditLog.organization_id == organization_id)

    if event_types:
        query = query.where(AuditLog.event_type.in_(event_types))
    if categories:
        query = query.where(AuditLog.category.in_(categories))
    if severities:
        query = query.where(AuditLog.severity.in_(severities))
    if actor_type:
        query = query.where(AuditLog.actor_type == actor_type)
    if actor_id:
        query = query.where(AuditLog.actor_id == actor_id)
    if resource_type:
        query = query.where(AuditLog.resource_type == resource_type)
    if resource_id:
        query = query.where(AuditLog.resource_id == resource_id)
    if success is not None:
        query = query.where(AuditLog.success == success)
    if start_time:
        query = query.where(AuditLog.timestamp >= start_time)
    if end_time:
        query = query.where(AuditLog.timestamp <= end_time)
    if search:
        query = query.where(
            AuditLog.description.ilike(f"%{search}%") |
            AuditLog.action.ilike(f"%{search}%") |
            AuditLog.resource_name.ilike(f"%{search}%")
        )

    query = query.order_by(AuditLog.timestamp.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    logs = result.scalars().all()
    return logs


@router.get("/logs/stats", response_model=AuditStatsResponse)
async def get_audit_stats(
    organization_id: Optional[UUID] = Query(None),
    start_time: Optional[datetime] = Query(None),
    end_time: Optional[datetime] = Query(None),
    current_user: User = Depends(require_permission("audit:read")),
    db: AsyncSession = Depends(get_db),
):
    """Get audit log statistics."""
    query = select(AuditLog)

    if organization_id:
        query = query.where(AuditLog.organization_id == organization_id)
    if start_time:
        query = query.where(AuditLog.timestamp >= start_time)
    if end_time:
        query = query.where(AuditLog.timestamp <= end_time)

    # Total events
    total_result = await db.execute(select(func.count(AuditLog.id)).select_from(query.subquery()))
    total_events = total_result.scalar() or 0

    # By category
    cat_result = await db.execute(
        select(AuditLog.category, func.count(AuditLog.id))
        .select_from(query.subquery())
        .group_by(AuditLog.category)
    )
    by_category = {row[0]: row[1] for row in cat_result.all()}

    # By severity
    sev_result = await db.execute(
        select(AuditLog.severity, func.count(AuditLog.id))
        .select_from(query.subquery())
        .group_by(AuditLog.severity)
    )
    by_severity = {row[0].value: row[1] for row in sev_result.all()}

    # By event type
    evt_result = await db.execute(
        select(AuditLog.event_type, func.count(AuditLog.id))
        .select_from(query.subquery())
        .group_by(AuditLog.event_type)
    )
    by_event_type = {row[0].value: row[1] for row in evt_result.all()}

    # By actor type
    act_result = await db.execute(
        select(AuditLog.actor_type, func.count(AuditLog.id))
        .select_from(query.subquery())
        .group_by(AuditLog.actor_type)
    )
    by_actor_type = {row[0]: row[1] for row in act_result.all()}

    # Failed events
    failed_result = await db.execute(
        select(func.count(AuditLog.id))
        .select_from(query.subquery())
        .where(AuditLog.success == False)
    )
    failed_events = failed_result.scalar() or 0

    # High risk events (risk_score >= 70)
    high_risk_result = await db.execute(
        select(func.count(AuditLog.id))
        .select_from(query.subquery())
        .where(AuditLog.risk_score >= 70)
    )
    high_risk_events = high_risk_result.scalar() or 0

    return AuditStatsResponse(
        total_events=total_events,
        by_category=by_category,
        by_severity=by_severity,
        by_event_type=by_event_type,
        by_actor_type=by_actor_type,
        failed_events=failed_events,
        high_risk_events=high_risk_events,
    )


@router.get("/logs/{log_id}", response_model=AuditLogResponse)
async def get_audit_log(
    log_id: UUID,
    current_user: User = Depends(require_permission("audit:read")),
    db: AsyncSession = Depends(get_db),
):
    """Get audit log details."""
    result = await db.execute(select(AuditLog).where(AuditLog.id == log_id))
    log = result.scalar_one_or_none()

    if not log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Audit log not found",
        )

    return log


# Retention Policies
@router.get("/retention-policies", response_model=List[AuditRetentionPolicyResponse])
async def list_retention_policies(
    organization_id: Optional[UUID] = Query(None),
    is_active: Optional[bool] = Query(None),
    current_user: User = Depends(require_permission("audit:read")),
    db: AsyncSession = Depends(get_db),
):
    """List audit retention policies."""
    query = select(AuditRetentionPolicy)

    if organization_id:
        query = query.where(
            (AuditRetentionPolicy.organization_id == organization_id) | (AuditRetentionPolicy.is_global == True)
        )
    else:
        query = query.where(AuditRetentionPolicy.is_global == True)

    if is_active is not None:
        query = query.where(AuditRetentionPolicy.is_active == is_active)

    query = query.order_by(AuditRetentionPolicy.name)
    result = await db.execute(query)
    policies = result.scalars().all()
    return policies


@router.post("/retention-policies", response_model=AuditRetentionPolicyResponse, status_code=status.HTTP_201_CREATED)
async def create_retention_policy(
    policy_create: AuditRetentionPolicyCreate,
    organization_id: Optional[UUID] = Query(None),
    current_user: User = Depends(require_permission("audit:write")),
    db: AsyncSession = Depends(get_db),
):
    """Create audit retention policy."""
    policy = AuditRetentionPolicy(
        organization_id=organization_id,
        name=policy_create.name,
        description=policy_create.description,
        event_types=policy_create.event_types,
        categories=policy_create.categories,
        severities=policy_create.severities,
        retention_days=policy_create.retention_days,
        archive_after_days=policy_create.archive_after_days,
        delete_after_days=policy_create.delete_after_days,
        compliance_frameworks=policy_create.compliance_frameworks or [],
        legal_hold=policy_create.legal_hold,
        is_global=organization_id is None,
    )
    db.add(policy)
    await db.commit()
    await db.refresh(policy)
    return policy


@router.patch("/retention-policies/{policy_id}", response_model=AuditRetentionPolicyResponse)
async def update_retention_policy(
    policy_id: UUID,
    policy_update: AuditRetentionPolicyUpdate,
    current_user: User = Depends(require_permission("audit:write")),
    db: AsyncSession = Depends(get_db),
):
    """Update audit retention policy."""
    result = await db.execute(select(AuditRetentionPolicy).where(AuditRetentionPolicy.id == policy_id))
    policy = result.scalar_one_or_none()

    if not policy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Retention policy not found",
        )

    update_data = policy_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(policy, field, value)

    await db.commit()
    await db.refresh(policy)
    return policy


# Compliance Reports
@router.get("/compliance-reports", response_model=List[ComplianceReportResponse])
async def list_compliance_reports(
    organization_id: UUID = Query(...),
    framework: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(require_permission("audit:read")),
    db: AsyncSession = Depends(get_db),
):
    """List compliance reports."""
    query = select(ComplianceReport).where(ComplianceReport.organization_id == organization_id)

    if framework:
        query = query.where(ComplianceReport.framework == framework)
    if status:
        query = query.where(ComplianceReport.status == status)

    query = query.offset(skip).limit(limit).order_by(ComplianceReport.created_at.desc())
    result = await db.execute(query)
    reports = result.scalars().all()
    return reports


@router.post("/compliance-reports", response_model=ComplianceReportResponse, status_code=status.HTTP_201_CREATED)
async def create_compliance_report(
    report_create: ComplianceReportCreate,
    organization_id: UUID = Query(...),
    current_user: User = Depends(require_permission("audit:write")),
    db: AsyncSession = Depends(get_db),
):
    """Generate a compliance report."""
    report = ComplianceReport(
        organization_id=organization_id,
        generated_by=current_user.id,
        name=report_create.name,
        framework=report_create.framework,
        period_start=report_create.period_start,
        period_end=report_create.period_end,
        status="generating",
    )
    db.add(report)
    await db.commit()
    await db.refresh(report)

    # TODO: Trigger async report generation
    # For now, return the report
    return report


@router.get("/compliance-reports/{report_id}", response_model=ComplianceReportResponse)
async def get_compliance_report(
    report_id: UUID,
    current_user: User = Depends(require_permission("audit:read")),
    db: AsyncSession = Depends(get_db),
):
    """Get compliance report details."""
    result = await db.execute(select(ComplianceReport).where(ComplianceReport.id == report_id))
    report = result.scalar_one_or_none()

    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Compliance report not found",
        )

    return report


# Data Access Logs
@router.get("/data-access", response_model=List[DataAccessLogResponse])
async def list_data_access_logs(
    organization_id: UUID = Query(...),
    user_id: Optional[UUID] = Query(None),
    resource_type: Optional[str] = Query(None),
    resource_id: Optional[UUID] = Query(None),
    access_type: Optional[str] = Query(None),
    start_time: Optional[datetime] = Query(None),
    end_time: Optional[datetime] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    current_user: User = Depends(require_permission("audit:read")),
    db: AsyncSession = Depends(get_db),
):
    """List data access logs."""
    query = select(DataAccessLog).where(DataAccessLog.organization_id == organization_id)

    if user_id:
        query = query.where(DataAccessLog.user_id == user_id)
    if resource_type:
        query = query.where(DataAccessLog.resource_type == resource_type)
    if resource_id:
        query = query.where(DataAccessLog.resource_id == resource_id)
    if access_type:
        query = query.where(DataAccessLog.access_type == access_type)
    if start_time:
        query = query.where(DataAccessLog.accessed_at >= start_time)
    if end_time:
        query = query.where(DataAccessLog.accessed_at <= end_time)

    query = query.order_by(DataAccessLog.accessed_at.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    logs = result.scalars().all()
    return logs