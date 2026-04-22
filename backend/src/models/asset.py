"""Asset model."""
from enum import Enum as PyEnum
from typing import TYPE_CHECKING

from sqlalchemy import Enum, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .project import Project
    from .scene import Scene


class AssetType(str, PyEnum):
    """Asset type enum."""
    IMAGE = "image"
    VIDEO = "video"
    AUDIO = "audio"
    MUSIC = "music"
    SFX = "sfx"
    VOICE = "voice"
    FONT = "font"
    EFFECT = "effect"


class AssetSource(str, PyEnum):
    """Asset source enum."""
    GENERATED = "generated"
    UPLOADED = "uploaded"
    STOCK = "stock"


class Asset(Base):
    """Asset model."""

    __tablename__ = "assets"

    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id"), nullable=False)
    scene_id: Mapped[UUID | None] = mapped_column(ForeignKey("scenes.id"), nullable=True)
    
    # Basic info
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    type: Mapped[AssetType] = mapped_column(Enum(AssetType), nullable=False)
    source: Mapped[AssetSource] = mapped_column(Enum(AssetSource), nullable=False)
    
    # Files
    url: Mapped[str] = mapped_column(String(1000), nullable=False)
    thumbnail_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    local_path: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    
    # Media metadata
    duration: Mapped[float | None] = mapped_column(nullable=True)
    width: Mapped[int | None] = mapped_column(nullable=True)
    height: Mapped[int | None] = mapped_column(nullable=True)
    file_size: Mapped[int | None] = mapped_column(nullable=True)  # in bytes
    format: Mapped[str | None] = mapped_column(String(50), nullable=True)
    codec: Mapped[str | None] = mapped_column(String(50), nullable=True)
    bitrate: Mapped[int | None] = mapped_column(nullable=True)
    
    # For audio
    sample_rate: Mapped[int | None] = mapped_column(nullable=True)
    channels: Mapped[int | None] = mapped_column(nullable=True)
    
    # For video
    fps: Mapped[float | None] = mapped_column(nullable=True)
    
    # AI generation metadata
    ai_prompt: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_negative_prompt: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_model: Mapped[str | None] = mapped_column(String(100), nullable=True)
    ai_seed: Mapped[int | None] = mapped_column(nullable=True)
    
    # Additional metadata
    meta: Mapped[dict] = mapped_column(JSONB, default=dict)
    tags: Mapped[str] = mapped_column(Text, default="")
    
    # Relationships
    project: Mapped["Project"] = relationship("Project", back_populates="assets")
    scene: Mapped["Scene | None"] = relationship("Scene", back_populates="assets")
