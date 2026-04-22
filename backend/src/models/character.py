"""Character model for consistent image generation."""
from typing import TYPE_CHECKING

from sqlalchemy import Float, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .project import Project


class Character(Base):
    """Character model for maintaining consistency."""

    __tablename__ = "characters"

    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id"), nullable=False)
    
    # Identity
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    
    # Appearance for image generation
    appearance_prompt: Mapped[str] = mapped_column(Text, nullable=False)
    clothing_prompt: Mapped[str] = mapped_column(Text, nullable=False)
    facial_features: Mapped[str] = mapped_column(Text, nullable=False)
    age: Mapped[str | None] = mapped_column(String(50), nullable=True)
    gender: Mapped[str | None] = mapped_column(String(50), nullable=True)
    ethnicity: Mapped[str | None] = mapped_column(String(100), nullable=True)
    
    # Reference images (URLs)
    reference_images: Mapped[list[str]] = mapped_column(ARRAY(String), default=list)
    primary_image_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    
    # Voice settings
    voice_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    voice_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # AI generation metadata
    ai_model: Mapped[str | None] = mapped_column(String(100), nullable=True)
    embedding_vector: Mapped[list[float] | None] = mapped_column(ARRAY(Float), nullable=True)
    
    # Additional attributes
    attributes: Mapped[dict] = mapped_column(JSONB, default=dict)
    
    # Relationships
    project: Mapped["Project"] = relationship("Project", back_populates="characters")
