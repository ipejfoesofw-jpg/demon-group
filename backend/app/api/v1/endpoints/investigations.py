"""Investigation endpoints."""
from typing import List, Optional, Any
from uuid import UUID
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File, Form
from pydantic import BaseModel, Field, model_validator
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.models.user import User
from app.core.security import get_current_active_user, require_permission
from app.models.investigation import Investigation, Evidence, AnalysisResult, Report, InvestigationStatus, InvestigationPriority, EvidenceType, AnalysisStatus, DetectionLabel

router = APIRouter()


# Schemas
class InvestigationCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    priority: InvestigationPriority = InvestigationPriority.NORMAL
    modalities: List[str] = Field(default_factory=list)
    providers: List[str] = Field(default_factory=list)


class InvestigationUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    priority: Optional[InvestigationPriority] = None
    status: Optional[InvestigationStatus] = None
    modalities: Optional[List[str]] = None
    providers: Optional[List[str]] = None


class InvestigationResponse(BaseModel):
    id: UUID
    title: str
    description: Optional[str] = None
    priority: str  # Use enum value string
    status: str    # Use enum value string
    user_id: UUID
    organization_id: UUID
    modalities: List[str]
    providers: List[str]
    consensus_label: Optional[str] = None
    confidence: Optional[float] = None
    risk_score: Optional[float] = None
    estimated_cost_usd: float
    actual_cost_usd: float
    merkle_root: Optional[str] = None
    evidence_count: int
    error: Optional[str] = None
    created_at: str
    started_at: Optional[str] = None
    completed_at: Optional[str] = None

    class Config:
        from_attributes = True

    @model_validator(mode='before')
    @classmethod
    def convert_sqlalchemy_model(cls, data: Any) -> Any:
        """Convert SQLAlchemy model to dict with proper serialization."""
        if hasattr(data, '__dict__'):
            result = {}
            for field in cls.model_fields:
                value = getattr(data, field, None)
                # Handle enums
                if hasattr(value, 'value'):
                    result[field] = value.value
                # Handle datetime
                elif hasattr(value, 'isoformat'):
                    result[field] = value.isoformat()
                else:
                    result[field] = value
            return result
        return data


class InvestigationDetailResponse(InvestigationResponse):
    evidence: List[dict] = []
    analysis_results: List[dict] = []
    report: Optional[dict] = None


class EvidenceUpload(BaseModel):
    evidence_type: EvidenceType
    metadata: Optional[dict] = None


class EvidenceResponse(BaseModel):
    id: UUID
    investigation_id: UUID
    filename: str
    original_filename: str
    content_type: str
    size_bytes: int
    storage_path: str
    storage_bucket: str
    sha256_hash: str
    evidence_type: str  # Use enum value string
    metadata: dict
    virus_scanned: bool
    virus_scan_result: Optional[str] = None
    merkle_leaf_hash: Optional[str] = None
    uploaded_at: str
    processed_at: Optional[str] = None

    class Config:
        from_attributes = True

    @model_validator(mode='before')
    @classmethod
    def convert_sqlalchemy_model(cls, data: Any) -> Any:
        if hasattr(data, '__dict__'):
            result = {}
            for field in cls.model_fields:
                value = getattr(data, field, None)
                if hasattr(value, 'value'):
                    result[field] = value.value
                elif hasattr(value, 'isoformat'):
                    result[field] = value.isoformat()
                else:
                    result[field] = value
            return result
        return data


class AnalysisResultResponse(BaseModel):
    id: UUID
    investigation_id: UUID
    evidence_id: Optional[UUID]
    provider: str
    agent_id: Optional[UUID]
    modality: str
    status: str  # Use enum value string
    label: Optional[str] = None  # Use enum value string
    confidence: Optional[float] = None
    score: Optional[float] = None
    details: dict
    heatmaps: Optional[List[dict]] = None
    flags: List[dict] = None
    cost_usd: float
    latency_ms: int
    error: Optional[str] = None
    created_at: str
    started_at: Optional[str] = None
    completed_at: Optional[str] = None

    class Config:
        from_attributes = True

    @model_validator(mode='before')
    @classmethod
    def convert_sqlalchemy_model(cls, data: Any) -> Any:
        if hasattr(data, '__dict__'):
            result = {}
            for field in cls.model_fields:
                value = getattr(data, field, None)
                if hasattr(value, 'value'):
                    result[field] = value.value
                elif hasattr(value, 'isoformat'):
                    result[field] = value.isoformat()
                else:
                    result[field] = value
            return result
        return data


