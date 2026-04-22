"""Assets API routes."""
import os
import uuid
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.auth import get_current_user
from src.core.config import settings
from src.core.database import get_db
from src.minio_client import minio_client
from src.models.asset import Asset, AssetType, AssetSource
from src.models.project import Project
from src.models.user import User
from src.schemas import AssetCreate, AssetResponse, AssetListResponse

router = APIRouter()


ALLOWED_CONTENT_TYPES = {
    "image": settings.ALLOWED_IMAGE_TYPES,
    "video": settings.ALLOWED_VIDEO_TYPES,
    "audio": settings.ALLOWED_AUDIO_TYPES,
}


def get_extension(content_type: str) -> str:
    """Get file extension from content type."""
    extensions = {
        "image/jpeg": ".jpg",
        "image/png": ".png",
        "image/webp": ".webp",
        "image/gif": ".gif",
        "video/mp4": ".mp4",
        "video/quicktime": ".mov",
        "video/webm": ".webm",
        "video/avi": ".avi",
        "audio/mpeg": ".mp3",
        "audio/wav": ".wav",
        "audio/ogg": ".ogg",
        "audio/aac": ".aac",
    }
    return extensions.get(content_type, "")


@router.post("/upload", response_model=AssetResponse)
async def upload_asset(
    project_id: str = Form(...),
    asset_type: str = Form(...),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Upload an asset file."""
    from uuid import UUID as PyUUID
    
    # Verify project
    result = await db.execute(
        select(Project).where(
            Project.id == PyUUID(project_id),
            Project.user_id == current_user.id,
        )
    )
    project = result.scalar_one_or_none()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )
    
    # Validate file type
    if file.content_type not in settings.ALLOWED_IMAGE_TYPES + settings.ALLOWED_VIDEO_TYPES + settings.ALLOWED_AUDIO_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type {file.content_type} not allowed",
        )
    
    # Generate unique filename
    ext = get_extension(file.content_type)
    filename = f"{uuid.uuid4()}{ext}"
    object_path = f"projects/{project_id}/{filename}"
    
    # Upload to MinIO/S3
    try:
        contents = await file.read()
        minio_client.get_client().put_object(
            bucket_name=settings.S3_BUCKET_NAME,
            object_name=object_path,
            data=contents,
            length=len(contents),
            content_type=file.content_type,
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload file: {str(e)}",
        )
    
    # Create asset record
    file_url = f"{settings.S3_ENDPOINT}/{settings.S3_BUCKET_NAME}/{object_path}"
    
    new_asset = Asset(
        project_id=project.id,
        name=file.filename or "unnamed",
        type=AssetType(asset_type),
        source=AssetSource.UPLOADED,
        url=file_url,
        metadata={"original_filename": file.filename},
    )
    
    db.add(new_asset)
    await db.commit()
    await db.refresh(new_asset)
    
    return AssetResponse.model_validate(new_asset)


@router.get("/projects/{project_id}", response_model=AssetListResponse)
async def list_assets(
    project_id: str,
    asset_type: Optional[str] = Query(None),
    source: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List project assets."""
    from uuid import UUID
    
    result = await db.execute(
        select(Project).where(
            Project.id == UUID(project_id),
            Project.user_id == current_user.id,
        )
    )
    project = result.scalar_one_or_none()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )
    
    query = select(Asset).where(Asset.project_id == UUID(project_id))
    
    if asset_type:
        query = query.where(Asset.type == AssetType(asset_type))
    
    if source:
        query = query.where(Asset.source == AssetSource(source))
    
    query = query.order_by(Asset.created_at.desc())
    
    result = await db.execute(query)
    assets = result.scalars().all()
    
    return AssetListResponse(
        items=[AssetResponse.model_validate(a) for a in assets],
        total=len(assets),
    )


@router.get("/{asset_id}", response_model=AssetResponse)
async def get_asset(
    asset_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get asset details."""
    from uuid import UUID
    
    result = await db.execute(
        select(Asset).where(Asset.id == UUID(asset_id))
    )
    asset = result.scalar_one_or_none()
    
    if not asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found",
        )
    
    # Verify project ownership
    result = await db.execute(
        select(Project).where(
            Project.id == asset.project_id,
            Project.user_id == current_user.id,
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )
    
    return AssetResponse.model_validate(asset)


@router.delete("/{asset_id}")
async def delete_asset(
    asset_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete an asset."""
    from uuid import UUID
    
    result = await db.execute(
        select(Asset).where(Asset.id == UUID(asset_id))
    )
    asset = result.scalar_one_or_none()
    
    if not asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found",
        )
    
    # Verify project ownership
    result = await db.execute(
        select(Project).where(
            Project.id == asset.project_id,
            Project.user_id == current_user.id,
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )
    
    # Delete from storage
    try:
        object_path = asset.url.split(f"/{settings.S3_BUCKET_NAME}/")[-1]
        minio_client.get_client().remove_object(
            bucket_name=settings.S3_BUCKET_NAME,
            object_name=object_path,
        )
    except Exception:
        pass  # Continue even if delete fails
    
    await db.delete(asset)
    await db.commit()
    
    return {"message": "Asset deleted successfully"}
