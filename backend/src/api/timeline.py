"""Timeline API routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.auth import get_current_user
from src.core.database import get_db
from src.models.project import Project
from src.models.timeline import Timeline, Track, TimelineClip
from src.models.user import User
from src.schemas import ClipCreate, ClipResponse, TimelineResponse, TrackResponse

router = APIRouter()


@router.get("/projects/{project_id}", response_model=TimelineResponse)
async def get_timeline(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get project timeline."""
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
    
    if not project.timeline:
        # Create default timeline
        timeline = Timeline(
            project_id=project.id,
            duration=project.duration,
            settings={
                "aspect_ratio": project.aspect_ratio,
                "resolution": project.resolution,
                "frame_rate": project.frame_rate,
            },
        )
        db.add(timeline)
        await db.commit()
        await db.refresh(timeline)
        
        # Create default tracks
        from uuid import uuid4
        tracks = [
            Track(timeline_id=timeline.id, id=str(uuid4()), type="voice", name="Voice/Narration", index=0),
            Track(timeline_id=timeline.id, id=str(uuid4()), type="music", name="Music", index=1),
            Track(timeline_id=timeline.id, id=str(uuid4()), type="sfx", name="Sound Effects", index=2),
            Track(timeline_id=timeline.id, id=str(uuid4()), type="video_main", name="Video", index=3),
            Track(timeline_id=timeline.id, id=str(uuid4()), type="text", name="Text/Subtitles", index=4),
        ]
        for track in tracks:
            db.add(track)
        await db.commit()
        
        # Reload timeline with tracks
        result = await db.execute(
            select(Timeline).where(Timeline.project_id == UUID(project_id))
        )
        timeline = result.scalar_one()
    else:
        timeline = project.timeline
    
    return TimelineResponse.model_validate(timeline)


@router.post("/projects/{project_id}/clips", response_model=ClipResponse)
async def add_clip(
    project_id: str,
    clip_data: ClipCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Add a clip to timeline."""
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
    
    # Create new clip
    new_clip = TimelineClip(
        track_id=UUID(clip_data.track_id) if clip_data.track_id else None,
        asset_id=UUID(clip_data.asset_id) if clip_data.asset_id else None,
        scene_id=UUID(clip_data.scene_id) if clip_data.scene_id else None,
        start_time=clip_data.start_time,
        end_time=clip_data.start_time + clip_data.duration,
        duration=clip_data.duration,
        trim_start=clip_data.trim_start,
        trim_end=clip_data.trim_end,
        position_x=clip_data.position_x,
        position_y=clip_data.position_y,
        scale_x=clip_data.scale_x,
        scale_y=clip_data.scale_y,
        rotation=clip_data.rotation,
        opacity=clip_data.opacity,
        keyframes=[kf.model_dump() for kf in clip_data.keyframes],
        effects=[ef.model_dump() for ef in clip_data.effects],
    )
    
    db.add(new_clip)
    await db.commit()
    await db.refresh(new_clip)
    
    return ClipResponse(
        id=str(new_clip.id),
        track_id=clip_data.track_id,
        asset_id=clip_data.asset_id,
        scene_id=clip_data.scene_id,
        start_time=new_clip.start_time,
        end_time=new_clip.end_time,
        duration=new_clip.duration,
        trim_start=new_clip.trim_start,
        trim_end=new_clip.trim_end,
        position={"x": new_clip.position_x, "y": new_clip.position_y},
        scale={"x": new_clip.scale_x, "y": new_clip.scale_y},
        rotation=new_clip.rotation,
        opacity=new_clip.opacity,
        speed=new_clip.speed,
        effects=new_clip.effects or [],
        keyframes=new_clip.keyframes or [],
    )


@router.put("/clips/{clip_id}", response_model=ClipResponse)
async def update_clip(
    clip_id: str,
    clip_data: ClipCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update a clip."""
    from uuid import UUID
    
    result = await db.execute(
        select(TimelineClip).where(TimelineClip.id == UUID(clip_id))
    )
    clip = result.scalar_one_or_none()
    
    if not clip:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clip not found",
        )
    
    # Update fields
    if clip_data.start_time is not None:
        clip.start_time = clip_data.start_time
        clip.end_time = clip_data.start_time + clip_data.duration
    if clip_data.duration is not None:
        clip.duration = clip_data.duration
        clip.end_time = clip.start_time + clip_data.duration
    if clip_data.trim_start is not None:
        clip.trim_start = clip_data.trim_start
    if clip_data.trim_end is not None:
        clip.trim_end = clip_data.trim_end
    if clip_data.position_x is not None:
        clip.position_x = clip_data.position_x
    if clip_data.position_y is not None:
        clip.position_y = clip_data.position_y
    if clip_data.scale_x is not None:
        clip.scale_x = clip_data.scale_x
    if clip_data.scale_y is not None:
        clip.scale_y = clip_data.scale_y
    if clip_data.rotation is not None:
        clip.rotation = clip_data.rotation
    if clip_data.opacity is not None:
        clip.opacity = clip_data.opacity
    
    await db.commit()
    await db.refresh(clip)
    
    return ClipResponse(
        id=str(clip.id),
        track_id=str(clip.track_id) if clip.track_id else None,
        asset_id=str(clip.asset_id) if clip.asset_id else None,
        scene_id=str(clip.scene_id) if clip.scene_id else None,
        start_time=clip.start_time,
        end_time=clip.end_time,
        duration=clip.duration,
        trim_start=clip.trim_start,
        trim_end=clip.trim_end,
        position={"x": clip.position_x, "y": clip.position_y},
        scale={"x": clip.scale_x, "y": clip.scale_y},
        rotation=clip.rotation,
        opacity=clip.opacity,
        speed=clip.speed,
        effects=clip.effects or [],
        keyframes=clip.keyframes or [],
    )


@router.delete("/clips/{clip_id}")
async def delete_clip(
    clip_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a clip."""
    from uuid import UUID
    
    result = await db.execute(
        select(TimelineClip).where(TimelineClip.id == UUID(clip_id))
    )
    clip = result.scalar_one_or_none()
    
    if not clip:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clip not found",
        )
    
    await db.delete(clip)
    await db.commit()
    
    return {"message": "Clip deleted successfully"}
