"""Agent management endpoints."""
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel, Field
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.security import get_current_active_user, require_permission
from app.models.user import User
from app.models.agent import Agent, Department, AgentSkill, AgentStatus
from app.models.skill import Skill

router = APIRouter()


# Schemas
class AgentCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    department_id: UUID
    role: str = Field(..., min_length=1, max_length=100)
    system_prompt: str = Field(..., min_length=1)
    model: str = Field(default="claude-3-5-sonnet-20241022")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(default=4096, ge=1, le=100000)
    avatar_config: Optional[dict] = None
    capabilities: Optional[List[str]] = None


class AgentUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    role: Optional[str] = Field(None, min_length=1, max_length=100)
    system_prompt: Optional[str] = None
    model: Optional[str] = None
    temperature: Optional[float] = Field(None, ge=0.0, le=2.0)
    max_tokens: Optional[int] = Field(None, ge=1, le=100000)
    avatar_config: Optional[dict] = None
    capabilities: Optional[List[str]] = None
    status: Optional[AgentStatus] = None
    is_active: Optional[bool] = None


class AgentResponse(BaseModel):
    id: UUID
    name: str
    description: Optional[str]
    department_id: UUID
    role: str
    system_prompt: str
    model: str
    temperature: float
    max_tokens: int
    avatar_config: dict
    capabilities: List[str]
    status: AgentStatus
    is_active: bool
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class AgentDetailResponse(AgentResponse):
    skills: List[dict] = []
    department: Optional[dict] = None
    task_count: int = 0


class AgentSkillAssign(BaseModel):
    skill_id: UUID
    configuration: Optional[dict] = None


class DepartmentCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    slug: str = Field(..., min_length=1, max_length=50, pattern=r"^[a-z0-9-]+$")
    description: Optional[str] = None
    color: Optional[str] = Field(None, pattern=r"^#[0-9a-fA-F]{6}$")
    icon: Optional[str] = None


class DepartmentUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    color: Optional[str] = Field(None, pattern=r"^#[0-9a-fA-F]{6}$")
    icon: Optional[str] = None
    is_active: Optional[bool] = None


class DepartmentResponse(BaseModel):
    id: UUID
    name: str
    slug: str
    description: Optional[str]
    color: str
    icon: Optional[str]
    is_active: bool
    organization_id: UUID
    created_at: str
    updated_at: str
    agent_count: int = 0

    class Config:
        from_attributes = True


@router.get("", response_model=List[AgentResponse])
async def list_agents(
    organization_id: UUID = Query(...),
    department_id: Optional[UUID] = Query(None),
    status: Optional[AgentStatus] = Query(None),
    is_active: Optional[bool] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(require_permission("agents:read")),
    db: AsyncSession = Depends(get_db),
):
    """List agents in organization."""
    query = select(Agent).where(Agent.organization_id == organization_id)

    if department_id:
        query = query.where(Agent.department_id == department_id)
    if status:
        query = query.where(Agent.status == status)
    if is_active is not None:
        query = query.where(Agent.is_active == is_active)

    query = query.offset(skip).limit(limit).order_by(Agent.created_at.desc())
    result = await db.execute(query)
    agents = result.scalars().all()
    return agents


@router.post("", response_model=AgentResponse, status_code=status.HTTP_201_CREATED)
async def create_agent(
    agent_create: AgentCreate,
    organization_id: UUID = Query(...),
    current_user: User = Depends(require_permission("agents:write")),
    db: AsyncSession = Depends(get_db),
):
    """Create a new agent."""
    # Verify department belongs to organization
    result = await db.execute(
        select(Department).where(
            Department.id == agent_create.department_id,
            Department.organization_id == organization_id,
        )
    )
    department = result.scalar_one_or_none()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found in this organization",
        )

    agent = Agent(
        organization_id=organization_id,
        department_id=agent_create.department_id,
        name=agent_create.name,
        description=agent_create.description,
        role=agent_create.role,
        system_prompt=agent_create.system_prompt,
        model=agent_create.model,
        temperature=agent_create.temperature,
        max_tokens=agent_create.max_tokens,
        avatar_config=agent_create.avatar_config or {},
        capabilities=agent_create.capabilities or [],
    )
    db.add(agent)
    await db.commit()
    await db.refresh(agent)
    return agent


# Departments - Must be defined BEFORE /{agent_id} routes to avoid route conflicts
@router.get("/departments", response_model=List[DepartmentResponse])
async def list_departments(
    organization_id: UUID = Query(...),
    current_user: User = Depends(require_permission("agents:read")),
    db: AsyncSession = Depends(get_db),
):
    """List departments in organization."""
    result = await db.execute(
        select(Department).where(Department.organization_id == organization_id)
        .order_by(Department.name)
    )
    departments = result.scalars().all()

    dept_responses = []
    for dept in departments:
        result = await db.execute(
            select(func.count(Agent.id)).where(Agent.department_id == dept.id, Agent.is_active == True)
        )
        agent_count = result.scalar() or 0

        dept_responses.append(DepartmentResponse(
            **dept.__dict__,
            agent_count=agent_count,
        ))

    return dept_responses


