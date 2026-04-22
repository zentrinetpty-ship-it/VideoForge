"""Configuration file for Celery."""
from celery import Celery
from src.core.config import settings

celery_app = Celery(
    "videoforge",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=[
        "src.services.ai.research",
        "src.services.ai.script",
        "src.services.ai.image",
        "src.services.ai.voice",
        "src.services.ai.scenefy",
        "src.services.video.renderer",
        "src.services.video.processor",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,  # 1 hour
    task_soft_time_limit=3300,  # 55 minutes
    worker_prefetch_multiplier=1,
    task_routes={
        "src.services.video.renderer.*": {"queue": "video_render"},
        "src.services.ai.image.*": {"queue": "image_generation"},
        "src.services.ai.script.*": {"queue": "script_generation"},
        "src.services.ai.research.*": {"queue": "research"},
    },
)

if __name__ == "__main__":
    celery_app.start()
