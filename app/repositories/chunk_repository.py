from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.models.chunk import Chunk
from app.models.document import Document
from app.utils.status import DocumentStatus


class ChunkRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def add_many(self, chunks: list[Chunk]) -> None:
        self.db.add_all(chunks)
        self.db.flush()

    def delete_by_document_id(self, document_id: str) -> None:
        stmt = delete(Chunk).where(Chunk.document_id == document_id)
        self.db.execute(stmt)
        self.db.flush()

    def resolve_keyword_hits(self, hits: list[dict], tenant_id: str, kb_id: str) -> list[dict]:
        # ES 里可能残留已回滚的切片，只用它的排名，正文从数据库取。
        scores = {}
        for hit in hits:
            if hit.get("chunk_id"):
                # 保留第一次命中的排名，数据库返回的行顺序不一定和 ES 一样。
                scores.setdefault(hit["chunk_id"], hit["bm25_score"])
        if not scores:
            return []
        stmt = (
            select(Chunk.id, Chunk.document_id, Chunk.title, Chunk.content)
            .join(Document, Document.id == Chunk.document_id)
            .where(
                Chunk.id.in_(scores.keys()),
                Chunk.tenant_id == tenant_id,
                Chunk.kb_id == kb_id,
                Document.tenant_id == tenant_id,
                Document.kb_id == kb_id,
                Document.status == DocumentStatus.SUCCESS,
            )
        )
        rows = {row.id: row for row in self.db.execute(stmt)}
        return [
            dict(
                chunk_id=key,
                document_id=rows[key].document_id,
                title=rows[key].title,
                content=rows[key].content,
                bm25_score=score,
            )
            for key, score in scores.items()
            if key in rows
        ]

    # 没有切片的文档不会出现在分组结果里，列表组装时需要补零。
    def count_by_documents(self, document_ids: list[str]) -> dict[str, int]:
        if not document_ids:
            return {}
        stmt = (
            select(Chunk.document_id, func.count(Chunk.id))
            .where(Chunk.document_id.in_(document_ids))
            .group_by(Chunk.document_id)
        )
        return {document_id: count for document_id, count in self.db.execute(stmt).all()}
