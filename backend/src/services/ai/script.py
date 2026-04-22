"""AI Script Generation -- wired to local Ollama LLM (free), persists to DB."""
import json
import logging
from typing import Any, Dict, List

import httpx

from src.celery_app import celery_app
from src.core.config import settings

logger = logging.getLogger(__name__)


def _ollama_chat_sync(
    prompt: str,
    system: str = "",
    json_mode: bool = False,
    max_tokens: int = 4000,
    temperature: float = 0.7,
) -> str:
    """Synchronous Ollama call for Celery tasks."""
    url = f"{settings.OLLAMA_BASE_URL}/api/chat"
    messages: List[Dict[str, Any]] = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    payload: Dict[str, Any] = {
        "model": settings.OLLAMA_MODEL,
        "messages": messages,
        "stream": False,
        "options": {
            "temperature": temperature,
            "num_predict": max_tokens,
        },
    }
    if json_mode:
        payload["format"] = "json"

    try:
        resp = httpx.post(url, json=payload, timeout=300)
        resp.raise_for_status()
        return resp.json().get("message", {}).get("content", "")
    except Exception as exc:
        logger.error(f"[Ollama] Error: {exc}")
        raise


def _get_sync_db():
    """Get a synchronous SQLAlchemy session for Celery tasks."""
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker

    sync_url = settings.DATABASE_URL.replace("+asyncpg", "")
    engine = create_engine(sync_url)
    Session = sessionmaker(bind=engine)
    return Session()


@celery_app.task(bind=True, max_retries=2, default_retry_delay=30)
def generate_script(self, project_id: str, script_data: dict) -> dict:
    """Generate a complete script with scenes via local Ollama LLM."""
    logger.info(f"[generate_script] project={project_id}")

    topic = script_data.get("topic", "Untitled Topic")
    tone = script_data.get("tone", "professional")
    target_duration = int(script_data.get("target_duration", 60))
    language = script_data.get("language", "en")
    scene_count = int(script_data.get("scene_count", 5))
    target_word_count = int((target_duration / 60) * 140)

    system = (
        "You are an expert video scriptwriter. "
        "Write engaging, high-quality scripts with vivid scene descriptions. "
        f"Respond ONLY in valid JSON. Language: {language}."
    )

    prompt = f"""Write a video script about: {topic}

Requirements:
- Total target duration: {target_duration} seconds
- Number of scenes: {scene_count}
- Tone: {tone}
- Target word count (~140 words/min): {target_word_count}
- Language: {language}

Output STRICT JSON:
{{
  "title": "Compelling video title",
  "content": "Full narration text concatenated",
  "summary": "One paragraph summary",
  "scenes": [
    {{
      "scene_number": 1,
      "title": "Scene title",
      "narration": "Voiceover narration text -- vivid and engaging",
      "visual_description": "Detailed visual description for image generation",
      "duration": 12.5,
      "shot_type": "wide",
      "transition_in": "fade_in",
      "transition_out": "dissolve"
    }}
  ]
}}

Distribute durations so total ~ {target_duration}s. Make narration natural and conversational."""

    raw = _ollama_chat_sync(prompt, system=system, json_mode=True, temperature=0.75)

    # Parse JSON
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        logger.warning(f"[generate_script] JSON parse failed, raw:\n{raw[:500]}")
        start = raw.find("{")
        end = raw.rfind("}")
        if start >= 0 and end > start:
            parsed = json.loads(raw[start : end + 1])
        else:
            raise self.retry(exc=Exception("JSON parse failure"))

    scenes = parsed.get("scenes", [])
    content = parsed.get("content", "\n\n".join([s.get("narration", "") for s in scenes]))

    # Attach timing
    running_time = 0.0
    for i, scene in enumerate(scenes):
        scene.setdefault("scene_number", i + 1)
        dur = scene.get("duration", target_duration / scene_count)
        scene["start_time"] = running_time
        scene["end_time"] = running_time + dur
        running_time += dur

    # Persist to DB
    from uuid import UUID
    from datetime import datetime
    from src.models.project import Project, ProjectStatus
    from src.models.script import Script, Scene, Tone, ShotType, TransitionType, SceneStatus

    db = _get_sync_db()
    try:
        project_uuid = UUID(project_id)
        project = db.query(Project).filter(Project.id == project_uuid).first()

        if not project:
            raise Exception(f"Project {project_id} not found")

        # Delete any existing script+scenes for this project
        existing_script = db.query(Script).filter(Script.project_id == project_uuid).first()
        if existing_script:
            db.query(Scene).filter(Scene.script_id == existing_script.id).delete(synchronize_session=False)
            db.delete(existing_script)
            db.flush()

        # Create new script
        new_script = Script(
            project_id=project_uuid,
            content=content,
            tone=Tone.PROFESSIONAL if tone == "professional" else Tone.CASUAL,
            language=language,
            word_count=len(content.split()),
            estimated_duration=target_duration,
            version=1,
            ai_model=settings.OLLAMA_MODEL,
            ai_prompt=prompt[:4000],
        )
        db.add(new_script)
        db.flush()  # get script.id

        # Create scenes
        for s in scenes:
            scene = Scene(
                project_id=project_uuid,
                script_id=new_script.id,
                scene_number=int(s.get("scene_number", 1)),
                title=s.get("title", f"Scene {i + 1}"),
                description=s.get("visual_description", "")[:2000],
                narration=s.get("narration", ""),
                visual_description=s.get("visual_description", "")[:4000],
                duration=float(s.get("duration", target_duration / scene_count)),
                start_time=float(s.get("start_time", 0.0)),
                end_time=float(s.get("end_time", 0.0)),
                shot_type=ShotType.WIDE if s.get("shot_type", "wide") not in [e.value for e in ShotType] else ShotType(s.get("shot_type", "wide")),
                transition_in=TransitionType.FADE if s.get("transition_in", "fade_in") not in [e.value for e in TransitionType] else TransitionType(s.get("transition_in", "fade_in")),
                transition_out=TransitionType.DISSOLVE if s.get("transition_out", "dissolve") not in [e.value for e in TransitionType] else TransitionType(s.get("transition_out", "dissolve")),
                status=SceneStatus.PENDING,
            )
            db.add(scene)

        project.status = ProjectStatus.GENERATING_ASSETS
        project.title = parsed.get("title", project.title)
        project.updated_at = datetime.utcnow()

        db.commit()
        logger.info(f"[generate_script] Saved script {new_script.id} with {len(scenes)} scenes for project {project_id}")

        return {
            "project_id": project_id,
            "script_id": str(new_script.id),
            "title": parsed.get("title", f"{topic} -- Generated"),
            "content": content,
            "summary": parsed.get("summary", ""),
            "tone": tone,
            "language": language,
            "word_count": len(content.split()),
            "estimated_duration": target_duration,
            "scenes": scenes,
            "status": "completed",
        }
    except Exception as exc:
        db.rollback()
        logger.error(f"[generate_script] DB persist failed: {exc}")
        raise self.retry(exc=exc)
    finally:
        db.close()


