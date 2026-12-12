"""Skill management endpoints."""
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File
from pydantic import BaseModel, Field
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.security import get_current_active_user, require_permission
from app.models.user import User
from app.models.skill import Skill, SkillVersion, SkillInstallation, SkillCategory
from app.models.agent import Agent

router = APIRouter()


# Schemas
class SkillCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: str = Field(..., min_length=1)
    category: SkillCategory
    source_url: Optional[str] = None
    source_type: str = Field(default="github")
    tags: Optional[List[str]] = None
    required_permissions: Optional[List[str]] = None
    configuration_schema: Optional[dict] = None


class SkillUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    category: Optional[SkillCategory] = None
    tags: Optional[List[str]] = None
    required_permissions: Optional[List[str]] = None
    configuration_schema: Optional[dict] = None
    is_active: Optional[bool] = None
    is_public: Optional[bool] = None


class SkillResponse(BaseModel):
    id: UUID
    name: str
    description: str
    category: SkillCategory
    source_url: Optional[str]
    source_type: str
    tags: List[str]
    required_permissions: List[str]
    configuration_schema: dict
    is_active: bool
    is_public: bool
    current_version: Optional[str]
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class SkillDetailResponse(SkillResponse):
    versions: List[dict] = []
    installations: List[dict] = []
    security_scans: List[dict] = []


class SkillVersionCreate(BaseModel):
    version: str = Field(..., pattern=r"^\d+\.\d+\.\d+(-[a-zA-Z0-9]+)?$")
    changelog: Optional[str] = None
    code_path: str
    entry_point: str
    dependencies: Optional[dict] = None
    configuration_schema: Optional[dict] = None
    min_agent_version: Optional[str] = None


class SkillVersionResponse(BaseModel):
    id: UUID
    skill_id: UUID
    version: str
    changelog: Optional[str]
    code_path: str
    entry_point: str
    dependencies: dict
    configuration_schema: dict
    min_agent_version: Optional[str]
    security_scan_status: str
    security_scan_results: dict
    is_approved: bool
    approved_by: Optional[UUID]
    approved_at: Optional[str]
    created_at: str

    class Config:
        from_attributes = True


class SkillInstallRequest(BaseModel):
    agent_id: UUID
    version: Optional[str] = None
    configuration: Optional[dict] = None


class SkillInstallResponse(BaseModel):
    id: UUID
    skill_id: UUID
    agent_id: UUID
    version: str
    configuration: dict
    status: str
    installed_at: str

    class Config:
        from_attributes = True


@router.get("", response_model=List[SkillResponse])
async def list_skills(
    organization_id: Optional[UUID] = Query(None),
    category: Optional[SkillCategory] = Query(None),
    is_public: Optional[bool] = Query(None),
    search: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(require_permission("skills:read")),
    db: AsyncSession = Depends(get_db),
):
    """List available skills."""
    query = select(Skill).where(Skill.is_active == True)

    if organization_id:
        query = query.where(Skill.organization_id == organization_id)
    if category:
        query = query.where(Skill.category == category)
    if is_public is not None:
        query = query.where(Skill.is_public == is_public)
    if search:
        query = query.where(Skill.name.ilike(f"%{search}%") | Skill.description.ilike(f"%{search}%"))

    query = query.offset(skip).limit(limit).order_by(Skill.name)
    result = await db.execute(query)
    skills = result.scalars().all()
    return skills


@router.post("", response_model=SkillResponse, status_code=status.HTTP_201_CREATED)
async def create_skill(
    skill_create: SkillCreate,
    organization_id: UUID = Query(...),
    current_user: User = Depends(require_permission("skills:write")),
    db: AsyncSession = Depends(get_db),
):
    """Create a new skill."""
    skill = Skill(
        organization_id=organization_id,
        name=skill_create.name,
        description=skill_create.description,
        category=skill_create.category,
        source_url=skill_create.source_url,
        source_type=skill_create.source_type,
        tags=skill_create.tags or [],
        required_permissions=skill_create.required_permissions or [],
        configuration_schema=skill_create.configuration_schema or {},
    )
    db.add(skill)
    await db.commit()
    await db.refresh(skill)
    return skill


@router.get("/{skill_id}", response_model=SkillDetailResponse)
async def get_skill(
    skill_id: UUID,
    current_user: User = Depends(require_permission("skills:read")),
    db: AsyncSession = Depends(get_db),
):
    """Get skill details with versions and installations."""
    result = await db.execute(
        select(Skill)
        .options(
            selectinload(Skill.versions),
            selectinload(Skill.installations).selectinload(SkillInstallation.agent),
        )
        .where(Skill.id == skill_id)
    )
    skill = result.scalar_one_or_none()

    if not skill:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Skill not found",
        )

    versions_data = [
        {
            "id": str(v.id),
            "version": v.version,
            "changelog": v.changelog,
            "security_scan_status": v.security_scan_status,
            "is_approved": v.is_approved,
            "created_at": v.created_at.isoformat(),
        }
        for v in skill.versions
    ]

    installations_data = [
        {
            "id": str(i.id),
            "agent_id": str(i.agent_id),
            "agent_name": i.agent.name if i.agent else "Unknown",
            "version": i.version,
            "status": i.status,
            "installed_at": i.installed_at.isoformat(),
        }
        for i in skill.installations
    ]

    return SkillDetailResponse(
        **skill.__dict__,
        versions=versions_data,
        installations=installations_data,
        security_scans=[],  # TODO: add security scans
    )


