import logging
from .core.logging import setup_logging

from contextlib import asynccontextmanager
import uvicorn

from fastapi import FastAPI, status
from .transport.api.v1.handler.data import router as data
from .transport.api.v1.handler.stats import router as stats

logger = logging.getLogger(__name__)
setup_logging()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    logger.info("Запуск приложения")
    yield
    logger.info("Остановка приложения")


app = FastAPI(
    lifespan=lifespan,
    title="M-Video TEST",
)

app.include_router(data, prefix="/api")
app.include_router(stats, prefix="/api")


@app.get("/_info", status_code=status.HTTP_200_OK)
async def info():
    return status.HTTP_200_OK


if __name__ == "__main__":
    uvicorn.run("app.main:app", reload=True)
