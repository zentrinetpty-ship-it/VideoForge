"""Characters API routes."""
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.auth import get_current_user
from src.core.database import get_db
from src.models.character import Character
from src.models.project import Project
from src.models.user import User
from src.schemas import CharacterCreate, CharacterResponse

router = APIRouter()


@router.post("/projects/{project_id}", response_model=CharacterResponse)
async def create_character(
    project_id: str,
    character_data: CharacterCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new character."""
    from uuid import UUID
    
    # Verify project ownership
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
    
    new_character = Character(
        project_id=project.id,
        name=character_data.name,
        description=character_data.description,
        appearance_prompt=character_data.appearance_prompt,
        clothing_prompt=character_data.clothing_prompt,
        facial_features=character_data.facial_features,
        age=character_data.age,
        gender=character_data.gender,
    )
    
    db.add(new_character)
    await db.commit()
    await db.refresh(new_character)
    
    return CharacterResponse.model_validate(new_character)


@router.get("/projects/{project_id}", response_model=list[CharacterResponse])
async def list_characters(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List project characters."""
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
    
    return [CharacterResponse.model_validate(c) for c in project.characters]


@router.get("/{character_id}", response_model=CharacterResponse)
async def get_character(
    character_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get character details."""
    from uuid import UUID
    
    result = await db.execute(
        select(Character).where(Character.id == UUID(character_id))
    )
    character = result.scalar_one_or_none()
    
    if not character:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Character not found",
        )
    
    # Verify project ownership
    result = await db.execute(
        select(Project).where(
            Project.id == character.project_id,
            Project.user_id == current_user.id,
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )
    
    return CharacterResponse.model_validate(character)


@router.post("/{character_id}/generate")
async def generate_character_images(
    character_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Generate character reference images."""
    from uuid import UUID
    from src.celery_app import celery_app
    
    result = await db.execute(
        select(Character).where(Character.id == UUID(character_id))
    )
    character = result.scalar_one_or_none()
    
    if not character:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Character not found",
        )
    
    # Verify project ownership
    result = await db.execute(
        select(Project).where(
            Project.id == character.project_id,
            Project.user_id == current_user.id,
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )
    
    # Queue image generation
    celery_app.send_task(
        "src.services.ai.image.generate_character",
        args=[character_id],
        queue="image_generation",
    )
    
    return {"message": "Character generation queued", "character_id": character_id}
