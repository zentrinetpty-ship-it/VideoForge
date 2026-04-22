"""Scripts API routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.auth import get_current_user
from src.core.config import settings
from src.core.database import get_db
from src.models.project import Project, ProjectStatus
from src.models.script import Script, Scene, SceneStatus, ShotType, TransitionType, Tone
from src.models.user import User
from src.schemas import ScriptCreate, ScriptResponse, ScriptUpdate, SceneResponse

router = APIRouter()


@router.post("/generate")
async def generate_script(
    project_id: str,
    script_data: ScriptCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Generate a script using AI. Returns task_id to poll."""
    from uuid import UUID
    from src.celery_app import celery_app
    
    # Get project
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
    
    # Update project status
    project.status = ProjectStatus.GENERATING_SCRIPT
    await db.commit()
    
    # Build script data with defaults from project
    data = script_data.model_dump()
    data.setdefault("topic", project.topic)
    data.setdefault("scene_count", project.scene_count or 5)
    data.setdefault("target_duration", project.duration or 60)
    
    # Queue script generation task
    task = celery_app.send_task(
        "src.services.ai.script.generate_script",
        args=[str(project.id), data],
        queue="script_generation",
    )
    
    return {
        "task_id": task.id,
        "status": "queued",
        "message": "Script generation queued. Poll for results.",
    }

@router.get("/projects/{project_id}", response_model=ScriptResponse)
async def get_script(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get project script."""
    from uuid import UUID
    
    result = await db.execute(
        select(Project).where(
            Project.id == UUID(project_id),
            Project.user_id == current_user.id,
        )
    )
    project = result.scalar_one_or_none()
    
    if not project or not project.script:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Script not found",
        )
    
    return ScriptResponse.model_validate(project.script)


@router.put("/projects/{project_id}", response_model=ScriptResponse)
async def update_script(
    project_id: str,
    script_data: ScriptUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update script content."""
    from uuid import UUID
    
    result = await db.execute(
        select(Project).where(
            Project.id == UUID(project_id),
            Project.user_id == current_user.id,
        )
    )
    project = result.scalar_one_or_none()
    
    if not project or not project.script:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Script not found",
        )
    
    if script_data.content is not None:
        project.script.content = script_data.content
        project.script.version += 1
    
    if script_data.tone is not None:
        project.script.tone = script_data.tone
    
    await db.commit()
    await db.refresh(project.script)
    
    return ScriptResponse.model_validate(project.script)


@router.get("/projects/{project_id}/scenes", response_model=list[SceneResponse])
async def get_scenes(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get project scenes."""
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
    
    scenes = project.script.scenes if project.script else []
    return [SceneResponse.model_validate(s) for s in scenes]


@router.post("/scenes/{scene_id}/regenerate")
async def regenerate_scene(
    scene_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Regenerate a single scene."""
    from uuid import UUID
    from src.celery_app import celery_app
    
    result = await db.execute(
        select(Scene).where(Scene.id == UUID(scene_id))
    )
    scene = result.scalar_one_or_none()
    
    if not scene:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scene not found",
        )
    
    # Queue regenerate task
    celery_app.send_task(
        "src.services.ai.scenefy.regenerate_scene",
        args=[scene_id],
        queue="script_generation",
    )
    
    return {"message": "Scene regeneration queued", "scene_id": scene_id}
