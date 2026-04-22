"""AI Research -- wired to local Ollama LLM (free), persists to DB."""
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
    temperature: float = 0.5,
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
def research_topic(self, project_id: str, topic: str, language: str = "en") -> dict:
    """Research a topic via local LLM (general knowledge, no internet). Persist findings to project settings."""
    logger.info(f"[research_topic] project={project_id} topic={topic}")

    system = (
        "You are a senior research analyst. "
        "Produce structured, factual research reports suitable for video scripts. "
        "Respond ONLY in valid JSON."
    )

    prompt = f"""Research the topic \"{topic}\" thoroughly.
Language: {language}.

Produce a structured report with these sections.
Output STRICT JSON:
{{
  "summary": "2-3 paragraph comprehensive overview",
  "key_points": [
    "Key insight 1",
    "Key insight 2",
    "Key insight 3"
  ],
  "facts": [
    {{"claim": "Specific fact", "confidence": 0.92, "sources": ["General knowledge / reasoning"]}},
    {{"claim": "Another fact", "confidence": 0.88, "sources": []}}
  ],
  "outline": [
    {{"title": "Introduction", "points": ["Hook idea", "Context"]}},
    {{"title": "Main Section", "points": ["Point 1", "Point 2", "Point 3"]}},
    {{"title": "Conclusion", "points": ["Key takeaway", "Call to action"]}}
  ],
  "estimated_duration_seconds": 120
}}

Be specific, include names, dates, and concrete details where possible."""

    raw = _ollama_chat_sync(prompt, system=system, json_mode=True, temperature=0.5)

    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        start = raw.find("{")
        end = raw.rfind("}")
        parsed = json.loads(raw[start : end + 1]) if start >= 0 and end > start else {}

    # Persist to project.settings
    from uuid import UUID
    from datetime import datetime
    from src.models.project import Project, ProjectStatus

    db = _get_sync_db()
    try:
        project_uuid = UUID(project_id)
        project = db.query(Project).filter(Project.id == project_uuid).first()
        if project:
            project.settings["research"] = {
                "topic": topic,
                "language": language,
                "summary": parsed.get("summary", ""),
                "key_points": parsed.get("key_points", []),
                "facts": parsed.get("facts", []),
                "outline": parsed.get("outline", []),
                "estimated_duration": parsed.get("estimated_duration_seconds", 120),
                "completed_at": datetime.utcnow().isoformat(),
            }
            # If project was in RESEARCHING state, move back to DRAFT
            if project.status.value == "researching":
                project.status = ProjectStatus.DRAFT
            project.updated_at = datetime.utcnow()
            db.commit()
            logger.info(f"[research_topic] Saved research to project {project_id}")
        else:
            logger.warning(f"[research_topic] Project {project_id} not found for saving research")
    except Exception as exc:
        db.rollback()
        logger.error(f"[research_topic] DB persist failed: {exc}")
    finally:
        db.close()

    return {
        "project_id": project_id,
        "topic": topic,
        "language": language,
        "summary": parsed.get("summary", ""),
        "key_points": parsed.get("key_points", []),
        "facts": parsed.get("facts", []),
        "outline": parsed.get("outline", []),
        "estimated_duration_seconds": parsed.get("estimated_duration_seconds", 120),
        "status": "completed",
    }
