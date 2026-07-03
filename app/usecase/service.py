import logging

from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.data import (
    Data,
)
from app.domain.err import (
    InternalError
)
from app.repositories.storage.postgres.repositories import repository

logger = logging.getLogger(__name__)


class Service:
    def __init__(self)->None:
        self.repo = repository

    async def create_data(
        self,
        data: Data,
        session: AsyncSession,
    ) -> None:
        try:
            await self.repo.create_data(data, session)
        except Exception as _:
            raise InternalError()
        logger.info(f"Data created successfully with ID: {data.id}")
        return 
    
    async def get_data(
        self,
        session: AsyncSession,
        page: int = 1,
        page_size: int = 20,
    ) -> list[Data]:
        try:
            result = await self.repo.get_data(session, page, page_size)
            if result is None:
                return []
        except Exception as _:
            raise InternalError()
        return result

    async def get_stats(self, session: AsyncSession) -> dict[str, dict[str, int]]:
        try:
            return await self.repo.get_stats(session)
        except Exception as _:
            raise InternalError()

service = Service()
