"""Core configuration settings."""
from functools import lru_cache
from typing import List, Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""

    # Application
    APP_NAME: str = "VideoForge API"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"

    # Database
    POSTGRES_USER: str = "videoforge"
    POSTGRES_PASSWORD: str = "devpassword"
    POSTGRES_DB: str = "videoforge"
    DATABASE_URL: str = "postgresql+asyncpg://videoforge:devpassword@localhost:5432/videoforge"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0

    # Security
    SECRET_KEY: str = "dev-secret-key-change-me-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # AI Endpoints
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "hermes3:latest"
    KOKORO_BASE_URL: str = "http://localhost:7880"

    # Optional paid API keys (not required)
    OPENAI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None
    GEMINI_API_KEY: Optional[str] = None
    ELEVENLABS_API_KEY: Optional[str] = None
    REPLICATE_API_TOKEN: Optional[str] = None
    MIDJOURNEY_API_KEY: Optional[str] = None
    TAVILY_API_KEY: Optional[str] = None
    SERPER_API_KEY: Optional[str] = None
    SUNO_API_KEY: Optional[str] = None
    RUNWAY_API_KEY: Optional[str] = None
    HEYGEN_API_KEY: Optional[str] = None

    # Backend
    BACKEND_HOST: str = "0.0.0.0"
    BACKEND_PORT: int = 8000
    BACKEND_WORKERS: int = 4
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:3001"

    # Storage Configuration
    S3_ENDPOINT: str = "http://localhost:9000"
    S3_ACCESS_KEY: str = "minioadmin"
    S3_SECRET_KEY: str = "minioadmin"
    S3_BUCKET_NAME: str = "videoforge-storage"
    S3_REGION: str = "us-east-1"
    S3_USE_SSL: bool = False

    # Allowed file types
    ALLOWED_IMAGE_TYPES: str = "image/jpeg,image/png,image/gif,image/webp"
    ALLOWED_VIDEO_TYPES: str = "video/mp4,video/webm,video/quicktime"
    ALLOWED_AUDIO_TYPES: str = "audio/mpeg,audio/wav,audio/ogg,audio/webm"

    # Frontend URLs
    NEXT_PUBLIC_API_URL: str = "http://localhost:8000"
    NEXT_PUBLIC_WS_URL: str = "ws://localhost:8000/ws"
    NEXT_PUBLIC_APP_URL: str = "http://localhost:3000"

    # Feature Flags
    ENABLE_AI_RESEARCH: bool = True
    ENABLE_SCRIPT_GENERATION: bool = True
    ENABLE_VOICE_GENERATION: bool = True
    ENABLE_MUSIC_GENERATION: bool = True
    ENABLE_VIDEO_GENERATION: bool = False

    # Rate Limiting
    RATE_LIMIT_REQUESTS_PER_MINUTE: int = 60
    RATE_LIMIT_GENERATION_PER_HOUR: int = 10

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"

    @property
    def cors_origins_list(self) -> List[str]:
        """Return CORS origins as a list."""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()