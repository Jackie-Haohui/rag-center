from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.common import success_response
from app.schemas.rag import RetrieveRequest
from app.services.rag_service import RagService

router = APIRouter(prefix="/rag", tags=["rag"])


# 接口返回带出处的原文切片。启用大模型时，它参与重排，不负责撰写诊断或回答。
@router.post("/retrieve")
async def retrieve(request: RetrieveRequest, db: Session = Depends(get_db)) -> dict:
    data = await RagService(db).retrieve(request)
    return success_response(data.model_dump(mode="json"))