@router.post("/departments", response_model=DepartmentResponse, status_code=status.HTTP_201_CREATED)
async def create_department(
    dept_create: DepartmentCreate,
    organization_id: UUID = Query(...),
    current_user: User = Depends(require_permission("agents:write")),
    db: AsyncSession = Depends(get_db),
):
    """Create a new department."""
    # Check slug uniqueness
    result = await db.execute(
        select(Department).where(
            Department.organization_id == organization_id,
            Department.slug == dept_create.slug,
        )
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Department slug already exists in this organization",
        )

    department = Department(
        organization_id=organization_id,
        name=dept_create.name,
        slug=dept_create.slug,
        description=dept_create.description,
        color=dept_create.color or f"#{hash(dept_create.name) % 0xFFFFFF:06x}",
        icon=dept_create.icon,
    )
    db.add(department)
    await db.commit()
    await db.refresh(department)
    return department


@router.patch("/departments/{department_id}", response_model=DepartmentResponse)
async def update_department(
    department_id: UUID,
    dept_update: DepartmentUpdate,
    current_user: User = Depends(require_permission("agents:write")),
    db: AsyncSession = Depends(get_db),
):
    """Update department."""
    result = await db.execute(select(Department).where(Department.id == department_id))
    department = result.scalar_one_or_none()

    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found",
        )

    update_data = dept_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(department, field, value)

    await db.commit()
    await db.refresh(department)
    return department


@router.get("/{agent_id}", response_model=AgentDetailResponse)
async def get_agent(
    agent_id: UUID,
    current_user: User = Depends(require_permission("agents:read")),
    db: AsyncSession = Depends(get_db),
):
    """Get agent details."""
    result = await db.execute(
        select(Agent)
        .options(selectinload(Agent.department), selectinload(Agent.skills).selectinload(AgentSkill.skill))
        .where(Agent.id == agent_id)
    )
    agent = result.scalar_one_or_none()

    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found",
        )

    # Get skills
    skills_data = [
        {
            "id": str(as_.skill_id),
            "name": as_.skill.name,
            "version": as_.skill_version,
            "configuration": as_.configuration,
            "installed_at": as_.installed_at.isoformat(),
        }
        for as_ in agent.skills
    ]

    # Get task count
    from app.models.task import Task
    result = await db.execute(
        select(func.count(Task.id)).where(Task.assigned_agent_id == agent_id)
    )
    task_count = result.scalar() or 0

    return AgentDetailResponse(
        **agent.__dict__,
        skills=skills_data,
        department={
            "id": str(agent.department.id),
            "name": agent.department.name,
            "slug": agent.department.slug,
            "color": agent.department.color,
        } if agent.department else None,
        task_count=task_count,
    )


@router.patch("/{agent_id}", response_model=AgentResponse)
async def update_agent(
    agent_id: UUID,
    agent_update: AgentUpdate,
    current_user: User = Depends(require_permission("agents:write")),
    db: AsyncSession = Depends(get_db),
):
    """Update agent."""
    result = await db.execute(select(Agent).where(Agent.id == agent_id))
    agent = result.scalar_one_or_none()

    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found",
        )

    update_data = agent_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(agent, field, value)

    await db.commit()
    await db.refresh(agent)
    return agent


@router.delete("/{agent_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_agent(
    agent_id: UUID,
    current_user: User = Depends(require_permission("agents:delete")),
    db: AsyncSession = Depends(get_db),
):
    """Delete agent (soft delete - mark inactive)."""
    result = await db.execute(select(Agent).where(Agent.id == agent_id))
    agent = result.scalar_one_or_none()

    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found",
        )

    agent.is_active = False
    agent.status = AgentStatus.OFFLINE
    await db.commit()


@router.post("/{agent_id}/skills", response_model=dict, status_code=status.HTTP_201_CREATED)
async def assign_skill(
    agent_id: UUID,
    skill_assign: AgentSkillAssign,
    current_user: User = Depends(require_permission("agents:write")),
    db: AsyncSession = Depends(get_db),
):
    """Assign skill to agent."""
    result = await db.execute(select(Agent).where(Agent.id == agent_id))
    agent = result.scalar_one_or_none()

    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found",
        )

    result = await db.execute(select(Skill).where(Skill.id == skill_assign.skill_id))
    skill = result.scalar_one_or_none()

    if not skill:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Skill not found",
        )

    # Check if already assigned
    result = await db.execute(
        select(AgentSkill).where(
            AgentSkill.agent_id == agent_id,
            AgentSkill.skill_id == skill_assign.skill_id,
        )
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Skill already assigned to agent",
        )

    agent_skill = AgentSkill(
        agent_id=agent_id,
        skill_id=skill_assign.skill_id,
        skill_version=skill.current_version,
        configuration=skill_assign.configuration or {},
    )
    db.add(agent_skill)
    await db.commit()

    return {"message": "Skill assigned successfully", "agent_skill_id": str(agent_skill.id)}


@router.delete("/{agent_id}/skills/{skill_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_skill(
    agent_id: UUID,
    skill_id: UUID,
    current_user: User = Depends(require_permission("agents:write")),
    db: AsyncSession = Depends(get_db),
):
    """Remove skill from agent."""
    result = await db.execute(
        select(AgentSkill).where(
            AgentSkill.agent_id == agent_id,
            AgentSkill.skill_id == skill_id,
        )
    )
    agent_skill = result.scalar_one_or_none()

    if not agent_skill:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Skill not assigned to agent",
        )

    await db.delete(agent_skill)
    await db.commit()