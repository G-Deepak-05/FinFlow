import logging
from minio import Minio
from app.core.config import settings

logger = logging.getLogger(__name__)

# Initialize MinIO client
minio_client = Minio(
    settings.MINIO_ENDPOINT,
    access_key=settings.MINIO_ACCESS_KEY,
    secret_key=settings.MINIO_SECRET_KEY,
    secure=settings.MINIO_SECURE
)


def init_minio() -> None:
    """Ensure the target CSV import bucket exists."""
    try:
        if not minio_client.bucket_exists(settings.MINIO_BUCKET_NAME):
            minio_client.make_bucket(settings.MINIO_BUCKET_NAME)
            logger.info(f"Created MinIO bucket: {settings.MINIO_BUCKET_NAME}")
        else:
            logger.info(f"MinIO bucket '{settings.MINIO_BUCKET_NAME}' already exists")
    except Exception as e:
        logger.error(f"Failed to initialize MinIO: {e}")
