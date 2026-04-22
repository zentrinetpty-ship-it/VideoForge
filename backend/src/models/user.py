"""User model."""
from datetime import datetime
from typing import TYPE_CHECKING

from passlib.context import CryptContext
from sqlalchemy import Boolean, DateTime, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .project import Project

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class User(Base):
    """User model."""

    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    avatar: Mapped[str | None] = mapped_column(String(500), nullable=True)
    
    # Subscription info
    subscription_tier: Mapped[str] = mapped_column(String(50), default="free")
    subscription_expires_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    
    # Quotas
    monthly_video_limit: Mapped[int] = mapped_column(Integer, default=10)
    monthly_video_count: Mapped[int] = mapped_column(Integer, default=0)
    storage_used_bytes: Mapped[int] = mapped_column(Integer, default=0)
    storage_limit_bytes: Mapped[int] = mapped_column(Integer, default=5 * 1024 * 1024 * 1024)  # 5GB
    
    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    email_verified_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    
    # Relationships
    projects: Mapped[list["Project"]] = relationship(
        "Project", back_populates="user", lazy="selectin"
    )

    def verify_password(self, plain_password: str) -> bool:
        """Verify password against hash."""
        return pwd_context.verify(plain_password, self.password_hash)

    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a password."""
        return pwd_context.hash(password)

    def has_reached_video_limit(self) -> bool:
        """Check if user has reached their monthly video limit."""
        return self.monthly_video_count >= self.monthly_video_limit

    def get_storage_usage_percent(self) -> float:
        """Get storage usage percentage."""
        if self.storage_limit_bytes == 0:
            return 0.0
        return (self.storage_used_bytes / self.storage_limit_bytes) * 100
