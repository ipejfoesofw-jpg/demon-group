"""Marketing endpoints."""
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
from app.models.marketing import (
    Campaign, MarketingTask, MarketingContent, VideoProject, VideoScene,
    MarketingSkill, MarketingWorkspace, CampaignStatus, MarketingTaskStatus,
    ContentType, ChannelType
)

router = APIRouter()


# Schemas
class CampaignCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    objective: str = Field(..., min_length=1)
    target_audience: Optional[dict] = None
    key_messages: Optional[List[str]] = None
    positioning: Optional[str] = None
    budget_usd: float = Field(default=0.0, ge=0)
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None


class CampaignUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    objective: Optional[str] = None
    target_audience: Optional[dict] = None
    key_messages: Optional[List[str]] = None
    positioning: Optional[str] = None
    budget_usd: Optional[float] = Field(None, ge=0)
    status: Optional[CampaignStatus] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None


class CampaignResponse(BaseModel):
    id: UUID
    name: str
    description: Optional[str]
    objective: str
    target_audience: dict
    key_messages: List[str]
    positioning: Optional[str]
    status: CampaignStatus
    budget_usd: float
    spent_usd: float
    start_date: Optional[str]
    end_date: Optional[str]
    metrics: dict
    organization_id: UUID
    created_by: UUID
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class CampaignDetailResponse(CampaignResponse):
    tasks: List[dict] = []
    content: List[dict] = []


class MarketingTaskCreate(BaseModel):
    campaign_id: UUID
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    step_number: int = Field(..., ge=1)
    content_type: ContentType
    channels: List[ChannelType] = Field(default_factory=list)
    input_data: Optional[dict] = None
    assigned_agent_id: Optional[UUID] = None
    assigned_user_id: Optional[UUID] = None
    due_date: Optional[datetime] = None


class MarketingTaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    content_type: Optional[ContentType] = None
    channels: Optional[List[ChannelType]] = None
    input_data: Optional[dict] = None
    output_data: Optional[dict] = None
    deliverables: Optional[List[dict]] = None
    status: Optional[MarketingTaskStatus] = None
    assigned_agent_id: Optional[UUID] = None
    assigned_user_id: Optional[UUID] = None
    reviewer_id: Optional[UUID] = None
    review_notes: Optional[str] = None
    due_date: Optional[datetime] = None


class MarketingTaskResponse(BaseModel):
    id: UUID
    campaign_id: UUID
    title: str
    description: Optional[str]
    step_number: int
    content_type: ContentType
    channels: List[ChannelType]
    input_data: dict
    output_data: dict
    deliverables: List[dict]
    status: MarketingTaskStatus
    assigned_agent_id: Optional[UUID]
    assigned_user_id: Optional[UUID]
    reviewer_id: Optional[UUID]
    review_notes: Optional[str]
    approved_at: Optional[str]
    estimated_cost_usd: float
    actual_cost_usd: float
    tokens_used: int
    due_date: Optional[str]
    created_at: str
    started_at: Optional[str]
    completed_at: Optional[str]

    class Config:
        from_attributes = True


class MarketingContentCreate(BaseModel):
    campaign_id: UUID
    task_id: Optional[UUID] = None
    title: str = Field(..., min_length=1, max_length=255)
    content_type: ContentType
    channel: ChannelType
    body: str = Field(..., min_length=1)
    metadata: Optional[dict] = None


class MarketingContentUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    body: Optional[str] = None
    metadata: Optional[dict] = None
    is_published: Optional[bool] = None
    external_id: Optional[str] = None
    external_url: Optional[str] = None


class MarketingContentResponse(BaseModel):
    id: UUID
    campaign_id: UUID
    task_id: Optional[UUID]
    title: str
    content_type: ContentType
    channel: ChannelType
    body: str
    metadata: dict
    version: int
    is_published: bool
    published_at: Optional[str]
    external_id: Optional[str]
    external_url: Optional[str]
    views: int
    clicks: int
    conversions: int
    engagement_rate: float
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class VideoProjectCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    concept: str = Field(..., min_length=1)
    style_preset: str = "moves_group"
    color_palette: Optional[dict] = None
    use_pictograms: bool = True
    continuous_camera: bool = True
    voice_id: str
    voice_settings: Optional[dict] = None
    script: Optional[str] = None
    duration_seconds: Optional[int] = None
    aspect_ratio: str = "9:16"


class VideoProjectUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    concept: Optional[str] = None
    style_preset: Optional[str] = None
    color_palette: Optional[dict] = None
    use_pictograms: Optional[bool] = None
    continuous_camera: Optional[bool] = None
    voice_id: Optional[str] = None
    voice_settings: Optional[dict] = None
    script: Optional[str] = None
    script_version: Optional[int] = None
    status: Optional[str] = None
    duration_seconds: Optional[int] = None
    aspect_ratio: Optional[str] = None


class VideoProjectResponse(BaseModel):
    id: UUID
    title: str
    description: Optional[str]
    concept: str
    style_preset: str
    color_palette: dict
    use_pictograms: bool
    continuous_camera: bool
    voice_id: str
    voice_settings: dict
    script: Optional[str]
    script_version: int
    status: str
    duration_seconds: Optional[int]
    aspect_ratio: str
    output_path: Optional[str]
    thumbnail_path: Optional[str]
    estimated_cost_usd: float
    actual_cost_usd: float
    organization_id: UUID
    created_by: UUID
    created_at: str
    updated_at: str
    completed_at: Optional[str]

    class Config:
        from_attributes = True


class VideoSceneCreate(BaseModel):
    project_id: UUID
    scene_number: int = Field(..., ge=1)
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    narration: Optional[str] = None
    pictogram: Optional[str] = None
    animation: Optional[str] = None
    camera_move: Optional[str] = None
    start_time: float = Field(default=0.0, ge=0)
    duration: float = Field(default=0.0, ge=0)


class VideoSceneUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    narration: Optional[str] = None
    pictogram: Optional[str] = None
    animation: Optional[str] = None
    camera_move: Optional[str] = None
    start_time: Optional[float] = Field(None, ge=0)
    duration: Optional[float] = Field(None, ge=0)
    status: Optional[str] = None
    assets: Optional[List[dict]] = None


class VideoSceneResponse(BaseModel):
    id: UUID
    project_id: UUID
    scene_number: int
    title: str
    description: Optional[str]
    narration: Optional[str]
    pictogram: Optional[str]
    animation: Optional[str]
    camera_move: Optional[str]
    start_time: float
    duration: float
    assets: List[dict]
    status: str
    render_path: Optional[str]
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


# Campaigns
@router.get("/campaigns", response_model=List[CampaignResponse])
async def list_campaigns(
    organization_id: UUID = Query(...),
    status: Optional[CampaignStatus] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(require_permission("marketing:read")),
    db: AsyncSession = Depends(get_db),
):
    """List marketing campaigns."""
    query = select(Campaign).where(Campaign.organization_id == organization_id)

    if status:
        query = query.where(Campaign.status == status)

    query = query.offset(skip).limit(limit).order_by(Campaign.created_at.desc())
    result = await db.execute(query)
    campaigns = result.scalars().all()
    return campaigns


@router.post("/campaigns", response_model=CampaignResponse, status_code=status.HTTP_201_CREATED)
async def create_campaign(
    campaign_create: CampaignCreate,
    organization_id: UUID = Query(...),
    current_user: User = Depends(require_permission("marketing:write")),
    db: AsyncSession = Depends(get_db),
):
    """Create a new marketing campaign."""
    campaign = Campaign(
        organization_id=organization_id,
        created_by=current_user.id,
        name=campaign_create.name,
        description=campaign_create.description,
        objective=campaign_create.objective,
        target_audience=campaign_create.target_audience or {},
        key_messages=campaign_create.key_messages or [],
        positioning=campaign_create.positioning,
        budget_usd=campaign_create.budget_usd,
        start_date=campaign_create.start_date,
        end_date=campaign_create.end_date,
    )
    db.add(campaign)
    await db.commit()
    await db.refresh(campaign)
    return campaign


@router.get("/campaigns/{campaign_id}", response_model=CampaignDetailResponse)
async def get_campaign(
    campaign_id: UUID,
    current_user: User = Depends(require_permission("marketing:read")),
    db: AsyncSession = Depends(get_db),
):
    """Get campaign details."""
    result = await db.execute(
        select(Campaign)
        .options(
            selectinload(Campaign.tasks),
            selectinload(Campaign.content),
        )
        .where(Campaign.id == campaign_id)
    )
    campaign = result.scalar_one_or_none()

    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found",
        )

    tasks_data = [
        {
            "id": str(t.id),
            "title": t.title,
            "step_number": t.step_number,
            "content_type": t.content_type.value,
            "status": t.status.value,
            "assigned_agent_id": str(t.assigned_agent_id) if t.assigned_agent_id else None,
        }
        for t in campaign.tasks
    ]

    content_data = [
        {
            "id": str(c.id),
            "title": c.title,
            "content_type": c.content_type.value,
            "channel": c.channel.value,
            "is_published": c.is_published,
        }
        for c in campaign.content
    ]

    return CampaignDetailResponse(
        **campaign.__dict__,
        tasks=tasks_data,
        content=content_data,
    )


