from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Project metadata
    PROJECT_NAME: str = "Financial News App"
    PROJECT_VERSION: str = "0.1.0"

    # Database configuration
    DATABASE_URL: str

    # Redis configuration
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379

    # Polling service interval in minutes
    POLLING_INTERVAL_MINUTES: int = 15

    # Cache time-to-live in seconds
    CACHE_TTL_SECONDS: int = 300

    # Security / JWT Settings
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Data retention settings
    NEWS_RETENTION_DAYS: int = 30

    # Pydantic settings configuration
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()