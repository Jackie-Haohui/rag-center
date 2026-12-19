from sqlalchemy.orm import Session

from app.core.logging import get_logger
from app.models.knowledge_base import KnowledgeBase
from app.repositories.knowledge_base_repository import KnowledgeBaseRepository
from app.schemas.knowledge_base import CreateKnowledgeBaseRequest, KnowledgeBaseData
from app.utils.id_generator import generate_uuid

logger = get_logger(__name__)


class KnowledgeBaseService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repository = KnowledgeBaseRepository(db)

    def create(self, request: CreateKnowledgeBaseRequest) -> KnowledgeBaseData:
        logger.info(
            "BUSINESS_NODE | create_knowledge_base_start | tenant_id=%s | name=%s",
            request.tenant_id,
            request.name,
        )
        knowledge_base = KnowledgeBase(
            id=generate_uuid(),
            tenant_id=request.tenant_id,
            name=request.name,
            description=request.description,
        )
        self.repository.create(knowledge_base)
        self.db.commit()
        # 创建时间由模型在写入时填充，回读后再组装给前端的结果。
        self.db.refresh(knowledge_base)

        logger.info(
            "BUSINESS_NODE | create_knowledge_base_success | tenant_id=%s | kb_id=%s",
            knowledge_base.tenant_id,
            knowledge_base.id,
        )
        return KnowledgeBaseData(
            kb_id=knowledge_base.id,
            name=knowledge_base.name,
            tenant_id=knowledge_base.tenant_id,
            created_at=knowledge_base.created_at,
        )

    def list(self, tenant_id: str) -> list[KnowledgeBaseData]:
        knowledge_bases = self.repository.list_by_tenant(tenant_id)
        return [
            KnowledgeBaseData(
                kb_id=kb.id,
                name=kb.name,
                tenant_id=kb.tenant_id,
                description=kb.description,
                created_at=kb.created_at,
            )
            for kb in knowledge_bases
        ]
