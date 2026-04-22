"""Projects API routes."""
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.auth import get_current_user
from src.core.database import get_db
from src.models.project import Project, ProjectStatus, VideoCategory, ImageStyle
from src.models.script import Script
from src.models.user import User
from src.schemas import (
    ProjectCreate, ProjectListResponse, ProjectResponse, ProjectUpdate,
    ProjectDetailResponse, ScriptResponse, SceneResponse,
)

router = APIRouter()


@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(
    project_data: ProjectCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new project."""
    # Check user quota
    if current_user.has_reached_video_limit():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Monthly video limit reached. Upgrade your plan.",
        )
    
    new_project = Project(
        user_id=current_user.id,
        title=project_data.title,
        description=project_data.description,
        topic=project_data.topic,
        category=VideoCategory(project_data.category) if project_data.category else None,
        aspect_ratio=project_data.aspect_ratio,
        resolution=project_data.resolution,
        duration=project_data.duration,
        scene_count=project_data.scene_count or 5,
        image_style=project_data.image_style,
        frame_rate=project_data.frame_rate,
        status=ProjectStatus.DRAFT,
    )
    
    db.add(new_project)
    await db.commit()
    await db.refresh(new_project)
    
    return ProjectResponse.model_validate(new_project)


@router.get("", response_model=ProjectListResponse)
async def list_projects(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    status: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List user projects."""
    query = select(Project).where(Project.user_id == current_user.id)
    
    if status:
        query = query.where(Project.status == ProjectStatus(status))
    
    if category:
        query = query.where(Project.category == VideoCategory(category))
    
    # Order by updated_at desc
    query = query.order_by(Project.updated_at.desc())
    
    # Pagination
    total_result = await db.execute(select(Project).where(Project.user_id == current_user.id))
    total = len(total_result.scalars().all())
    
    offset = (page - 1) * per_page
    query = query.offset(offset).limit(per_page)
    
    result = await db.execute(query)
    projects = result.scalars().all()
    
    return ProjectListResponse(
        items=[ProjectResponse.model_validate(p) for p in projects],
        total=total,
        page=page,
        per_page=per_page,
    )


@router.get("/{project_id}", response_model=ProjectDetailResponse)
async def get_project(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get project details including script and scenes."""
    from uuid import UUID
    from sqlalchemy.orm import selectinload

    result = await db.execute(
        select(Project)
        .options(
            selectinload(Project.script).selectinload(Script.scenes),
        )
        .where(
            Project.id == UUID(project_id),
            Project.user_id == current_user.id,
        )
    )
    project = result.unique().scalar_one_or_none()

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )

    from src.schemas import ScriptResponse, SceneResponse, ProjectDetailResponse

    script_response = None
    if project.script:
        script_response = ScriptResponse(
            id=str(project.script.id),
            project_id=str(project.script.project_id),
            content=project.script.content,
            tone=project.script.tone.value if project.script.tone else "professional",
            language=project.script.language,
            word_count=project.script.word_count,
            estimated_duration=project.script.estimated_duration,
            scenes=[
                SceneResponse(
                    id=str(s.id),
                    scene_number=s.scene_number,
                    title=s.title,
                    description=s.description,
                    narration=s.narration,
                    visual_description=s.visual_description,
                    duration=s.duration,
                    start_time=s.start_time,
                    end_time=s.end_time,
                    shot_type=s.shot_type.value if s.shot_type else "medium",
                    transition_in=s.transition_in.value if s.transition_in else "cut",
                    transition_out=s.transition_out.value if s.transition_out else "cut",
                    image_url=s.image_url,
                    status=s.status.value if s.status else "pending",
                )
                for s in sorted(project.script.scenes, key=lambda x: x.scene_number)
            ],
            created_at=project.script.created_at,
        )

    return ProjectDetailResponse(
        id=str(project.id),
        user_id=str(project.user_id),
        title=project.title,
        description=project.description,
        topic=project.topic,
        status=project.status.value,
        category=project.category.value if project.category else None,
        aspect_ratio=project.aspect_ratio,
        resolution=project.resolution,
        duration=project.duration,
        scene_count=project.scene_count,
        image_style=project.image_style,
        frame_rate=project.frame_rate,
        thumbnail_url=project.thumbnail_url,
        settings=project.settings or {},
        script=script_response,
        created_at=project.created_at,
        updated_at=project.updated_at,
    )


@router.put("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: str,
    project_data: ProjectUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update project."""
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
    
    # Update fields
    if project_data.title is not None:
        project.title = project_data.title
    if project_data.description is not None:
        project.description = project_data.description
    if project_data.topic is not None:
        project.topic = project_data.topic
    if project_data.category is not None:
        project.category = VideoCategory(project_data.category)
    if project_data.status is not None:
        project.status = ProjectStatus(project_data.status)
    if project_data.settings is not None:
        project.settings.update(project_data.settings)
    
    await db.commit()
    await db.refresh(project)
    
    return ProjectResponse.model_validate(project)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete project."""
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
    
    await db.delete(project)
    await db.commit()
    
    return None


@router.post("/{project_id}/duplicate", response_model=ProjectResponse)
async def duplicate_project(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Duplicate a project."""
    from uuid import UUID
    
    result = await db.execute(
        select(Project).where(
            Project.id == UUID(project_id),
            Project.user_id == current_user.id,
        )
    )
    original = result.scalar_one_or_none()
    
    if not original:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )
    
    # Create copy
    new_project = Project(
        user_id=current_user.id,
        title=f"{original.title} (Copy)",
        description=original.description,
        topic=original.topic,
        category=original.category,
        aspect_ratio=original.aspect_ratio,
        resolution=original.resolution,
        duration=original.duration,
        scene_count=original.scene_count,
        image_style=original.image_style,
        frame_rate=original.frame_rate,
        settings=original.settings,
        status=ProjectStatus.DRAFT,
    )
    
    db.add(new_project)
    await db.commit()
    await db.refresh(new_project)
    
    return ProjectResponse.model_validate(new_project)


@router.post("/{project_id}/research")
async def research_project(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Queue research for a project."""
    from uuid import UUID
    from src.celery_app import celery_app
    
    result = await db.execute(
        select(Project).where(
            Project.id == UUID(project_id),
            Project.user_id == current_user.id,
        )
    )
    project = result.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    project.status = ProjectStatus.RESEARCHING
    await db.commit()
    
    task = celery_app.send_task(
        "src.services.ai.research.research_topic",
        args=[project_id, project.topic or "Untitled", "en"],
        queue="default",
    )
    return {"message": "Research queued", "task_id": task.id}


@router.post("/{project_id}/generate-images")
async def generate_project_images(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Queue image generation for all project scenes."""
    from uuid import UUID
    from src.celery_app import celery_app
    from sqlalchemy.orm import selectinload
    
    result = await db.execute(
        select(Project)
        .options(selectinload(Project.script))
        .where(
            Project.id == UUID(project_id),
            Project.user_id == current_user.id,
        )
    )
    project = result.scalar_one_or_none()
    if not project or not project.script:
        raise HTTPException(status_code=404, detail="Project or script not found")
    
    project.status = ProjectStatus.GENERATING_ASSETS
    await db.commit()
    
    scenes = project.script.scenes if project.script else []
    for scene in scenes:
        celery_app.send_task(
            "src.services.ai.image.generate_scene_image",
            args=[str(scene.id), scene.visual_description, project.image_style],
            queue="default",
        )
    
    return {"message": f"Image generation queued for {len(scenes)} scenes"}


@router.post("/{project_id}/generate-voice")
async def generate_project_voice(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Queue voice generation for all project scenes."""
    from uuid import UUID
    from src.celery_app import celery_app
    from sqlalchemy.orm import selectinload
    
    result = await db.execute(
        select(Project)
        .options(selectinload(Project.script))
        .where(
            Project.id == UUID(project_id),
            Project.user_id == current_user.id,
        )
    )
    project = result.scalar_one_or_none()
    if not project or not project.script:
        raise HTTPException(status_code=404, detail="Project or script not found")
    
    scenes = project.script.scenes if project.script else []
    for scene in scenes:
        celery_app.send_task(
            "src.services.ai.voice.generate_narration",
            args=[str(scene.id), scene.narration, "af_bella", "en", 1.0],
            queue="default",
        )
    
    return {"message": f"Voice generation queued for {len(scenes)} scenes"}