@router.patch("/campaigns/{campaign_id}", response_model=CampaignResponse)
async def update_campaign(
    campaign_id: UUID,
    campaign_update: CampaignUpdate,
    current_user: User = Depends(require_permission("marketing:write")),
    db: AsyncSession = Depends(get_db),
):
    """Update campaign."""
    result = await db.execute(select(Campaign).where(Campaign.id == campaign_id))
    campaign = result.scalar_one_or_none()

    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found",
        )

    update_data = campaign_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(campaign, field, value)

    await db.commit()
    await db.refresh(campaign)
    return campaign


# Tasks
@router.get("/campaigns/{campaign_id}/tasks", response_model=List[MarketingTaskResponse])
async def list_campaign_tasks(
    campaign_id: UUID,
    status: Optional[MarketingTaskStatus] = Query(None),
    current_user: User = Depends(require_permission("marketing:read")),
    db: AsyncSession = Depends(get_db),
):
    """List tasks for a campaign."""
    query = select(MarketingTask).where(MarketingTask.campaign_id == campaign_id)

    if status:
        query = query.where(MarketingTask.status == status)

    query = query.order_by(MarketingTask.step_number)
    result = await db.execute(query)
    tasks = result.scalars().all()
    return tasks


@router.post("/tasks", response_model=MarketingTaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    task_create: MarketingTaskCreate,
    current_user: User = Depends(require_permission("marketing:write")),
    db: AsyncSession = Depends(get_db),
):
    """Create a marketing task."""
    # Verify campaign
    result = await db.execute(select(Campaign).where(Campaign.id == task_create.campaign_id))
    campaign = result.scalar_one_or_none()
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found",
        )

    task = MarketingTask(
        campaign_id=task_create.campaign_id,
        title=task_create.title,
        description=task_create.description,
        step_number=task_create.step_number,
        content_type=task_create.content_type,
        channels=task_create.channels,
        input_data=task_create.input_data or {},
        output_data={},
        deliverables=[],
        assigned_agent_id=task_create.assigned_agent_id,
        assigned_user_id=task_create.assigned_user_id,
        due_date=task_create.due_date,
    )
    db.add(task)
    await db.commit()
    await db.refresh(task)
    return task


@router.patch("/tasks/{task_id}", response_model=MarketingTaskResponse)
async def update_task(
    task_id: UUID,
    task_update: MarketingTaskUpdate,
    current_user: User = Depends(require_permission("marketing:write")),
    db: AsyncSession = Depends(get_db),
):
    """Update marketing task."""
    result = await db.execute(select(MarketingTask).where(MarketingTask.id == task_id))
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

    # Handle approval
    if "status" in update_data and update_data["status"] == MarketingTaskStatus.APPROVED and old_status != MarketingTaskStatus.APPROVED:
        task.approved_at = datetime.now(timezone.utc)
        if task_update.reviewer_id:
            # Verify reviewer exists
            pass

    await db.commit()
    await db.refresh(task)
    return task


# Content
@router.get("/campaigns/{campaign_id}/content", response_model=List[MarketingContentResponse])
async def list_campaign_content(
    campaign_id: UUID,
    content_type: Optional[ContentType] = Query(None),
    channel: Optional[ChannelType] = Query(None),
    is_published: Optional[bool] = Query(None),
    current_user: User = Depends(require_permission("marketing:read")),
    db: AsyncSession = Depends(get_db),
):
    """List content for a campaign."""
    query = select(MarketingContent).where(MarketingContent.campaign_id == campaign_id)

    if content_type:
        query = query.where(MarketingContent.content_type == content_type)
    if channel:
        query = query.where(MarketingContent.channel == channel)
    if is_published is not None:
        query = query.where(MarketingContent.is_published == is_published)

    query = query.order_by(MarketingContent.created_at.desc())
    result = await db.execute(query)
    content = result.scalars().all()
    return content


