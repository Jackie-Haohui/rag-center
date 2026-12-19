from sqlalchemy.orm import Session

from app.core.config import settings
from app.providers.embedding.openai_compatible import OpenAICompatibleEmbeddingProvider
from app.providers.keyword_search.elasticsearch import ElasticsearchKeywordSearchProvider
from app.providers.vectorstores.pgvector import PgVectorStore
from app.repositories.chunk_repository import ChunkRepository
from app.repositories.document_repository import DocumentRepository
from app.schemas.document import DocumentListItem, UploadDocumentData, UploadDocumentRequest
from app.services.indexing_service import IndexingService
from app.utils.text_splitter import TextSplitter


class DocumentService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.document_repository = DocumentRepository(db)
        self.chunk_repository = ChunkRepository(db)

    # 向量库和索引服务必须共用当前会话，写入失败时才能一起回滚。
    async def upload(self, request: UploadDocumentRequest) -> UploadDocumentData:
        indexing_service = IndexingService(
            self.db,
            embedding_provider=OpenAICompatibleEmbeddingProvider(),
            vector_store=PgVectorStore(self.db),
            keyword_search_provider=self._build_keyword_search_provider(),
            text_splitter=TextSplitter(
                chunk_size=settings.chunk_size,
                chunk_overlap=settings.chunk_overlap,
            ),
        )
        return await indexing_service.index_document(request)

    def list(self, tenant_id: str, kb_id: str | None = None) -> list[DocumentListItem]:
        documents = self.document_repository.list_by_tenant(tenant_id, kb_id)
        # 按文档 ID 一次查完切片数，列表里没切片的文档按 0 显示。
        chunk_counts = self.chunk_repository.count_by_documents([d.id for d in documents])
        return [
            DocumentListItem(
                document_id=d.id,
                kb_id=d.kb_id,
                title=d.title,
                status=d.status,
                error_message=d.error_message,
                chunk_count=chunk_counts.get(d.id, 0),
                created_at=d.created_at,
            )
            for d in documents
        ]

    def _build_keyword_search_provider(self):
        if settings.keyword_search_provider == "elasticsearch":
            return ElasticsearchKeywordSearchProvider()
        return None
