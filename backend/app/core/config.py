"""Configuration management for TrustGuard AI Backend."""
from functools import lru_cache
from typing import List, Optional
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    APP_NAME: str = "TrustGuard AI"
    APP_VERSION: str = "0.1.0"
    ENVIRONMENT: str = "development"  # development, staging, production
    DEBUG: bool = True
    API_PREFIX: str = "/api/v1"

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    WORKERS: int = 1

    # Database
    DATABASE_URL: str = "postgresql+psycopg://trustguard:trustguard@localhost:5432/trustguard"
    DATABASE_POOL_SIZE: int = 20
    DATABASE_MAX_OVERFLOW: int = 10
    DATABASE_POOL_TIMEOUT: int = 30

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_MAX_CONNECTIONS: int = 50

    # MinIO / S3
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    MINIO_BUCKET: str = "trustguard-evidence"
    MINIO_SECURE: bool = False
    MINIO_REGION: str = "us-east-1"

    # Authentication
    SECRET_KEY: str = "dev-secret-key-change-in-production-min-32-chars"
    ALGORITHM: str = "RS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    CSRF_SECRET: str = "dev-csrf-secret-change-in-production"

    # Argon2
    ARGON2_MEMORY_COST: int = 65536  # 64 MB
    ARGON2_TIME_COST: int = 3
    ARGON2_PARALLELISM: int = 4
    ARGON2_HASH_LEN: int = 32
    ARGON2_SALT_LEN: int = 16

    # CORS
    CORS_ORIGINS: List[str] = Field(default_factory=lambda: ["http://localhost:3000"])

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, v: str | List[str]) -> List[str]:
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v

    # WebSocket
    WS_HEARTBEAT_INTERVAL: int = 30
    WS_MAX_MESSAGE_SIZE: int = 1024 * 1024  # 1 MB

    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"
    CELERY_TASK_TRACK_STARTED: bool = True
    CELERY_TASK_TIME_LIMIT: int = 300  # 5 minutes
    CELERY_WORKER_PREFETCH_MULTIPLIER: int = 1

    # External Providers (keys stored in Vault, not here)
    PINDROP_API_URL: str = "https://api.pindrop.com/v1"
    REALITY_DEFENDER_API_URL: str = "https://api.realitydefender.com/v1"
    HIVE_API_URL: str = "https://api.thehive.ai/v1"
    SENSITY_API_URL: str = "https://api.sensity.ai/v1"
    ATTESTIV_API_URL: str = "https://api.attestiv.com/v1"
    ELEVENLABS_API_URL: str = "https://api.elevenlabs.io/v1"

    # Monitoring
    OTEL_EXPORTER_OTLP_ENDPOINT: str = "http://localhost:4317"
    PROMETHEUS_METRICS_PORT: int = 9090

    # Rate Limiting
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_WINDOW: int = 60  # seconds

    # File Upload
    MAX_FILE_SIZE: int = 500 * 1024 * 1024  # 500 MB
    MAX_FILES_PER_INVESTIGATION: int = 20
    ALLOWED_VIDEO_TYPES: List[str] = ["video/mp4", "video/quicktime", "video/webm"]
    ALLOWED_AUDIO_TYPES: List[str] = ["audio/wav", "audio/mpeg", "audio/mp4"]
    ALLOWED_IMAGE_TYPES: List[str] = ["image/jpeg", "image/png", "image/webp"]
    ALLOWED_DOCUMENT_TYPES: List[str] = ["application/pdf"]

    # ClamAV
    CLAMAV_HOST: str = "localhost"
    CLAMAV_PORT: int = 3310

    # Feature Flags
    ENABLE_SKILL_SANDBOX: bool = True
    ENABLE_BOARDROOM: bool = True
    ENABLE_MARKETING: bool = True
    ENABLE_3D_TOWN: bool = True

    # Cost Control
    MAX_DAILY_COST_USD: float = 100.0
    MAX_INVESTIGATION_COST_USD: float = 10.0
    DEFAULT_MODEL: str = "claude-sonnet-5-5"

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"  # json or console
    LOG_FILE: Optional[str] = None  # Optional log file path (e.g., "/var/log/trustguard/app.log")
    LOG_ROTATION: str = "daily"  # daily, hourly, size
    LOG_RETENTION_DAYS: int = 30
    LOG_MAX_FILE_SIZE_MB: int = 100

    # Pagination
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()