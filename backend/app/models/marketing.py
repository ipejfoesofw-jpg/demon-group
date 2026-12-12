"""Marketing department models."""
import enum
from datetime import datetime, timezone
from typing import Optional, List, Dict, Any
from uuid import uuid4

from sqlalchemy import (
    String,
    Text,
    DateTime,
    ForeignKey,
    Enum as SQLEnum,
    Index,
    Integer,
    Float,
    JSON,
    ARRAY,
    Boolean,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class MarketingTaskStatus(str, enum.Enum):
    """Marketing task status."""
    PLANNED = "planned"
    IN_PROGRESS = "in_progress"
    REVIEW = "review"
    APPROVED = "approved"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class ContentType(str, enum.Enum):
    """Marketing content types."""
    BLOG_POST = "blog_post"
    LANDING_PAGE = "landing_page"
    EMAIL_SEQUENCE = "email_sequence"
    SOCIAL_POST = "social_post"
    AD_COPY = "ad_copy"
    VIDEO_SCRIPT = "video_script"
    CASE_STUDY = "case_study"
    WHITEPAPER = "whitepaper"
    PRESS_RELEASE = "press_release"
    NEWSLETTER = "newsletter"


class ChannelType(str, enum.Enum):
    """Distribution channels."""
    WEBSITE = "website"
    LINKEDIN = "linkedin"
    TWITTER = "twitter"
    FACEBOOK = "facebook"
    INSTAGRAM = "instagram"
    YOUTUBE = "youtube"
    EMAIL = "email"
    GOOGLE_ADS = "google_ads"
    LINKEDIN_ADS = "linkedin_ads"
    NEWSLETTER_PLATFORM = "newsletter_platform"


class CampaignStatus(str, enum.Enum):
    """Campaign status."""
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class Campaign(Base):
    """Marketing campaign."""
    __tablename__ = "marketing_campaigns"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    # Basic Info
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    objective: Mapped[str] = mapped_column(Text, nullable=False)

    # Ownership
    organization_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    created_by: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)

    # Strategy
    target_audience: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    key_messages: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    positioning: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Status
    status: Mapped[CampaignStatus] = mapped_column(SQLEnum(CampaignStatus), default=CampaignStatus.DRAFT, nullable=False)

    # Budget
    budget_usd: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    spent_usd: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    # Timeline
    start_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    end_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Metrics
    metrics: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    organization: Mapped["Organization"] = relationship()
    creator: Mapped["User"] = relationship()
    tasks: Mapped[List["MarketingTask"]] = relationship(back_populates="campaign", cascade="all, delete-orphan")
    content: Mapped[List["MarketingContent"]] = relationship(back_populates="campaign", cascade="all, delete-orphan")

    # Indexes
    __table_args__ = (
        Index("ix_marketing_campaigns_org_status", "organization_id", "status"),
        Index("ix_marketing_campaigns_dates", "start_date", "end_date"),
    )


class MarketingTask(Base):
    """Individual marketing task in workflow."""
    __tablename__ = "marketing_tasks"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    campaign_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("marketing_campaigns.id", ondelete="CASCADE"), nullable=False)

    # Task Info
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    step_number: Mapped[int] = mapped_column(Integer, nullable=False)

    # Assignment
    assigned_agent_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("agents.id", ondelete="SET NULL"), nullable=True)
    assigned_user_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    # Content
    content_type: Mapped[ContentType] = mapped_column(SQLEnum(ContentType), nullable=False)
    channels: Mapped[List[ChannelType]] = mapped_column(ARRAY(SQLEnum(ChannelType)), default=list, nullable=False)

    # Input/Output
    input_data: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    output_data: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    deliverables: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)

    # Status
    status: Mapped[MarketingTaskStatus] = mapped_column(SQLEnum(MarketingTaskStatus), default=MarketingTaskStatus.PLANNED, nullable=False)

    # Review
    reviewer_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    review_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    approved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Cost & Performance
    estimated_cost_usd: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    actual_cost_usd: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    tokens_used: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    due_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    campaign: Mapped["Campaign"] = relationship(back_populates="tasks")
    assigned_agent: Mapped[Optional["Agent"]] = relationship()
    assigned_user: Mapped[Optional["User"]] = relationship(foreign_keys="MarketingTask.assigned_user_id")
    reviewer: Mapped[Optional["User"]] = relationship(foreign_keys="MarketingTask.reviewer_id")

    # Indexes
    __table_args__ = (
        Index("ix_marketing_tasks_campaign_step", "campaign_id", "step_number"),
        Index("ix_marketing_tasks_agent_status", "assigned_agent_id", "status"),
    )


