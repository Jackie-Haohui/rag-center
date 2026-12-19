from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.common import success_response
from app.schemas.knowledge_base import CreateKnowledgeBaseRequest
from app.services.knowledge_base_service import KnowledgeBaseService

router = APIRouter(prefix="/knowledge-bases", tags=["knowledge-bases"])


# 创建后返回 kb_id，后续上传和检索都用这个 ID，不依赖知识库名称。
@router.post("/create")
def create_knowledge_base(request: CreateKnowledgeBaseRequest, db: Session = Depends(get_db)) -> dict:
    data = KnowledgeBaseService(db).create(request)
    return success_response(data.model_dump(mode="json"))


@router.get("")
def list_knowledge_bases(tenant_id: str, db: Session = Depends(get_db)) -> dict:
    data = KnowledgeBaseService(db).list(tenant_id)
    return success_response([item.model_dump(mode="json") for item in data])

