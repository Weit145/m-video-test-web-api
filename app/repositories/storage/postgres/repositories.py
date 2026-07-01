import logging
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.data import Data
from app.repositories.storage.models.data import Data as DataModel
from app.repositories.storage.models.stats import Stats as StatsModel
from app.repositories.storage.map.data import (
    map_to_domain,
    map_to_model,
)

logger = logging.getLogger(__name__)


class SQLAlchemyRepository:
    async def create_data(self, data: Data, session: AsyncSession) -> None:
        data_model = map_to_model(data)
        session.add(data_model)
        await session.commit()
        return

    async def get_data(
        self,
        session: AsyncSession,
        page: int,
        page_size: int,
    ) -> list[Data]:
        total = await self._get_total_data_count(session)
        if total is None:
            logger.debug("No data found in the database.")
            return []
        logger.debug(f"Total data count: {total}, page: {page}, page_size: {page_size}")
        offset = (page - 1) * page_size
        stmt = (
            select(DataModel)
            .offset(offset)
            .limit(page_size)
            .order_by(DataModel.created_at.desc())
        )
        result = await session.execute(stmt)
        list_data_model = list(result.scalars().all())
        logger.debug(f"Retrieved {len(list_data_model)} data entries from the database.")
        list_data = [map_to_domain(data_model) for data_model in list_data_model]
        return list_data

    async def get_stats(self, session: AsyncSession) -> dict[str, dict[str, int]]:
        data = await self._get_last_data(session)
        stats = await self._get_last_stats(session)
        logger.debug(f"Last data entry: {data}, Last stats snapshot: {stats}")
        should_rebuild_snapshot = stats is None or (
            data is not None and data.created_at > stats.created_at
        )
        if should_rebuild_snapshot:
            logger.debug("Rebuilding stats snapshot.")
            methods, status_codes = await self._get_stats_counts(session)
            self._save_stats_snapshot(methods, status_codes, session)
            return {
                "methods": methods,
                "status_codes": status_codes,
            }
        else:
            logger.debug("Using existing stats snapshot.")
        return {
            "methods": stats.methods,
            "status_codes": {
                str(status_code): count for status_code, count in stats.status_codes.items()
            },
        }

    async def _get_last_data(self, session: AsyncSession) -> Data | None:
        stmt = (
            select(DataModel)
            .order_by(DataModel.created_at.desc())
            .limit(1)
        )
        result = await session.execute(stmt)
        data_model = result.scalar_one_or_none()
        if data_model is None:
            return None
        return map_to_domain(data_model)

    async def _get_last_stats(self, session: AsyncSession) -> StatsModel | None:
        stmt = (
            select(StatsModel)
            .order_by(StatsModel.created_at.desc())
            .limit(1)
        )
        result = await session.execute(stmt)
        stats_model = result.scalar_one_or_none()
        return stats_model

    async def _get_stats_counts(self, session: AsyncSession) -> tuple[dict[str, int], dict[str, int]]:
        methods_stmt = (
            select(DataModel.method, func.count())
            .group_by(DataModel.method)
            .order_by(DataModel.method)
        )
        status_codes_stmt = (
            select(DataModel.status_code, func.count())
            .group_by(DataModel.status_code)
            .order_by(DataModel.status_code)
        )

        methods_result = await session.execute(methods_stmt)
        status_codes_result = await session.execute(status_codes_stmt)
        return (
            {method: count for method, count in methods_result.all()},
            {str(status_code): count for status_code, count in status_codes_result.all()},
        )

    def _save_stats_snapshot(
        self,
        methods: dict[str, int],
        status_codes: dict[str, int],
        session: AsyncSession,
    ) -> None:
        session.add(
            StatsModel(
                methods=methods,
                status_codes=status_codes,
            )
        )

    async def _get_total_data_count(self, session: AsyncSession) -> int:
        stmt = select(func.count()).select_from(DataModel)
        result = await session.execute(stmt)
        return result.scalar() or 0

repository = SQLAlchemyRepository()