@router.post("/content", response_model=MarketingContentResponse, status_code=status.HTTP_201_CREATED)
async def create_content(
    content_create: MarketingContentCreate,
    current_user: User = Depends(require_permission("marketing:write")),
    db: AsyncSession = Depends(get_db),
):
    """Create marketing content."""
    content = MarketingContent(
        campaign_id=content_create.campaign_id,
        task_id=content_create.task_id,
        title=content_create.title,
        content_type=content_create.content_type,
        channel=content_create.channel,
        body=content_create.body,
        metadata=content_create.metadata or {},
    )
    db.add(content)
    await db.commit()
    await db.refresh(content)
    return content


@router.patch("/content/{content_id}", response_model=MarketingContentResponse)
async def update_content(
    content_id: UUID,
    content_update: MarketingContentUpdate,
    current_user: User = Depends(require_permission("marketing:write")),
    db: AsyncSession = Depends(get_db),
):
    """Update marketing content."""
    result = await db.execute(select(MarketingContent).where(MarketingContent.id == content_id))
    content = result.scalar_one_or_none()

    if not content:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Content not found",
        )

    old_published = content.is_published
    update_data = content_update.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(content, field, value)

    # Handle publishing
    if "is_published" in update_data and update_data["is_published"] and not old_published:
        content.published_at = datetime.now(timezone.utc)
        content.version += 1

    await db.commit()
    await db.refresh(content)
    return content


# Video Projects
@router.get("/video-projects", response_model=List[VideoProjectResponse])
async def list_video_projects(
    organization_id: UUID = Query(...),
    status: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(require_permission("marketing:read")),
    db: AsyncSession = Depends(get_db),
):
    """List video projects."""
    query = select(VideoProject).where(VideoProject.organization_id == organization_id)

    if status:
        query = query.where(VideoProject.status == status)

    query = query.offset(skip).limit(limit).order_by(VideoProject.created_at.desc())
    result = await db.execute(query)
    projects = result.scalars().all()
    return projects


@router.post("/video-projects", response_model=VideoProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_video_project(
    project_create: VideoProjectCreate,
    organization_id: UUID = Query(...),
    current_user: User = Depends(require_permission("marketing:write")),
    db: AsyncSession = Depends(get_db),
):
    """Create a video project."""
    # Default color palette (Moves Group style)
    default_palette = {
        "primary": "#000000",
        "secondary": "#FFFFFF",
        "accent": "#00FFFF"
    }

    project = VideoProject(
        organization_id=organization_id,
        created_by=current_user.id,
        title=project_create.title,
        description=project_create.description,
        concept=project_create.concept,
        style_preset=project_create.style_preset,
        color_palette=project_create.color_palette or default_palette,
        use_pictograms=project_create.use_pictograms,
        continuous_camera=project_create.continuous_camera,
        voice_id=project_create.voice_id,
        voice_settings=project_create.voice_settings or {},
        script=project_create.script,
        duration_seconds=project_create.duration_seconds,
        aspect_ratio=project_create.aspect_ratio,
    )
    db.add(project)
    await db.commit()
    await db.refresh(project)
    return project


@router.get("/video-projects/{project_id}", response_model=VideoProjectResponse)
async def get_video_project(
    project_id: UUID,
    current_user: User = Depends(require_permission("marketing:read")),
    db: AsyncSession = Depends(get_db),
):
    """Get video project with scenes."""
    result = await db.execute(
        select(VideoProject)
        .options(selectinload(VideoProject.scenes))
        .where(VideoProject.id == project_id)
    )
    project = result.scalar_one_or_none()

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video project not found",
        )

    return project


@router.patch("/video-projects/{project_id}", response_model=VideoProjectResponse)
async def update_video_project(
    project_id: UUID,
    project_update: VideoProjectUpdate,
    current_user: User = Depends(require_permission("marketing:write")),
    db: AsyncSession = Depends(get_db),
):
    """Update video project."""
    result = await db.execute(select(VideoProject).where(VideoProject.id == project_id))
    project = result.scalar_one_or_none()

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video project not found",
        )

    update_data = project_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(project, field, value)

    if "script" in update_data:
        project.script_version += 1

    if "status" in update_data and update_data["status"] == "completed" and not project.completed_at:
        project.completed_at = datetime.now(timezone.utc)

    await db.commit()
    await db.refresh(project)
    return project


