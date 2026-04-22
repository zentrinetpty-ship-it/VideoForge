"""Script and Scene models."""
from enum import Enum as PyEnum
from typing import TYPE_CHECKING

from sqlalchemy import Enum, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .asset import Asset
    from .project import Project


class Tone(str, PyEnum):
    """Script tone enum."""
    PROFESSIONAL = "professional"
    CASUAL = "casual"
    DRAMATIC = "dramatic"
    HUMOROUS = "humorous"
    INSPIRATIONAL = "inspirational"
    INFORMATIVE = "informative"
    PERSUASIVE = "persuasive"


class ShotType(str, PyEnum):
    """Camera shot type enum."""
    WIDE = "wide"
    MEDIUM = "medium"
    CLOSE_UP = "close_up"
    EXTREME_CLOSE_UP = "extreme_close_up"
    ESTABLISHING = "establishing"
    OVER_SHOULDER = "over_shoulder"
    POV = "pov"
    AERIAL = "aerial"
    INSERT = "insert"


class TransitionType(str, PyEnum):
    """Transition type enum."""
    CUT = "cut"
    FADE = "fade"
    DISSOLVE = "dissolve"
    SLIDE = "slide"
    WIPE = "wipe"
    ZOOM = "zoom"
    SPIN = "spin"
    FLIP = "flip"
    MORPH = "morph"
    PUSH = "push"


class SceneStatus(str, PyEnum):
    """Scene asset generation status."""
    PENDING = "pending"
    GENERATING = "generating"
    COMPLETED = "completed"
    FAILED = "failed"


class Script(Base):
    """Script model."""

    __tablename__ = "scripts"

    project_id: Mapped[UUID] = mapped_column(
        ForeignKey("projects.id"), unique=True, nullable=False
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    tone: Mapped[Tone] = mapped_column(Enum(Tone), default=Tone.PROFESSIONAL)
    language: Mapped[str] = mapped_column(String(10), default="en")
    word_count: Mapped[int] = mapped_column(Integer, default=0)
    estimated_duration: Mapped[int] = mapped_column(Integer, default=0)
    version: Mapped[int] = mapped_column(Integer, default=1)
    
    # AI metadata
    ai_model: Mapped[str | None] = mapped_column(String(100), nullable=True)
    ai_prompt: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Relationships
    project: Mapped["Project"] = relationship("Project", back_populates="script")
    scenes: Mapped[list["Scene"]] = relationship(
        "Scene", back_populates="script", lazy="selectin"
    )


class Scene(Base):
    """Scene model."""

    __tablename__ = "scenes"
    __table_args__ = (
        UniqueConstraint("project_id", "scene_number", name="unique_scene_order"),
    )

    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id"), nullable=False)
    script_id: Mapped[UUID] = mapped_column(ForeignKey("scripts.id"), nullable=False)
    scene_number: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    narration: Mapped[str] = mapped_column(Text, nullable=False)
    visual_description: Mapped[str] = mapped_column(Text, nullable=False)
    
    # Timing
    duration: Mapped[float] = mapped_column(Float, nullable=False)
    start_time: Mapped[float] = mapped_column(Float, nullable=False)
    end_time: Mapped[float] = mapped_column(Float, nullable=False)
    
    # Production details
    shot_type: Mapped[ShotType] = mapped_column(Enum(ShotType), default=ShotType.MEDIUM)
    transition_in: Mapped[TransitionType] = mapped_column(Enum(TransitionType), default=TransitionType.CUT)
    transition_out: Mapped[TransitionType] = mapped_column(Enum(TransitionType), default=TransitionType.CUT)
    
    # Assets
    image_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    image_generation_prompt: Mapped[str | None] = mapped_column(Text, nullable=True)
    image_generation_negative_prompt: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # AI Image generation metadata
    ai_model: Mapped[str | None] = mapped_column(String(100), nullable=True)
    ai_seed: Mapped[int | None] = mapped_column(Integer, nullable=True)
    
    # Status
    status: Mapped[SceneStatus] = mapped_column(Enum(SceneStatus), default=SceneStatus.PENDING)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Character associations
    character_ids: Mapped[list[str]] = mapped_column(JSONB, default=list)
    
    # Relationships
    project: Mapped["Project"] = relationship("Project", back_populates="scenes")
    script: Mapped["Script"] = relationship("Script", back_populates="scenes")
    assets: Mapped[list["Asset"]] = relationship(
        "Asset", back_populates="scene", lazy="selectin"
    )