class ReportResponse(BaseModel):
    id: UUID
    investigation_id: UUID
    title: str
    executive_summary: str
    technical_findings: str
    evidence_appendix: str
    limitations: str
    recommendations: str
    consensus_label: str  # Use enum value string
    confidence: float
    risk_score: float
    provider_results: List[dict]
    pdf_path: Optional[str] = None
    json_path: Optional[str] = None
    is_final: bool
    approved_by: Optional[UUID] = None
    approved_at: Optional[str] = None
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True

    @model_validator(mode='before')
    @classmethod
    def convert_sqlalchemy_model(cls, data: Any) -> Any:
        if hasattr(data, '__dict__'):
            result = {}
            for field in cls.model_fields:
                value = getattr(data, field, None)
                if hasattr(value, 'value'):
                    result[field] = value.value
                elif hasattr(value, 'isoformat'):
                    result[field] = value.isoformat()
                else:
                    result[field] = value
            return result
        return data


@router.get("", response_model=List[InvestigationResponse])
async def list_investigations(
    organization_id: UUID = Query(...),
    status: Optional[InvestigationStatus] = Query(default=None),
    priority: Optional[InvestigationPriority] = Query(default=None),
    user_id: Optional[UUID] = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    current_user: User = Depends(require_permission("investigations:read")),
    db: AsyncSession = Depends(get_db),
):
    """List investigations."""
    query = select(Investigation).where(Investigation.organization_id == organization_id)

    if status:
        query = query.where(Investigation.status == status)
    if priority:
        query = query.where(Investigation.priority == priority)
    if user_id:
        query = query.where(Investigation.user_id == user_id)

    query = query.offset(skip).limit(limit).order_by(Investigation.created_at.desc())
    result = await db.execute(query)
    investigations = result.scalars().all()
    return investigations


@router.post("", response_model=InvestigationResponse, status_code=status.HTTP_201_CREATED)
async def create_investigation(
    investigation_create: InvestigationCreate,
    organization_id: UUID = Query(...),
    current_user: User = Depends(require_permission("investigations:write")),
    db: AsyncSession = Depends(get_db),
):
    """Create a new investigation."""
    investigation = Investigation(
        organization_id=organization_id,
        user_id=current_user.id,
        title=investigation_create.title,
        description=investigation_create.description,
        priority=investigation_create.priority,
        modalities=investigation_create.modalities,
        providers=investigation_create.providers,
    )
    db.add(investigation)
    await db.commit()
    await db.refresh(investigation)
    return investigation


@router.get("/{investigation_id}", response_model=InvestigationDetailResponse)
async def get_investigation(
    investigation_id: UUID,
    current_user: User = Depends(require_permission("investigations:read")),
    db: AsyncSession = Depends(get_db),
):
    """Get investigation details with evidence and results."""
    result = await db.execute(
        select(Investigation)
        .options(
            selectinload(Investigation.evidence),
            selectinload(Investigation.analysis_results),
            selectinload(Investigation.report),
        )
        .where(Investigation.id == investigation_id)
    )
    investigation = result.scalar_one_or_none()

    if not investigation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Investigation not found",
        )

    evidence_data = [
        {
            "id": str(e.id),
            "filename": e.filename,
            "original_filename": e.original_filename,
            "content_type": e.content_type,
            "size_bytes": e.size_bytes,
            "evidence_type": e.evidence_type.value,
            "metadata": e.metadata,
            "virus_scanned": e.virus_scanned,
            "uploaded_at": e.uploaded_at.isoformat(),
        }
        for e in investigation.evidence
    ]

    analysis_data = [
        {
            "id": str(a.id),
            "provider": a.provider,
            "modality": a.modality,
            "status": a.status.value,
            "label": a.label.value if a.label else None,
            "confidence": a.confidence,
            "score": a.score,
            "cost_usd": a.cost_usd,
            "latency_ms": a.latency_ms,
            "created_at": a.created_at.isoformat(),
        }
        for a in investigation.analysis_results
    ]

    report_data = None
    if investigation.report:
        report_data = {
            "id": str(investigation.report.id),
            "title": investigation.report.title,
            "consensus_label": investigation.report.consensus_label.value,
            "confidence": investigation.report.confidence,
            "is_final": investigation.report.is_final,
        }

    return InvestigationDetailResponse(
        **investigation.__dict__,
        evidence=evidence_data,
        analysis_results=analysis_data,
        report=report_data,
    )


