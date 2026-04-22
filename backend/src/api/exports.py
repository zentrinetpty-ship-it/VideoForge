"""Exports API routes."""
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.auth import get_current_user
from src.core.database import get_db
from src.celery_app import celery_app
from src.models.export import Export, ExportStatus
from src.models.project import Project
from src.models.user import User
from src.schemas import ExportCreate, ExportResponse, ExportSettings

router = APIRouter()


@router.post("/projects/{project_id}", response_model=ExportResponse)
async def create_export(
    project_id: str,
    export_data: ExportCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new video export."""
    from uuid import UUID
    
    # Verify project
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
    
    # Create export record
    new_export = Export(
        project_id=project.id,
        status=ExportStatus.QUEUED,
        format=export_data.settings.format,
        resolution=export_data.settings.resolution,
        quality=export_data.settings.quality,
        settings=export_data.settings.model_dump(),
        progress=0,
    )
    
    db.add(new_export)
    await db.commit()
    await db.refresh(new_export)
    
    # Queue render task
    celery_app.send_task(
        "src.services.video.renderer.render_video",
        args=[str(new_export.id), project_id],
        queue="video_render",
    )
    
    return ExportResponse.model_validate(new_export)


@router.get("/projects/{project_id}", response_model=list[ExportResponse])
async def list_exports(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List project exports."""
    from uuid import UUID
    
    # Verify project ownership
    result = await db.execute(
        select(Project).where(
            Project.id == UUID(project_id),
            Project.user_id == current_user.id,
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )
    
    result = await db.execute(
        select(Export).where(Export.project_id == UUID(project_id))
        .order_by(Export.created_at.desc())
    )
    exports = result.scalars().all()
    
    return [ExportResponse.model_validate(e) for e in exports]


@router.get("/{export_id}", response_model=ExportResponse)
async def get_export(
    export_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get export details."""
    from uuid import UUID
    
    result = await db.execute(
        select(Export).where(Export.id == UUID(export_id))
    )
    export = result.scalar_one_or_none()
    
    if not export:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Export not found",
        )
    
    # Verify project ownership
    result = await db.execute(
        select(Project).where(
            Project.id == export.project_id,
            Project.user_id == current_user.id,
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )
    
    return ExportResponse.model_validate(export)


@router.post("/{export_id}/cancel")
async def cancel_export(
    export_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Cancel an export."""
    from uuid import UUID
    
    result = await db.execute(
        select(Export).where(Export.id == UUID(export_id))
    )
    export = result.scalar_one_or_none()
    
    if not export:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Export not found",
        )
    
    # Verify project ownership
    result = await db.execute(
        select(Project).where(
            Project.id == export.project_id,
            Project.user_id == current_user.id,
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )
    
    if export.status not in [ExportStatus.QUEUED, ExportStatus.PROCESSING]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot cancel export in current state",
        )
    
    # Cancel Celery task
    # Note: Would need to track task_id for proper cancellation
    
    export.status = ExportStatus.CANCELLED
    await db.commit()
    
    return {"message": "Export cancelled"}


@router.get("/{export_id}/download")
async def download_export(
    export_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get export download URL."""
    from uuid import UUID
    
    result = await db.execute(
        select(Export).where(Export.id == UUID(export_id))
    )
    export = result.scalar_one_or_none()
    
    if not export:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Export not found",
        )
    
    # Verify project ownership
    result = await db.execute(
        select(Project).where(
            Project.id == export.project_id,
            Project.user_id == current_user.id,
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )
    
    if export.status != ExportStatus.COMPLETED or not export.file_url:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Export not ready",
        )
    
    return {"download_url": export.file_url}
