from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from fastapi_app.core.models import db_helper


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    async for session in db_helper.session_getter():
        yield session
