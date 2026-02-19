from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    YOU_API_KEY: str = "demo"
    DATABASE_URL: str = "sqlite+aiosqlite:///./sentinelai.db"
    REDIS_URL: str = "redis://localhost:6379/0"
    CACHE_TTL: int = 3600
    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "INFO"
    API_VERSION: str = "v1"
    RATE_LIMIT_PER_MINUTE: int = 10
    DEMO_MODE: bool = False  # Set to True to use mock data
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