# Video Scenes
@router.get("/video-projects/{project_id}/scenes", response_model=List[VideoSceneResponse])
async def list_video_scenes(
    project_id: UUID,
    current_user: User = Depends(require_permission("marketing:read")),
    db: AsyncSession = Depends(get_db),
):
    """List scenes for a video project."""
    result = await db.execute(
        select(VideoScene).where(VideoScene.project_id == project_id)
        .order_by(VideoScene.scene_number)
    )
    scenes = result.scalars().all()
    return scenes


@router.post("/video-scenes", response_model=VideoSceneResponse, status_code=status.HTTP_201_CREATED)
async def create_video_scene(
    scene_create: VideoSceneCreate,
    current_user: User = Depends(require_permission("marketing:write")),
    db: AsyncSession = Depends(get_db),
):
    """Create a video scene."""
    # Verify project
    result = await db.execute(select(VideoProject).where(VideoProject.id == scene_create.project_id))
    project = result.scalar_one_or_none()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video project not found",
        )

    scene = VideoScene(
        project_id=scene_create.project_id,
        scene_number=scene_create.scene_number,
        title=scene_create.title,
        description=scene_create.description,
        narration=scene_create.narration,
        pictogram=scene_create.pictogram,
        animation=scene_create.animation,
        camera_move=scene_create.camera_move,
        start_time=scene_create.start_time,
        duration=scene_create.duration,
    )
    db.add(scene)
    await db.commit()
    await db.refresh(scene)
    return scene


@router.patch("/video-scenes/{scene_id}", response_model=VideoSceneResponse)
async def update_video_scene(
    scene_id: UUID,
    scene_update: VideoSceneUpdate,
    current_user: User = Depends(require_permission("marketing:write")),
    db: AsyncSession = Depends(get_db),
):
    """Update video scene."""
    result = await db.execute(select(VideoScene).where(VideoScene.id == scene_id))
    scene = result.scalar_one_or_none()

    if not scene:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scene not found",
        )

    update_data = scene_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(scene, field, value)

    await db.commit()
    await db.refresh(scene)
    return scene


# Marketing Skills
@router.get("/skills", response_model=List[dict])
async def list_marketing_skills(
    organization_id: Optional[UUID] = Query(None),
    current_user: User = Depends(require_permission("marketing:read")),
    db: AsyncSession = Depends(get_db),
):
    """List marketing skills."""
    query = select(MarketingSkill).where(MarketingSkill.is_active == True)

    if organization_id:
        query = query.where(
            (MarketingSkill.organization_id == organization_id) | (MarketingSkill.organization_id.is_(None))
        )
    else:
        query = query.where(MarketingSkill.organization_id.is_(None))

    query = query.order_by(MarketingSkill.name)
    result = await db.execute(query)
    skills = result.scalars().all()
    return [s.__dict__ for s in skills]


# Workspaces
@router.get("/workspaces", response_model=List[dict])
async def list_workspaces(
    organization_id: UUID = Query(...),
    campaign_id: Optional[UUID] = Query(None),
    current_user: User = Depends(require_permission("marketing:read")),
    db: AsyncSession = Depends(get_db),
):
    """List marketing workspaces."""
    query = select(MarketingWorkspace).where(MarketingWorkspace.organization_id == organization_id)

    if campaign_id:
        query = query.where(MarketingWorkspace.campaign_id == campaign_id)

    query = query.order_by(MarketingWorkspace.last_activity_at.desc())
    result = await db.execute(query)
    workspaces = result.scalars().all()
    return [w.__dict__ for w in workspaces]


@router.post("/workspaces", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_workspace(
    name: str = Query(...),
    description: Optional[str] = Query(None),
    campaign_id: Optional[UUID] = Query(None),
    content_id: Optional[UUID] = Query(None),
    organization_id: UUID = Query(...),
    current_user: User = Depends(require_permission("marketing:write")),
    db: AsyncSession = Depends(get_db),
):
    """Create a marketing workspace."""
    workspace = MarketingWorkspace(
        organization_id=organization_id,
        created_by=current_user.id,
        name=name,
        description=description,
        campaign_id=campaign_id,
        content_id=content_id,
        collaborators=[{"user_id": str(current_user.id), "role": "owner", "permissions": ["read", "write", "admin"]}],
        state={},
    )
    db.add(workspace)
    await db.commit()
    await db.refresh(workspace)
    return workspace.__dict__