@celery_app.task(bind=True, max_retries=2, default_retry_delay=30)
def generate_storyboard(self, project_id: str, script_id: str, script_data: dict) -> dict:
    """Generate storyboard image prompts for each scene via Ollama."""
    logger.info(f"[generate_storyboard] project={project_id}")

    scenes = script_data.get("scenes", [])
    style = script_data.get("image_style", "realistic")
    aspect = script_data.get("aspect_ratio", "16:9")

    system = (
        "You are a professional storyboard artist and prompt engineer. "
        "Create detailed image generation prompts for AI image models. "
        "Respond ONLY in valid JSON."
    )

    prompt = f"""For each scene below, create a detailed image generation prompt.
Style: {style}. Aspect ratio: {aspect}.

Scenes:
{json.dumps([s.get("visual_description", s.get("narration", "")) for s in scenes], indent=2)}

Output STRICT JSON:
{{
  "image_prompts": [
    {{
      "scene_number": 1,
      "character_prompt": "Detailed consistent character description",
      "background_prompt": "Detailed environment / background",
      "full_prompt": "Complete optimized AI image generation prompt",
      "style": "{style}",
      "aspect_ratio": "{aspect}"
    }}
  ]
}}
"""
    raw = _ollama_chat_sync(prompt, system=system, json_mode=True, temperature=0.7)

    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        start = raw.find("{")
        end = raw.rfind("}")
        parsed = json.loads(raw[start : end + 1]) if start >= 0 and end > start else {"image_prompts": []}

    # Persist image prompts to scene records
    from uuid import UUID
    from src.models.script import Scene

    db = _get_sync_db()
    try:
        image_prompts = parsed.get("image_prompts", [])
        project_uuid = UUID(project_id)
        db_scenes = db.query(Scene).filter(Scene.project_id == project_uuid).order_by(Scene.scene_number).all()
        for ip, db_scene in zip(image_prompts, db_scenes):
            db_scene.image_generation_prompt = ip.get("full_prompt", ip.get("character_prompt", ""))[:4000]
            db_scene.image_generation_negative_prompt = ""
            db_scene.ai_model = "ollama-prompt"
        db.commit()
        logger.info(f"[generate_storyboard] Updated {len(image_prompts)} scene image prompts")
    except Exception as exc:
        db.rollback()
        logger.error(f"[generate_storyboard] DB persist failed: {exc}")
    finally:
        db.close()

    return {
        "project_id": project_id,
        "script_id": script_id,
        "image_prompts": parsed.get("image_prompts", []),
        "status": "completed",
    }
