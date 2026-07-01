import logging
from fastapi import APIRouter, status, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Annotated
from app.repositories.storage.postgres.db_helper import db_helper
from app.transport.api.v1.schemas.stats import (
    Stats,
)
from app.usecase.service import service

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Stats"])

@router.get("/stats", status_code=status.HTTP_200_OK, response_model=Stats)
async def get_stats(
    session: Annotated[AsyncSession, Depends(db_helper.get_session)],
) -> Stats:
    try:
        logger.debug("Requesting stats")
        result = Stats.model_validate(await service.get_stats(session))
        logger.debug(f"Retrieved stats: {result}")
        return result
    except Exception as e:
        logger.error(f"Error: {e}")
        raise e
