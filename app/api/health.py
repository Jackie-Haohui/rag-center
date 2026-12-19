from fastapi import APIRouter
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from app.core.logging import get_logger
from app.db.session import engine
from app.models import Document

router = APIRouter(prefix="/health", tags=["health"])
logger = get_logger(__name__)


@router.get("/live")
def live() -> dict:
    return {"status": "ok"}


# 只检查连接和新迁移的列，不查患者数据，也不调用模型。
@router.get("/db")
def database_health() -> JSONResponse:
    try:
        with engine.connect() as conn:
            conn.execute(select(Document.upload_hash).limit(0))
    except SQLAlchemyError:
        logger.exception("Database or document schema unavailable")
        return JSONResponse({"status": "unavailable"}, status_code=503)
    return JSONResponse({"status": "ok"})
