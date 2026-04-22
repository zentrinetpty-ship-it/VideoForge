"""
Unified AI Client for VideoForge
Supports:
  - Text (script, research)  -> Ollama / Hermes3 (local, free)
  - Image generation         -> Pollinations.ai (free, no key)
  - Voice / TTS              -> Kokoro TTS (local, localhost:7880)
  - Embeddings / helpers     -> Ollama (optional)

No paid API keys required.
"""
import asyncio
import base64
import json
import logging
import os
import time
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import quote

import httpx

from src.core.config import settings

logger = logging.getLogger(__name__)


class LLMClient:
    """Client for text generation via local Ollama."""

    def __init__(self, base_url: Optional[str] = None, model: Optional[str] = None):
        self.base_url = (base_url or settings.OLLAMA_BASE_URL).rstrip("/")
        self.model = model or settings.OLLAMA_MODEL
        self.timeout = 300  # LLM generation can be slow
        self.client = httpx.AsyncClient(timeout=self.timeout)

    async def generate(
        self,
        prompt: str,
        system: Optional[str] = None,
        max_tokens: int = 4000,
        temperature: float = 0.7,
        json_mode: bool = False,
    ) -> str:
        """Generate text from a prompt (simple interface)."""
        messages: List[Dict[str, str]] = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        payload: Dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            },
        }
        if json_mode:
            payload["format"] = "json"

        url = f"{self.base_url}/api/chat"
        try:
            resp = await self.client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()
            return data.get("message", {}).get("content", "")
        except httpx.HTTPError as exc:
            logger.error(f"[LLM] Request failed: {exc}")
            raise

    async def close(self):
        await self.client.aclose()


class ImageClient:
    """Client for image generation via Pollinations.ai (free)."""

    BASE = "https://image.pollinations.ai/prompt"

    @staticmethod
    def build_url(prompt: str, width: int = 1024, height: int = 576, seed: Optional[int] = None, nologo: bool = True) -> str:
        """Build a pollinations image URL."""
        encoded = quote(prompt, safe="")
        url = f"{ImageClient.BASE}/{encoded}?width={width}&height={height}"
        if seed is not None:
            url += f"&seed={seed}"
        if nologo:
            url += "&nologo=true"
        return url

    @staticmethod
    async def generate(prompt: str, width: int = 1024, height: int = 576, seed: Optional[int] = None) -> bytes:
        """Download generated image bytes."""
        url = ImageClient.build_url(prompt, width, height, seed)
        async with httpx.AsyncClient(timeout=120) as client:
            resp = await client.get(url)
            resp.raise_for_status()
            return resp.content

    @staticmethod
    def generate_sync(prompt: str, width: int = 1024, height: int = 576, seed: Optional[int] = None) -> bytes:
        """Synchronous version (use in Celery tasks)."""
        url = ImageClient.build_url(prompt, width, height, seed)
        return httpx.get(url, timeout=120).content


class VoiceClient:
    """Client for TTS via local Kokoro server."""

    def __init__(self, base_url: Optional[str] = None):
        self.base_url = (base_url or settings.KOKORO_BASE_URL).rstrip("/")

    async def generate(
        self,
        text: str,
        voice: str = "af_bella",
        speed: float = 1.0,
        return_b64: bool = False,
    ) -> Dict[str, Any]:
        """Call Kokoro TTS endpoint asynchronously."""
        payload = {
            "text": text,
            "voice": voice,
            "speed": speed,
            "format": "wav",
            "return_type": "base64" if return_b64 else "file",
        }
        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(f"{self.base_url}/tts", json=payload)
            resp.raise_for_status()
            return resp.json()

    def generate_sync(
        self,
        text: str,
        voice: str = "af_bella",
        speed: float = 1.0,
    ) -> bytes:
        """Synchronous TTS for Celery tasks. Returns raw WAV bytes."""
        import requests  # requests is lighter for sync Celery
        payload = {
            "text": text,
            "voice": voice,
            "speed": speed,
            "format": "wav",
            "return_type": "file",
        }
        resp = requests.post(f"{self.base_url}/tts", json=payload, timeout=60)
        resp.raise_for_status()
        return resp.content


class AIClient:
    """Unified access to all AI services."""

    def __init__(self):
        self.llm = LLMClient()
        self.image = ImageClient()
        self.voice = VoiceClient()

    async def close(self):
        await self.llm.close()


ai_client = AIClient()
