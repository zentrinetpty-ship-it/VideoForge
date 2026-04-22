"""Timeline model."""
from enum import Enum as PyEnum
from typing import TYPE_CHECKING

from sqlalchemy import Enum, Boolean, Float, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .project import Project


class TrackType(str, PyEnum):
    """Track type enum."""
    VOICE = "voice"
    MUSIC = "music"
    SFX = "sfx"
    VIDEO_MAIN = "video_main"
    VIDEO_BROLL = "video_broll"
    OVERLAY = "overlay"
    TEXT = "text"
    SHAPE = "shape"
    VFX = "vfx"


class BlendMode(str, PyEnum):
    """Blend mode enum."""
    NORMAL = "normal"
    MULTIPLY = "multiply"
    SCREEN = "screen"
    OVERLAY = "overlay"
    SOFT_LIGHT = "soft_light"
    HARD_LIGHT = "hard_light"
    COLOR_DODGE = "color_dodge"
    COLOR_BURN = "color_burn"
    DARKEN = "darken"
    LIGHTEN = "lighten"
    DIFFERENCE = "difference"
    EXCLUSION = "exclusion"
    HUE = "hue"
    SATURATION = "saturation"
    COLOR = "color"
    LUMINOSITY = "luminosity"


class Timeline(Base):
    """Timeline model."""

    __tablename__ = "timelines"

    project_id: Mapped[UUID] = mapped_column(
        ForeignKey("projects.id"), unique=True, nullable=False
    )
    duration: Mapped[float] = mapped_column(Float, default=60)
    settings: Mapped[dict] = mapped_column(JSONB, default=dict)
    version: Mapped[int] = mapped_column(Integer, default=1)
    
    # Relationships
    project: Mapped["Project"] = relationship("Project", back_populates="timeline")
    tracks: Mapped[list["Track"]] = relationship(
        "Track", back_populates="timeline", lazy="selectin"
    )


class Track(Base):
    """Timeline track model."""

    __tablename__ = "tracks"

    timeline_id: Mapped[UUID] = mapped_column(ForeignKey("timelines.id"), nullable=False)
    id: Mapped[str] = mapped_column(String(36), primary_key=True)  # String ID for frontend compatibility
    type: Mapped[TrackType] = mapped_column(Enum(TrackType), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    index: Mapped[int] = mapped_column(Integer, nullable=False)
    is_muted: Mapped[bool] = mapped_column(Boolean, default=False)
    is_solo: Mapped[bool] = mapped_column(Boolean, default=False)
    is_locked: Mapped[bool] = mapped_column(Boolean, default=False)
    volume: Mapped[float] = mapped_column(Float, default=1.0)
    
    # Relationships
    timeline: Mapped["Timeline"] = relationship("Timeline", back_populates="tracks")
    clips: Mapped[list["TimelineClip"]] = relationship(
        "TimelineClip", back_populates="track", lazy="selectin"
    )


class TimelineClip(Base):
    """Timeline clip model."""

    __tablename__ = "timeline_clips"

    track_id: Mapped[str] = mapped_column(ForeignKey("tracks.id"), nullable=False)
    asset_id: Mapped[UUID | None] = mapped_column(ForeignKey("assets.id"), nullable=True)
    scene_id: Mapped[UUID | None] = mapped_column(ForeignKey("scenes.id"), nullable=True)
    
    start_time: Mapped[float] = mapped_column(Float, nullable=False)
    end_time: Mapped[float] = mapped_column(Float, nullable=False)
    duration: Mapped[float] = mapped_column(Float, nullable=False)
    trim_start: Mapped[float] = mapped_column(Float, default=0)
    trim_end: Mapped[float] = mapped_column(Float, default=0)
    
    position_x: Mapped[float] = mapped_column(Float, default=0)
    position_y: Mapped[float] = mapped_column(Float, default=0)
    scale_x: Mapped[float] = mapped_column(Float, default=1)
    scale_y: Mapped[float] = mapped_column(Float, default=1)
    rotation: Mapped[float] = mapped_column(Float, default=0)
    opacity: Mapped[float] = mapped_column(Float, default=1)
    speed: Mapped[float] = mapped_column(Float, default=1)
    blend_mode: Mapped[BlendMode] = mapped_column(Enum(BlendMode), default=BlendMode.NORMAL)
    
    # JSON fields for complex data
    effects: Mapped[list[dict]] = mapped_column(JSONB, default=list)
    keyframes: Mapped[list[dict]] = mapped_column(JSONB, default=list)
    
    # Relationships
    track: Mapped["Track"] = relationship("Track", back_populates="clips")
