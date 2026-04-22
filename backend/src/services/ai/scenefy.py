"""AI Scene service — wired to local Ollama LLM (free)."""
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
    max_tokens: int = 2000,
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


@celery_app.task(bind=True, max_retries=2, default_retry_delay=30)
def regenerate_scene(self, scene_id: str, current_narration: str = "", current_visual: str = "", style: str = "realistic") -> dict:
    """Regenerate a single scene's narration and visual description via local LLM."""
    logger.info(f"[regenerate_scene] scene={scene_id}")

    system = (
        "You are an expert video scriptwriter and visual storyteller. "
        "Rewrite and improve scene content. Respond ONLY in valid JSON."
    )

    prompt = f"""Rewrite and improve this scene.

Current narration: {current_narration or '(none)'}
Current visual description: {current_visual or '(none)'}
Style: {style}

Output STRICT JSON:
{{
    "narration": "Improved voiceover narration — vivid, natural, engaging",
    "visual_description": "Detailed visual description for an AI image generator, {style} style",
    "title": "Scene title",
    "shot_type": "wide",
    "transition_in": "dissolve",
    "transition_out": "dissolve"
}}
"""

    raw = _ollama_chat_sync(prompt, system=system, json_mode=True, temperature=0.75)

    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        start = raw.find("{")
        end = raw.rfind("}")
        parsed = json.loads(raw[start : end + 1]) if start >= 0 and end > start else {}

    return {
        "scene_id": scene_id,
        "status": "completed",
        "narration": parsed.get("narration", current_narration),
        "visual_description": parsed.get("visual_description", current_visual),
        "title": parsed.get("title", ""),
        "shot_type": parsed.get("shot_type", "wide"),
        "transition_in": parsed.get("transition_in", "dissolve"),
        "transition_out": parsed.get("transition_out", "dissolve"),
    }
