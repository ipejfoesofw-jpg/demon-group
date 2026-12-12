"""Task management endpoints."""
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
from app.models.task import Task, TaskAssignment, TaskEvent, TaskStatus, TaskPriority

router = APIRouter()


# Schemas
class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    task_type: str = Field(..., min_length=1, max_length=100)
    priority: TaskPriority = TaskPriority.NORMAL
    input_data: Optional[dict] = None
    assigned_agent_id: Optional[UUID] = None
    assigned_user_id: Optional[UUID] = None
    parent_task_id: Optional[UUID] = None
    depends_on_task_ids: Optional[List[UUID]] = None
    due_at: Optional[datetime] = None


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    priority: Optional[TaskPriority] = None
    input_data: Optional[dict] = None
    output_data: Optional[dict] = None
    status: Optional[TaskStatus] = None
    assigned_agent_id: Optional[UUID] = None
    assigned_user_id: Optional[UUID] = None
    due_at: Optional[datetime] = None


class TaskResponse(BaseModel):
    id: UUID
    title: str
    description: Optional[str]
    task_type: str
    priority: TaskPriority
    status: TaskStatus
    input_data: dict
    output_data: dict
    assigned_agent_id: Optional[UUID]
    assigned_user_id: Optional[UUID]
    parent_task_id: Optional[UUID]
    depends_on_task_ids: List[UUID]
    created_by: UUID
    organization_id: UUID
    due_at: Optional[datetime]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class TaskDetailResponse(TaskResponse):
    assignments: List[dict] = []
    events: List[dict] = []
    subtasks: List[dict] = []


class TaskAssign(BaseModel):
    agent_id: Optional[UUID] = None
    user_id: Optional[UUID] = None


class TaskEventCreate(BaseModel):
    event_type: str = Field(..., min_length=1, max_length=50)
    message: Optional[str] = None
    data: Optional[dict] = None


class TaskEventResponse(BaseModel):
    id: UUID
    task_id: UUID
    event_type: str
    message: Optional[str]
    data: dict
    created_by: Optional[UUID]
    created_at: str

    class Config:
        from_attributes = True


@router.get("", response_model=List[TaskResponse])
async def list_tasks(
    organization_id: UUID = Query(...),
    status: Optional[TaskStatus] = Query(None),
    task_type: Optional[str] = Query(None),
    assigned_agent_id: Optional[UUID] = Query(None),
    assigned_user_id: Optional[UUID] = Query(None),
    priority: Optional[TaskPriority] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(require_permission("tasks:read")),
    db: AsyncSession = Depends(get_db),
):
    """List tasks."""
    query = select(Task).where(Task.organization_id == organization_id)

    if status:
        query = query.where(Task.status == status)
    if task_type:
        query = query.where(Task.task_type == task_type)
    if assigned_agent_id:
        query = query.where(Task.assigned_agent_id == assigned_agent_id)
    if assigned_user_id:
        query = query.where(Task.assigned_user_id == assigned_user_id)
    if priority:
        query = query.where(Task.priority == priority)

    query = query.offset(skip).limit(limit).order_by(Task.created_at.desc())
    result = await db.execute(query)
    tasks = result.scalars().all()
    return tasks


@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    task_create: TaskCreate,
    organization_id: UUID = Query(...),
    current_user: User = Depends(require_permission("tasks:write")),
    db: AsyncSession = Depends(get_db),
):
    """Create a new task."""
    # Validate assigned agent/user if provided
    if task_create.assigned_agent_id:
        from app.models.agent import Agent
        result = await db.execute(
            select(Agent).where(
                Agent.id == task_create.assigned_agent_id,
                Agent.organization_id == organization_id,
            )
        )
        if not result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Agent not found in this organization",
            )

    if task_create.assigned_user_id:
        from app.models.user import OrganizationMember
        result = await db.execute(
            select(OrganizationMember).where(
                OrganizationMember.user_id == task_create.assigned_user_id,
                OrganizationMember.organization_id == organization_id,
            )
        )
        if not result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not a member of this organization",
            )

    # Validate parent task
    if task_create.parent_task_id:
        result = await db.execute(
            select(Task).where(
                Task.id == task_create.parent_task_id,
                Task.organization_id == organization_id,
            )
        )
        if not result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Parent task not found",
            )

    # Validate dependencies
    if task_create.depends_on_task_ids:
        result = await db.execute(
            select(Task.id).where(
                Task.id.in_(task_create.depends_on_task_ids),
                Task.organization_id == organization_id,
            )
        )
        found_ids = {row[0] for row in result.all()}
        missing = set(task_create.depends_on_task_ids) - found_ids
        if missing:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Dependency tasks not found: {missing}",
            )

    task = Task(
        organization_id=organization_id,
        created_by=current_user.id,
        title=task_create.title,
        description=task_create.description,
        task_type=task_create.task_type,
        priority=task_create.priority,
        input_data=task_create.input_data or {},
        output_data={},
        assigned_agent_id=task_create.assigned_agent_id,
        assigned_user_id=task_create.assigned_user_id,
        parent_task_id=task_create.parent_task_id,
        depends_on_task_ids=task_create.depends_on_task_ids or [],
        due_at=task_create.due_at,
    )
    db.add(task)
    await db.flush()

    # Create initial assignment if agent/user assigned
    if task_create.assigned_agent_id or task_create.assigned_user_id:
        assignment = TaskAssignment(
            task_id=task.id,
            agent_id=task_create.assigned_agent_id,
            user_id=task_create.assigned_user_id,
        )
        db.add(assignment)

    # Create event
    event = TaskEvent(
        task_id=task.id,
        event_type="created",
        message=f"Task created by {current_user.full_name}",
        created_by=current_user.id,
    )
    db.add(event)

    await db.commit()
    await db.refresh(task)
    return task


