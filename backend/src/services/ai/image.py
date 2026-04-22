"""AI Image Generation -- wired to Pollinations.ai (free, no key), persists to DB."""
import logging
import os
from typing import Optional
from urllib.parse import quote

import httpx

from src.celery_app import celery_app
from src.core.config import settings

logger = logging.getLogger(__name__)


def _pollinations_url(
    prompt: str,
    width: int = 1024,
    height: int = 576,
    seed: Optional[int] = None,
    nologo: bool = True,
) -> str:
    """Build a Pollinations.ai image URL."""
    encoded = quote(prompt, safe="")
    url = f"https://image.pollinations.ai/prompt/{encoded}?width={width}&height={height}"
    if seed is not None:
        url += f"&seed={seed}"
    if nologo:
        url += "&nologo=true"
    return url


def _download_image(url: str) -> bytes:
    """Download image bytes synchronously."""
    resp = httpx.get(url, timeout=120, follow_redirects=True)
    resp.raise_for_status()
    return resp.content


def _get_sync_db():
    """Get a synchronous SQLAlchemy session for Celery tasks."""
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker

    sync_url = settings.DATABASE_URL.replace("+asyncpg", "")
    engine = create_engine(sync_url)
    Session = sessionmaker(bind=engine)
    return Session()


def _store_image_local(project_id: str, scene_id: str, image_bytes: bytes, ext: str = "png") -> str:
    """Store image locally and return the path."""
    local_dir = f"/tmp/videoforge/assets/{project_id}"
    os.makedirs(local_dir, exist_ok=True)
    local_path = f"{local_dir}/scene_{scene_id}_image.{ext}"
    with open(local_path, "wb") as f:
        f.write(image_bytes)
    return local_path


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def generate_scene_image(self, scene_id: str, prompt: str, style: str = "realistic", size: str = "1024x576") -> dict:
    """Generate a scene image via Pollinations.ai and persist to DB."""
    logger.info(f"[generate_scene_image] scene={scene_id} prompt={prompt[:60]}...")

    # Parse size
    try:
        width, height = map(int, size.split("x"))
    except ValueError:
        width, height = 1024, 576

    # Enhance prompt for style
    enhanced = f"{prompt}, {style} style, cinematic lighting, highly detailed, 8k"
    url = _pollinations_url(enhanced, width, height, seed=None)
    image_bytes = _download_image(url)

    # Persist to DB
    from uuid import UUID
    from datetime import datetime
    from src.models.script import Scene, SceneStatus
    from src.models.asset import Asset, AssetType, AssetSource

    db = _get_sync_db()
    try:
        scene_uuid = UUID(scene_id)
        scene = db.query(Scene).filter(Scene.id == scene_uuid).first()
        if not scene:
            raise Exception(f"Scene {scene_id} not found")

        # Store locally
        local_path = _store_image_local(str(scene.project_id), scene_id, image_bytes)

        scene.image_url = url
        scene.image_generation_prompt = enhanced[:4000]
        scene.image_generation_negative_prompt = ""
        scene.ai_model = "pollinations.ai"
        scene.ai_seed = None
        scene.status = SceneStatus.COMPLETED

        # Create asset record
        new_asset = Asset(
            project_id=scene.project_id,
            scene_id=scene_uuid,
            name=f"Scene_{scene.scene_number}_Image",
            type=AssetType.IMAGE,
            source=AssetSource.GENERATED,
            url=url,
            thumbnail_url=url,
            local_path=local_path,
            width=width,
            height=height,
            file_size=len(image_bytes),
            format="png",
            ai_model="pollinations.ai",
            ai_prompt=enhanced[:4000],
            metadata={
                "original_prompt": prompt[:2000],
                "style": style,
                "width": width,
                "height": height,
            },
        )
        db.add(new_asset)
        db.commit()
        logger.info(f"[generate_scene_image] Saved image asset {new_asset.id} for scene {scene_id}")

        return {
            "scene_id": scene_id,
            "asset_id": str(new_asset.id),
            "status": "completed",
            "image_url": url,
            "local_path": local_path,
            "prompt": enhanced,
            "style": style,
            "size": f"{width}x{height}",
            "bytes": len(image_bytes),
        }
    except Exception as exc:
        db.rollback()
        logger.error(f"[generate_scene_image] DB persist failed: {exc}")
        # Mark as failed on permanent failure
        if self.request.retries >= self.max_retries:
            try:
                scene = db.query(Scene).filter(Scene.id == UUID(scene_id)).first()
                if scene:
                    scene.status = SceneStatus.FAILED
                    scene.error_message = str(exc)
                    db.commit()
            except Exception:
                pass
        raise self.retry(exc=exc)
    finally:
        db.close()


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def generate_character(self, character_id: str, prompt: str = "", style: str = "realistic") -> dict:
    """Generate reference images for a character via Pollinations.ai."""
    logger.info(f"[generate_character] character={character_id}")

    base_prompt = prompt or f"Character reference sheet, full body front and side view, {style} style, detailed illustration"
    width, height = 512, 768

    # Generate two images with different seeds
    front_url = _pollinations_url(base_prompt + ", front view", width, height, seed=42)
    side_url = _pollinations_url(base_prompt + ", side profile view", width, height, seed=43)

    front_bytes = _download_image(front_url)
    side_bytes = _download_image(side_url)

    # Persist to DB
    from uuid import UUID
    from src.models.character import Character

    db = _get_sync_db()
    try:
        char = db.query(Character).filter(Character.id == UUID(character_id)).first()
        if char:
            char.primary_image_url = front_url
            char.reference_images = [front_url, side_url]
            db.commit()
    except Exception as exc:
        db.rollback()
        logger.error(f"[generate_character] DB persist failed: {exc}")
    finally:
        db.close()

    return {
        "character_id": character_id,
        "status": "completed",
        "images": [
            {"pose": "front", "url": front_url, "prompt": base_prompt + ", front view", "bytes": len(front_bytes)},
            {"pose": "side", "url": side_url, "prompt": base_prompt + ", side profile view", "bytes": len(side_bytes)},
        ],
    }


@celery_app.task(bind=True, max_retries=2, default_retry_delay=30)
def generate_motion_graphic(self, scene_id: str, prompt: str, style: str = "cinematic") -> dict:
    """Generate a motion graphic / animated image via Pollinations.ai.

    NOTE: Pollinations generates still images. For true video/motion,
    this returns an animated-style image. True video generation requires
    Runway/Replicate. Kept as image for now.
    """
    logger.info(f"[generate_motion_graphic] scene={scene_id}")

    enhanced = f"Dynamic motion blur, {prompt}, {style}, action scene, vivid colors"
    url = _pollinations_url(enhanced, 1024, 576, seed=None)
    image_bytes = _download_image(url)

    return {
        "scene_id": scene_id,
        "status": "completed",
        "image_url": url,
        "prompt": enhanced,
        "style": style,
        "note": "Pollinations generates still images. True video requires a video model.",
    }
