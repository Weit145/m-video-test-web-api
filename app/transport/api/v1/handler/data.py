import logging
from fastapi import APIRouter, status, Body, Query, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Annotated
from app.repositories.storage.postgres.db_helper import db_helper
from app.transport.api.v1.schemas.data import (
    CreateData,
    OutData,
)
from app.transport.api.v1.map.data import (
    map_to_domain,
    map_to_dto,
)
from app.transport.api.v1.map.err import map_error_to_http_status_code
from app.usecase.service import service

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Data"])


@router.post("/data", status_code=status.HTTP_201_CREATED)
async def create_data(
    data: Annotated[CreateData, Body(title="The log data")],
    session: Annotated[AsyncSession, Depends(db_helper.get_session)],
)->None:  
    try:
        logger.debug(f"Request data: {data}")
        domain_data = map_to_domain(data)
        logger.debug(f"Map to domain_data: {domain_data}")
        await service.create_data(domain_data, session)
    except Exception as e:
        logger.error(f"Error: {e}")
        map_error_to_http_status_code(e)
    return 

@router.get("/data", status_code=status.HTTP_200_OK, response_model=list[OutData])
async def get_data(
    session: Annotated[AsyncSession, Depends(db_helper.get_session)],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> list[OutData]:
    try:
        logger.debug(f"Request page: {page}, page_size: {page_size}")
        list_domain_data = await service.get_data(session, page, page_size)
        logger.debug(f"Retrieved list_domain_data: {list_domain_data}")
        out_data_list = [map_to_dto(domain_data) for domain_data in list_domain_data]
        logger.debug(f"Map to out_data_list: {out_data_list}")
        return out_data_list
    except Exception as e:
        logger.error(f"Error: {e}")
        map_error_to_http_status_code(e)
        return []