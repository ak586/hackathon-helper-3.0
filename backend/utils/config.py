# backend/utils/config.py
# ─────────────────────────────────────────────
# Centralised settings — reads from .env file
# ─────────────────────────────────────────────
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # JWT
    SECRET_KEY: str = "change-me-in-production-at-least-32-chars!!"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # DB
    DATABASE_URL: str = "sqlite:///./auth.db"

    # App
    APP_NAME: str = "AI Hackathon Auth"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    VECTORSTORE_DIR: str = "backend/vectorstore/chroma_db"

    # CORS
    ALLOWED_ORIGINS: str = "http://localhost:8501,http://127.0.0.1:8501"

    # Azure OpenAI settings
    AZURE_OPENAI_API_KEY: str = ""
    AZURE_OPENAI_ENDPOINT: str = ""
    AZURE_OPENAI_API_VERSION: str = "2024-02-01"
    AZURE_OPENAI_DEPLOYMENT_NAME: str = "genailab-maas-DeepSeek-V3-0324"
    AZURE_OPENAI_EMBEDDING_DEPLOYMENT_NAME: str = "genailab-maas-text-embedding-3-large"


    @property
    def origins_list(self) -> list[str]:
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",")]

    class Config:
        env_file = ".env"
        extra = "allow"          # allow future keys (LLM keys, etc.)


@lru_cache()
def get_settings() -> Settings:
    """Cached settings — call get_settings() anywhere in the app."""
    return Settings()