@router.patch("/{skill_id}", response_model=SkillResponse)
async def update_skill(
    skill_id: UUID,
    skill_update: SkillUpdate,
    current_user: User = Depends(require_permission("skills:write")),
    db: AsyncSession = Depends(get_db),
):
    """Update skill metadata."""
    result = await db.execute(select(Skill).where(Skill.id == skill_id))
    skill = result.scalar_one_or_none()

    if not skill:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Skill not found",
        )

    update_data = skill_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(skill, field, value)

    await db.commit()
    await db.refresh(skill)
    return skill


@router.delete("/{skill_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_skill(
    skill_id: UUID,
    current_user: User = Depends(require_permission("skills:delete")),
    db: AsyncSession = Depends(get_db),
):
    """Delete skill (soft delete)."""
    result = await db.execute(select(Skill).where(Skill.id == skill_id))
    skill = result.scalar_one_or_none()

    if not skill:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Skill not found",
        )

    skill.is_active = False
    await db.commit()


@router.post("/{skill_id}/versions", response_model=SkillVersionResponse, status_code=status.HTTP_201_CREATED)
async def create_skill_version(
    skill_id: UUID,
    version_create: SkillVersionCreate,
    current_user: User = Depends(require_permission("skills:write")),
    db: AsyncSession = Depends(get_db),
):
    """Create a new skill version."""
    result = await db.execute(select(Skill).where(Skill.id == skill_id))
    skill = result.scalar_one_or_none()

    if not skill:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Skill not found",
        )

    # Check version uniqueness
    result = await db.execute(
        select(SkillVersion).where(
            SkillVersion.skill_id == skill_id,
            SkillVersion.version == version_create.version,
        )
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Version already exists",
        )

    version = SkillVersion(
        skill_id=skill_id,
        version=version_create.version,
        changelog=version_create.changelog,
        code_path=version_create.code_path,
        entry_point=version_create.entry_point,
        dependencies=version_create.dependencies or {},
        configuration_schema=version_create.configuration_schema or {},
        min_agent_version=version_create.min_agent_version,
        security_scan_status="pending",
    )
    db.add(version)

    # Update skill's current version
    skill.current_version = version_create.version

    await db.commit()
    await db.refresh(version)
    return version


@router.post("/{skill_id}/versions/{version_id}/scan", response_model=dict)
async def trigger_security_scan(
    skill_id: UUID,
    version_id: UUID,
    current_user: User = Depends(require_permission("skills:write")),
    db: AsyncSession = Depends(get_db),
):
    """Trigger security scan for a skill version."""
    result = await db.execute(
        select(SkillVersion).where(
            SkillVersion.id == version_id,
            SkillVersion.skill_id == skill_id,
        )
    )
    version = result.scalar_one_or_none()

    if not version:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Skill version not found",
        )

    # TODO: Trigger actual security scan (Bandit, Semgrep, OSV)
    # For now, update status
    version.security_scan_status = "scanning"
    await db.commit()

    return {"message": "Security scan triggered", "status": "scanning"}


@router.post("/{skill_id}/versions/{version_id}/approve", response_model=SkillVersionResponse)
async def approve_skill_version(
    skill_id: UUID,
    version_id: UUID,
    current_user: User = Depends(require_permission("skills:approve")),
    db: AsyncSession = Depends(get_db),
):
    """Approve a skill version after security review."""
    result = await db.execute(
        select(SkillVersion).where(
            SkillVersion.id == version_id,
            SkillVersion.skill_id == skill_id,
        )
    )
    version = result.scalar_one_or_none()

    if not version:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Skill version not found",
        )

    if version.security_scan_status != "passed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Security scan must pass before approval",
        )

    from datetime import datetime, timezone
    version.is_approved = True
    version.approved_by = current_user.id
    version.approved_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(version)
    return version


@router.post("/install", response_model=SkillInstallResponse, status_code=status.HTTP_201_CREATED)
async def install_skill(
    install_request: SkillInstallRequest,
    current_user: User = Depends(require_permission("skills:install")),
    db: AsyncSession = Depends(get_db),
):
    """Install skill on agent."""
    result = await db.execute(select(Agent).where(Agent.id == install_request.agent_id))
    agent = result.scalar_one_or_none()

    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found",
        )

    result = await db.execute(select(Skill).where(Skill.id == install_request.skill_id))
    skill = result.scalar_one_or_none()

    if not skill:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Skill not found",
        )

    # Get version to install
    if install_request.version:
        result = await db.execute(
            select(SkillVersion).where(
                SkillVersion.skill_id == skill.id,
                SkillVersion.version == install_request.version,
                SkillVersion.is_approved == True,
            )
        )
        version = result.scalar_one_or_none()
        if not version:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Approved version not found",
            )
    else:
        # Use current version
        result = await db.execute(
            select(SkillVersion).where(
                SkillVersion.skill_id == skill.id,
                SkillVersion.version == skill.current_version,
                SkillVersion.is_approved == True,
            )
        )
        version = result.scalar_one_or_none()
        if not version:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No approved version available",
            )

    # Check if already installed
    result = await db.execute(
        select(SkillInstallation).where(
            SkillInstallation.agent_id == agent.id,
            SkillInstallation.skill_id == skill.id,
        )
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Skill already installed on this agent",
        )

    installation = SkillInstallation(
        agent_id=agent.id,
        skill_id=skill.id,
        version=version.version,
        configuration=install_request.configuration or {},
        status="installed",
    )
    db.add(installation)
    await db.commit()
    await db.refresh(installation)
    return installation


@router.delete("/installations/{installation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def uninstall_skill(
    installation_id: UUID,
    current_user: User = Depends(require_permission("skills:install")),
    db: AsyncSession = Depends(get_db),
):
    """Uninstall skill from agent."""
    result = await db.execute(select(SkillInstallation).where(SkillInstallation.id == installation_id))
    installation = result.scalar_one_or_none()

    if not installation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Installation not found",
        )

    await db.delete(installation)
    await db.commit()