"""MinIO/S3 client wrapper."""
from typing import Optional

from minio import Minio

from src.core.config import settings


class MinioClient:
    """MinIO client singleton."""

    _client: Optional[Minio] = None

    @classmethod
    def get_client(cls) -> Minio:
        """Get or create MinIO client."""
        if cls._client is None:
            cls._client = Minio(
                settings.S3_ENDPOINT.replace("http://", "").replace("https://", "").replace(":9000", ""),
                access_key=settings.S3_ACCESS_KEY,
                secret_key=settings.S3_SECRET_KEY,
                secure=settings.S3_USE_SSL,
            )
            # Ensure bucket exists
            if not cls._client.bucket_exists(settings.S3_BUCKET_NAME):
                cls._client.make_bucket(settings.S3_BUCKET_NAME)
        return cls._client

    @classmethod
    def reset_client(cls) -> None:
        """Reset client (for testing)."""
        cls._client = None


minio_client = MinioClient()
