"""Project model."""
from datetime import datetime
from enum import Enum as PyEnum
from typing import TYPE_CHECKING

from sqlalchemy import Enum as SQLEnum, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .asset import Asset
    from .character import Character
    from .script import Scene
    from .script import Script
    from .timeline import Timeline
    from .user import User


class ProjectStatus(str, PyEnum):
    """Project status enum."""
    DRAFT = "draft"
    RESEARCHING = "researching"
    GENERATING_SCRIPT = "generating_script"
    GENERATING_ASSETS = "generating_assets"
    EDITING = "editing"
    RENDERING = "rendering"
    COMPLETED = "completed"
    FAILED = "failed"


class VideoCategory(str, PyEnum):
    """Video category enum."""
    EXPLAINER = "explainer"
    TUTORIAL = "tutorial"
    CARTOON = "cartoon"
    ANIMATION = "animation"
    HISTORY = "history"
    DOCUMENTARY = "documentary"
    BOOK_SUMMARY = "book_summary"
    PRODUCT = "product"
    SOCIAL_MEDIA = "social_media"
    CORPORATE = "corporate"
    STORYTELLING = "storytelling"
    NEWS = "news"


class ImageStyle(str, PyEnum):
    """Image style enum."""
    REALISTIC = "realistic"
    THREE_D_ANIMATION = "3d_animation"
    TWO_D_CARTOON = "2d_cartoon"
    ANIME = "anime"
    HAND_DRAWN = "hand_drawn"
    SKETCH = "sketch"
    MINIMALIST = "minimalist"
    FLAT = "flat"
    CINEMATIC = "cinematic"
    VINTAGE = "vintage"
    WATERCOLOR = "watercolor"
    ARTISTIC = "artistic"


class Project(Base):
    """Project model."""

    __tablename__ = "projects"

    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    topic: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Status and category
    status: Mapped[ProjectStatus] = mapped_column(
        SQLEnum(ProjectStatus), default=ProjectStatus.DRAFT, nullable=False
    )
    category: Mapped[VideoCategory | None] = mapped_column(SQLEnum(VideoCategory), nullable=True)
    
    # Settings
    aspect_ratio: Mapped[str] = mapped_column(String(10), default="16:9")
    resolution: Mapped[str] = mapped_column(String(10), default="1080p")
    duration: Mapped[int] = mapped_column(Integer, default=60)  # in seconds
    scene_count: Mapped[int] = mapped_column(Integer, default=5)
    image_style: Mapped[str] = mapped_column(String(50), default="realistic")
    frame_rate: Mapped[int] = mapped_column(Integer, default=30)
    
    # Thumbnail
    thumbnail_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    
    # Additional settings stored as JSON
    settings: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    
    # Metadata
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="projects")
    script: Mapped["Script | None"] = relationship(
        "Script", back_populates="project", uselist=False, lazy="selectin"
    )
    scenes: Mapped[list["Scene"]] = relationship(
        "Scene", back_populates="project", lazy="selectin"
    )
    characters: Mapped[list["Character"]] = relationship(
        "Character", back_populates="project", lazy="selectin"
    )
    assets: Mapped[list["Asset"]] = relationship(
        "Asset", back_populates="project", lazy="selectin"
    )
    timeline: Mapped["Timeline | None"] = relationship(
        "Timeline", back_populates="project", uselist=False, lazy="selectin"
    )