@router.patch("/{investigation_id}", response_model=InvestigationResponse)
async def update_investigation(
    investigation_id: UUID,
    investigation_update: InvestigationUpdate,
    current_user: User = Depends(require_permission("investigations:write")),
    db: AsyncSession = Depends(get_db),
):
    """Update investigation."""
    result = await db.execute(select(Investigation).where(Investigation.id == investigation_id))
    investigation = result.scalar_one_or_none()

    if not investigation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Investigation not found",
        )

    update_data = investigation_update.model_dump(exclude_unset=True)

    # Handle status transitions
    if "status" in update_data:
        old_status = investigation.status
        new_status = update_data["status"]

        if new_status == InvestigationStatus.IN_PROGRESS and old_status in (InvestigationStatus.CREATED, InvestigationStatus.QUEUED):
            investigation.started_at = datetime.now(timezone.utc)
        elif new_status in (InvestigationStatus.COMPLETED, InvestigationStatus.FAILED, InvestigationStatus.CANCELLED) and not investigation.completed_at:
            investigation.completed_at = datetime.now(timezone.utc)

    for field, value in update_data.items():
        setattr(investigation, field, value)

    await db.commit()
    await db.refresh(investigation)
    return investigation


@router.delete("/{investigation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_investigation(
    investigation_id: UUID,
    current_user: User = Depends(require_permission("investigations:delete")),
    db: AsyncSession = Depends(get_db),
):
    """Delete investigation."""
    result = await db.execute(select(Investigation).where(Investigation.id == investigation_id))
    investigation = result.scalar_one_or_none()

    if not investigation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Investigation not found",
        )

    # Only allow deletion if not in progress
    if investigation.status == InvestigationStatus.IN_PROGRESS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete investigation in progress",
        )

    await db.delete(investigation)
    await db.commit()


@router.post("/{investigation_id}/evidence", response_model=EvidenceResponse, status_code=status.HTTP_201_CREATED)
async def upload_evidence(
    investigation_id: UUID,
    file: UploadFile = File(...),
    evidence_type: EvidenceType = Form(...),
    metadata: Optional[str] = Form(None),
    current_user: User = Depends(require_permission("investigations:write")),
    db: AsyncSession = Depends(get_db),
):
    """Upload evidence file."""
    result = await db.execute(select(Investigation).where(Investigation.id == investigation_id))
    investigation = result.scalar_one_or_none()

    if not investigation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Investigation not found",
        )

    # Read file content
    content = await file.read()
    size_bytes = len(content)

    # Calculate SHA256
    import hashlib
    sha256_hash = hashlib.sha256(content).hexdigest()

    # TODO: Upload to MinIO/S3
    # For now, use placeholder
    storage_path = f"evidence/{investigation_id}/{sha256_hash}_{file.filename}"
    storage_bucket = "trustguard-evidence"

    import json
    metadata_dict = json.loads(metadata) if metadata else {}

    evidence = Evidence(
        investigation_id=investigation_id,
        filename=f"{sha256_hash}_{file.filename}",
        original_filename=file.filename,
        content_type=file.content_type or "application/octet-stream",
        size_bytes=size_bytes,
        storage_path=storage_path,
        storage_bucket=storage_bucket,
        sha256_hash=sha256_hash,
        evidence_type=evidence_type,
        metadata=metadata_dict,
    )
    db.add(evidence)

    # Update investigation evidence count
    investigation.evidence_count += 1

    await db.commit()
    await db.refresh(evidence)
    return evidence


@router.get("/{investigation_id}/evidence", response_model=List[EvidenceResponse])
async def list_evidence(
    investigation_id: UUID,
    current_user: User = Depends(require_permission("investigations:read")),
    db: AsyncSession = Depends(get_db),
):
    """List evidence for investigation."""
    result = await db.execute(
        select(Evidence).where(Evidence.investigation_id == investigation_id)
        .order_by(Evidence.uploaded_at.desc())
    )
    evidence = result.scalars().all()
    return evidence


@router.get("/{investigation_id}/analysis", response_model=List[AnalysisResultResponse])
async def list_analysis_results(
    investigation_id: UUID,
    current_user: User = Depends(require_permission("investigations:read")),
    db: AsyncSession = Depends(get_db),
):
    """List analysis results for investigation."""
    result = await db.execute(
        select(AnalysisResult).where(AnalysisResult.investigation_id == investigation_id)
        .order_by(AnalysisResult.created_at.desc())
    )
    analysis = result.scalars().all()
    return analysis


@router.get("/{investigation_id}/report", response_model=ReportResponse)
async def get_report(
    investigation_id: UUID,
    current_user: User = Depends(require_permission("investigations:read")),
    db: AsyncSession = Depends(get_db),
):
    """Get investigation report."""
    result = await db.execute(
        select(Report).where(Report.investigation_id == investigation_id)
    )
    report = result.scalar_one_or_none()

    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found",
        )

    return report