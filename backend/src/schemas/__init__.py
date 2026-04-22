"""Pydantic schemas."""
from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr


# ============================================================================
# Auth Schemas
# ============================================================================

class UserCreate(BaseModel):
    """User registration schema."""
    email: EmailStr
    password: str
    name: str


class UserLogin(BaseModel):
    """User login schema."""
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """User response schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    email: str
    name: str
    avatar: Optional[str] = None
    subscription: str = "free"


class TokenResponse(BaseModel):
    """Token response schema."""
    access_token: str
    refresh_token: str
    token_type: str
    user: UserResponse


# ============================================================================
# Project Schemas
# ============================================================================

class ProjectCreate(BaseModel):
    """Project creation schema."""
    title: str
    description: Optional[str] = None
    topic: Optional[str] = None
    category: Optional[str] = "explainer"
    aspect_ratio: str = "16:9"
    resolution: str = "1080p"
    duration: int = 60
    scene_count: int = 5
    image_style: str = "realistic"
    frame_rate: int = 30


class ProjectUpdate(BaseModel):
    """Project update schema."""
    title: Optional[str] = None
    description: Optional[str] = None
    topic: Optional[str] = None
    category: Optional[str] = None
    status: Optional[str] = None
    settings: Optional[dict] = None


class ProjectResponse(BaseModel):
    """Project response schema."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    title: str
    description: Optional[str] = None
    topic: Optional[str] = None
    status: str
    category: Optional[str] = None
    aspect_ratio: str
    resolution: str
    duration: int
    scene_count: int
    image_style: str
    thumbnail_url: Optional[str] = None
    settings: dict = {}
    script: Optional["ScriptResponse"] = None
    created_at: datetime
    updated_at: datetime


class ProjectDetailResponse(BaseModel):
    """Rich project detail with nested script + scenes."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    title: str
    description: Optional[str] = None
    topic: Optional[str] = None
    status: str
    category: Optional[str] = None
    aspect_ratio: str
    resolution: str
    duration: int
    scene_count: int
    image_style: str
    frame_rate: int
    thumbnail_url: Optional[str] = None
    settings: dict = {}
    script: Optional["ScriptResponse"] = None
    created_at: datetime
    updated_at: datetime


class ProjectListResponse(BaseModel):
    """Project list response."""
    items: list[ProjectResponse]
    total: int
    page: int
    per_page: int


# ============================================================================
# Script Schemas
# ============================================================================

class ScriptCreate(BaseModel):
    """Script creation schema."""
    topic: str
    tone: str = "professional"
    language: str = "en"
    target_duration: int = 60
    scene_count: int = 5


class ScriptUpdate(BaseModel):
    """Script update schema."""
    content: Optional[str] = None
    tone: Optional[str] = None


class SceneResponse(BaseModel):
    """Scene response schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    scene_number: int
    title: str
    description: str
    narration: str
    visual_description: str
    duration: float
    start_time: float
    end_time: float
    shot_type: str
    transition_in: str
    transition_out: str
    image_url: Optional[str] = None
    status: str


class ScriptResponse(BaseModel):
    """Script response schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    project_id: str
    content: str
    tone: str
    language: str
    word_count: int
    estimated_duration: int
    scenes: list[SceneResponse]
    created_at: datetime


# ============================================================================
# Character Schemas
# ============================================================================

class CharacterCreate(BaseModel):
    """Character creation schema."""
    name: str
    description: str
    appearance_prompt: str
    clothing_prompt: str
    facial_features: str
    age: Optional[str] = None
    gender: Optional[str] = None


class CharacterResponse(BaseModel):
    """Character response schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    project_id: str
    name: str
    description: str
    appearance_prompt: str
    clothing_prompt: str
    facial_features: str
    primary_image_url: Optional[str] = None
    voice_id: Optional[str] = None


# ============================================================================
# Asset Schemas
# ============================================================================

class AssetCreate(BaseModel):
    """Asset creation schema."""
    name: str
    type: str
    source: str
    url: str
    metadata: Optional[dict] = None


class AssetResponse(BaseModel):
    """Asset response schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    project_id: str
    name: str
    type: str
    source: str
    url: str
    thumbnail_url: Optional[str] = None
    duration: Optional[float] = None
    width: Optional[int] = None
    height: Optional[int] = None
    metadata: dict
    created_at: datetime


class AssetListResponse(BaseModel):
    """Asset list response."""
    items: list[AssetResponse]
    total: int


# ============================================================================
# Timeline Schemas
# ============================================================================

class KeyframeCreate(BaseModel):
    """Keyframe creation schema."""
    time: float
    property: str
    value: float | dict
    easing: str = "linear"


class EffectCreate(BaseModel):
    """Effect creation schema."""
    type: str
    name: str
    params: dict
    start_time: float
    end_time: float


class ClipCreate(BaseModel):
    """Clip creation schema."""
    track_id: str
    asset_id: Optional[str] = None
    scene_id: Optional[str] = None
    start_time: float
    duration: float
    trim_start: float = 0
    trim_end: float = 0
    position_x: float = 0
    position_y: float = 0
    scale_x: float = 1
    scale_y: float = 1
    rotation: float = 0
    opacity: float = 1
    effects: list[EffectCreate] = []
    keyframes: list[KeyframeCreate] = []


class ClipResponse(BaseModel):
    """Clip response schema."""
    id: str
    track_id: str
    asset_id: Optional[str] = None
    scene_id: Optional[str] = None
    start_time: float
    end_time: float
    duration: float
    trim_start: float
    trim_end: float
    position: dict
    scale: dict
    rotation: float
    opacity: float
    speed: float
    effects: list[dict]
    keyframes: list[dict]


class TrackResponse(BaseModel):
    """Track response schema."""
    id: str
    type: str
    name: str
    index: int
    is_muted: bool
    is_solo: bool
    is_locked: bool
    volume: float
    clips: list[ClipResponse]


class TimelineResponse(BaseModel):
    """Timeline response schema."""
    id: str
    project_id: str
    duration: float
    tracks: list[TrackResponse]
    settings: dict
    updated_at: datetime


# ============================================================================
# Export Schemas
# ============================================================================

class ExportSettings(BaseModel):
    """Export settings schema."""
    format: str = "mp4"
    codec: str = "h264"
    resolution: str = "1080p"
    frame_rate: int = 30
    bitrate: str = "5M"
    quality: str = "high"
    audio_codec: str = "aac"
    audio_bitrate: str = "128k"


class ExportCreate(BaseModel):
    """Export creation schema."""
    settings: ExportSettings


class ExportResponse(BaseModel):
    """Export response schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    project_id: str
    status: str
    format: str
    resolution: str
    quality: str
    progress: float
    file_url: Optional[str] = None
    file_size: Optional[int] = None
    error_message: Optional[str] = None
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    version: str
    database: str
    redis: str
