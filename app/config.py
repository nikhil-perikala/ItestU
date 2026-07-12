import asyncio
import sys
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

# psycopg (used by the LangGraph Postgres checkpointer) requires the selector
# event loop on Windows; the default ProactorEventLoop can't run it async.
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+asyncpg://itestu:itestu@localhost:5433/itestu"
    database_url_sync: str = "postgresql://itestu:itestu@localhost:5433/itestu"

    redis_url: str = "redis://localhost:6379/0"

    s3_endpoint_url: str = ""
    s3_bucket: str = "itestu-evidence"
    s3_access_key: str = ""
    s3_secret_key: str = ""

    anthropic_api_key: str = ""
    openai_api_key: str = ""

    auto_approve: bool = False

    environment: str = "local"
    log_level: str = "INFO"


@lru_cache
def get_settings() -> Settings:
    return Settings()