@router.get("/{task_id}", response_model=TaskDetailResponse)
async def get_task(
    task_id: UUID,
    current_user: User = Depends(require_permission("tasks:read")),
    db: AsyncSession = Depends(get_db),
):
    """Get task details."""
    result = await db.execute(
        select(Task)
        .options(
            selectinload(Task.assignments).selectinload(TaskAssignment.agent),
            selectinload(Task.assignments).selectinload(TaskAssignment.user),
            selectinload(Task.events).selectinload(TaskEvent.creator),
            selectinload(Task.subtasks),
        )
        .where(Task.id == task_id)
    )
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )

    assignments_data = [
        {
            "id": str(a.id),
            "agent_id": str(a.agent_id) if a.agent_id else None,
            "agent_name": a.agent.name if a.agent else None,
            "user_id": str(a.user_id) if a.user_id else None,
            "user_name": a.user.full_name if a.user else None,
            "assigned_at": a.assigned_at.isoformat(),
            "started_at": a.started_at.isoformat() if a.started_at else None,
            "completed_at": a.completed_at.isoformat() if a.completed_at else None,
        }
        for a in task.assignments
    ]

    events_data = [
        {
            "id": str(e.id),
            "event_type": e.event_type,
            "message": e.message,
            "data": e.data,
            "created_by": str(e.created_by) if e.created_by else None,
            "created_by_name": e.creator.full_name if e.creator else None,
            "created_at": e.created_at.isoformat(),
        }
        for e in task.events
    ]

    subtasks_data = [
        {
            "id": str(s.id),
            "title": s.title,
            "status": s.status.value,
            "task_type": s.task_type,
        }
        for s in task.subtasks
    ]

    return TaskDetailResponse(
        **task.__dict__,
        assignments=assignments_data,
        events=events_data,
        subtasks=subtasks_data,
    )


@router.patch("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: UUID,
    task_update: TaskUpdate,
    current_user: User = Depends(require_permission("tasks:write")),
    db: AsyncSession = Depends(get_db),
):
    """Update task."""
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )

    old_status = task.status
    update_data = task_update.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(task, field, value)

    # Handle status transitions
    if "status" in update_data and update_data["status"] != old_status:
        if update_data["status"] == TaskStatus.IN_PROGRESS and not task.started_at:
            task.started_at = datetime.now(timezone.utc)
        elif update_data["status"] in (TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED) and not task.completed_at:
            task.completed_at = datetime.now(timezone.utc)

        # Create event
        event = TaskEvent(
            task_id=task.id,
            event_type="status_changed",
            message=f"Status changed from {old_status.value} to {update_data['status'].value}",
            data={"old_status": old_status.value, "new_status": update_data["status"].value},
            created_by=current_user.id,
        )
        db.add(event)

    await db.commit()
    await db.refresh(task)
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: UUID,
    current_user: User = Depends(require_permission("tasks:delete")),
    db: AsyncSession = Depends(get_db),
):
    """Delete task (soft delete - mark cancelled)."""
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )

    task.status = TaskStatus.CANCELLED
    task.completed_at = datetime.now(timezone.utc)
    await db.commit()


@router.post("/{task_id}/assign", response_model=dict)
async def assign_task(
    task_id: UUID,
    assign: TaskAssign,
    current_user: User = Depends(require_permission("tasks:write")),
    db: AsyncSession = Depends(get_db),
):
    """Assign task to agent or user."""
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )

    if not assign.agent_id and not assign.user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Must provide agent_id or user_id",
        )

    # Validate agent
    if assign.agent_id:
        from app.models.agent import Agent
        result = await db.execute(
            select(Agent).where(
                Agent.id == assign.agent_id,
                Agent.organization_id == task.organization_id,
            )
        )
        if not result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Agent not found",
            )
        task.assigned_agent_id = assign.agent_id

    # Validate user
    if assign.user_id:
        from app.models.user import OrganizationMember
        result = await db.execute(
            select(OrganizationMember).where(
                OrganizationMember.user_id == assign.user_id,
                OrganizationMember.organization_id == task.organization_id,
            )
        )
        if not result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not a member of this organization",
            )
        task.assigned_user_id = assign.user_id

    # Create assignment record
    assignment = TaskAssignment(
        task_id=task.id,
        agent_id=assign.agent_id,
        user_id=assign.user_id,
    )
    db.add(assignment)

    # Create event
    assignee = "agent" if assign.agent_id else "user"
    event = TaskEvent(
        task_id=task.id,
        event_type="assigned",
        message=f"Task assigned to {assignee}",
        data={"agent_id": str(assign.agent_id) if assign.agent_id else None, "user_id": str(assign.user_id) if assign.user_id else None},
        created_by=current_user.id,
    )
    db.add(event)

    await db.commit()
    return {"message": "Task assigned successfully"}


@router.post("/{task_id}/events", response_model=TaskEventResponse, status_code=status.HTTP_201_CREATED)
async def add_task_event(
    task_id: UUID,
    event_create: TaskEventCreate,
    current_user: User = Depends(require_permission("tasks:write")),
    db: AsyncSession = Depends(get_db),
):
    """Add event to task."""
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )

    event = TaskEvent(
        task_id=task.id,
        event_type=event_create.event_type,
        message=event_create.message,
        data=event_create.data or {},
        created_by=current_user.id,
    )
    db.add(event)
    await db.commit()
    await db.refresh(event)
    return event