class MarketingContent(Base):
    """Marketing content piece."""
    __tablename__ = "marketing_content"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    campaign_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("marketing_campaigns.id", ondelete="CASCADE"), nullable=False)
    task_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("marketing_tasks.id", ondelete="SET NULL"), nullable=True)

    # Content
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content_type: Mapped[ContentType] = mapped_column(SQLEnum(ContentType), nullable=False)
    channel: Mapped[ChannelType] = mapped_column(SQLEnum(ChannelType), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    content_metadata: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)  # SEO, hashtags, etc.

    # Version
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    parent_content_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("marketing_content.id", ondelete="SET NULL"), nullable=True)

    # Status
    is_published: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    published_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    external_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)  # Platform post ID
    external_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Performance
    views: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    clicks: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    conversions: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    engagement_rate: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    campaign: Mapped["Campaign"] = relationship(back_populates="content")
    task: Mapped[Optional["MarketingTask"]] = relationship()
    parent: Mapped[Optional["MarketingContent"]] = relationship(remote_side=[id])
    children: Mapped[List["MarketingContent"]] = relationship(back_populates="parent")

    # Indexes
    __table_args__ = (
        Index("ix_marketing_content_campaign_type", "campaign_id", "content_type"),
        Index("ix_marketing_content_published", "is_published", "published_at"),
    )


class VideoProject(Base):
    """Video production project (Moves Group style)."""
    __tablename__ = "video_projects"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    # Basic Info
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    concept: Mapped[str] = mapped_column(Text, nullable=False)

    # Ownership
    organization_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    created_by: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)

    # Style Configuration (Moves Group)
    style_preset: Mapped[str] = mapped_column(String(50), default="moves_group", nullable=False)  # moves_group, custom
    color_palette: Mapped[Dict[str, str]] = mapped_column(JSON, default=lambda: {
        "primary": "#000000",  # Black
        "secondary": "#FFFFFF",  # White
        "accent": "#00FFFF"  # Cyan
    }, nullable=False)
    use_pictograms: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    continuous_camera: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Voice (ElevenLabs)
    voice_id: Mapped[str] = mapped_column(String(100), nullable=False)
    voice_settings: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    # Script
    script: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    script_version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    # Production
    status: Mapped[str] = mapped_column(String(50), default="scripting", nullable=False)  # scripting, storyboarding, production, post, review, approved
    duration_seconds: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    aspect_ratio: Mapped[str] = mapped_column(String(20), default="9:16", nullable=False)  # Reels/TikTok format

    # Output
    output_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    thumbnail_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Cost
    estimated_cost_usd: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    actual_cost_usd: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    organization: Mapped["Organization"] = relationship()
    creator: Mapped["User"] = relationship()
    scenes: Mapped[List["VideoScene"]] = relationship(back_populates="project", cascade="all, delete-orphan")

    # Indexes
    __table_args__ = (
        Index("ix_video_projects_org_status", "organization_id", "status"),
    )


class VideoScene(Base):
    """Individual scene in video project."""
    __tablename__ = "video_scenes"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    project_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("video_projects.id", ondelete="CASCADE"), nullable=False)

    # Scene Info
    scene_number: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    narration: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Visual
    pictogram: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)  # Icon/illustration reference
    animation: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)  # Animation type
    camera_move: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)  # Camera movement

    # Timing
    start_time: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    duration: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    # Assets
    assets: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)

    # Status
    status: Mapped[str] = mapped_column(String(50), default="planned", nullable=False)
    render_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    project: Mapped["VideoProject"] = relationship(back_populates="scenes")

    # Indexes
    __table_args__ = (
        Index("ix_video_scenes_project_number", "project_id", "scene_number"),
    )


class MarketingSkill(Base):
    """Marketing-specific skill (book-based)."""
    __tablename__ = "marketing_skills"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    # Identity
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    book_source: Mapped[str] = mapped_column(String(200), nullable=False)  # e.g., "The 22 Immutable Laws of Marketing"
    chapter: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)

    # Configuration
    description: Mapped[str] = mapped_column(Text, nullable=False)
    principles: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    frameworks: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    templates: Mapped[Dict[str, str]] = mapped_column(JSON, default=dict, nullable=False)

    # Application
    applicable_content_types: Mapped[List[ContentType]] = mapped_column(ARRAY(SQLEnum(ContentType)), default=list, nullable=False)
    applicable_stages: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)  # research, strategy, creation, review, optimization

    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Organization
    organization_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Indexes
    __table_args__ = (
        Index("ix_marketing_skills_org_active", "organization_id", "is_active"),
    )


class MarketingWorkspace(Base):
    """Marketing workspace for collaborative editing."""
    __tablename__ = "marketing_workspaces"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    # Basic Info
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Ownership
    organization_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    created_by: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)

    # Content
    content_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("marketing_content.id", ondelete="SET NULL"), nullable=True)
    campaign_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("marketing_campaigns.id", ondelete="SET NULL"), nullable=True)

    # Collaboration
    collaborators: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)  # user_id, role, permissions

    # State
    state: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)  # Editor state, cursor positions, etc.

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )
    last_activity_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    organization: Mapped["Organization"] = relationship()
    creator: Mapped["User"] = relationship()
    content: Mapped[Optional["MarketingContent"]] = relationship()
    campaign: Mapped[Optional["Campaign"]] = relationship()

    # Indexes
    __table_args__ = (
        Index("ix_marketing_workspaces_org_activity", "organization_id", "last_activity_at"),
    )