"""Organization management endpoints."""
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel, Field
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.security import get_current_active_user, require_permission
from app.models.user import User, Organization, OrganizationMember, UserRole
from app.models.agent import Department

router = APIRouter()


# Schemas
class OrganizationCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    slug: Optional[str] = Field(None, min_length=1, max_length=50, pattern=r"^[a-z0-9-]+$")
    description: Optional[str] = None
    settings: Optional[dict] = None


class OrganizationUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    settings: Optional[dict] = None
    is_active: Optional[bool] = None


class OrganizationResponse(BaseModel):
    id: UUID
    name: str
    slug: str
    description: Optional[str]
    settings: dict
    is_active: bool
    owner_id: UUID
    created_at: str
    updated_at: str
    member_count: int = 0

    class Config:
        from_attributes = True


class OrganizationDetailResponse(OrganizationResponse):
    members: List[dict] = []
    departments: List[dict] = []


@router.get("", response_model=List[OrganizationResponse])
async def list_organizations(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """List organizations user belongs to."""
    result = await db.execute(
        select(Organization)
        .join(OrganizationMember)
        .where(OrganizationMember.user_id == current_user.id, Organization.is_active == True)
        .offset(skip)
        .limit(limit)
        .order_by(Organization.created_at.desc())
    )
    organizations = result.scalars().all()

    # Add member counts
    org_responses = []
    for org in organizations:
        member_result = await db.execute(
            select(func.count(OrganizationMember.id)).where(OrganizationMember.organization_id == org.id)
        )
        member_count = member_result.scalar() or 0

        org_responses.append(OrganizationResponse(
            **org.__dict__,
            member_count=member_count,
        ))

    return org_responses


@router.post("", response_model=OrganizationResponse, status_code=status.HTTP_201_CREATED)
async def create_organization(
    org_create: OrganizationCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new organization."""
    # Generate slug if not provided
    slug = org_create.slug
    if not slug:
        slug = org_create.name.lower().replace(" ", "-")[:50]
        # Remove special chars
        import re
        slug = re.sub(r"[^a-z0-9-]", "", slug)

    # Ensure unique slug
    result = await db.execute(select(Organization).where(Organization.slug == slug))
    if result.scalar_one_or_none():
        slug = f"{slug}-{current_user.id.hex[:8]}"

    organization = Organization(
        name=org_create.name,
        slug=slug,
        description=org_create.description,
        settings=org_create.settings or {},
        owner_id=current_user.id,
    )
    db.add(organization)
    await db.flush()

    # Add creator as owner
    membership = OrganizationMember(
        user_id=current_user.id,
        organization_id=organization.id,
        role=UserRole.ORG_ADMIN,
    )
    db.add(membership)

    # Create default departments
    default_departments = [
        ("Engineering", "engineering", "Technical development and ML"),
        ("Security", "security", "Security research and operations"),
        ("Product", "product", "Product management and design"),
        ("Marketing", "marketing", "Growth and content"),
        ("Operations", "operations", "Finance, HR, legal"),
    ]

    for name, slug_prefix, desc in default_departments:
        dept = Department(
            organization_id=organization.id,
            name=name,
            slug=slug_prefix,
            description=desc,
            color=f"#{hash(name) % 0xFFFFFF:06x}",
        )
        db.add(dept)

    await db.commit()
    await db.refresh(organization)

    return OrganizationResponse(
        **organization.__dict__,
        member_count=1,
    )


@router.get("/{organization_id}", response_model=OrganizationDetailResponse)
async def get_organization(
    organization_id: UUID,
    current_user: User = Depends(require_permission("org:read")),
    db: AsyncSession = Depends(get_db),
):
    """Get organization details."""
    result = await db.execute(
        select(Organization)
        .options(selectinload(Organization.departments))
        .where(Organization.id == organization_id)
    )
    organization = result.scalar_one_or_none()

    if not organization:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found",
        )

    # Get members
    result = await db.execute(
        select(OrganizationMember)
        .options(selectinload(OrganizationMember.user))
        .where(OrganizationMember.organization_id == organization_id)
    )
    members = result.scalars().all()

    member_data = [
        {
            "id": str(m.id),
            "user_id": str(m.user_id),
            "role": m.role.value,
            "joined_at": m.joined_at.isoformat(),
            "user": {
                "id": str(m.user.id),
                "email": m.user.email,
                "full_name": m.user.full_name,
                "avatar_url": m.user.avatar_url,
            },
        }
        for m in members
    ]

    # Get departments
    dept_data = [
        {
            "id": str(d.id),
            "name": d.name,
            "slug": d.slug,
            "description": d.description,
            "color": d.color,
            "agent_count": 0,  # TODO: count agents
        }
        for d in organization.departments
    ]

    return OrganizationDetailResponse(
        **organization.__dict__,
        member_count=len(members),
        members=member_data,
        departments=dept_data,
    )


@router.patch("/{organization_id}", response_model=OrganizationResponse)
async def update_organization(
    organization_id: UUID,
    org_update: OrganizationUpdate,
    current_user: User = Depends(require_permission("org:write")),
    db: AsyncSession = Depends(get_db),
):
    """Update organization."""
    result = await db.execute(select(Organization).where(Organization.id == organization_id))
    organization = result.scalar_one_or_none()

    if not organization:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found",
        )

    # Check slug uniqueness if changing
    if org_update.slug and org_update.slug != organization.slug:
        result = await db.execute(select(Organization).where(Organization.slug == org_update.slug))
        if result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Slug already in use",
            )

    update_data = org_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(organization, field, value)

    await db.commit()
    await db.refresh(organization)

    return OrganizationResponse(**organization.__dict__)


@router.delete("/{organization_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_organization(
    organization_id: UUID,
    current_user: User = Depends(require_permission("org:delete")),
    db: AsyncSession = Depends(get_db),
):
    """Delete organization (soft delete - mark inactive)."""
    result = await db.execute(select(Organization).where(Organization.id == organization_id))
    organization = result.scalar_one_or_none()

    if not organization:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found",
        )

    # Only owner can delete
    if organization.owner_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the owner can delete the organization",
        )

    organization.is_active = False
    await db.commit()


@router.post("/{organization_id}/switch", response_model=dict)
async def switch_organization(
    organization_id: UUID,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Switch current organization context (returns new access token)."""
    # Verify membership
    result = await db.execute(
        select(OrganizationMember).where(
            OrganizationMember.organization_id == organization_id,
            OrganizationMember.user_id == current_user.id,
        )
    )
    membership = result.scalar_one_or_none()

    if not membership:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a member of this organization",
        )

    result = await db.execute(select(Organization).where(Organization.id == organization_id))
    organization = result.scalar_one_or_none()

    if not organization or not organization.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found",
        )

    # Create new token with organization context
    from app.core.security import create_access_token
    access_token = create_access_token(subject=current_user.id, organization_id=organization_id)

    return {
        "access_token": access_token,
        "organization": {
            "id": str(organization.id),
            "name": organization.name,
            "slug": organization.slug,
        },
    }