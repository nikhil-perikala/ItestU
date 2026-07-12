from contextlib import asynccontextmanager

from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

from app.config import get_settings

settings = get_settings()


@asynccontextmanager
async def get_checkpointer():
    async with AsyncPostgresSaver.from_conn_string(settings.database_url_sync) as saver:
        yield saver


async def setup_checkpointer() -> None:
    """Create LangGraph's checkpoint tables if they don't exist yet. Idempotent."""
    async with get_checkpointer() as saver:
        await saver.setup()
