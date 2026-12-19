from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.document import Document
from app.utils.status import DocumentStatus


class DocumentRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    # 摘要只在同一租户、同一个库里去重，跨库上传相同文件是允许的。
    def find_upload(self, tenant_id: str, kb_id: str, digest: str) -> Document | None:
        return self.db.scalar(
            select(Document).filter_by(tenant_id=tenant_id, kb_id=kb_id, upload_hash=digest)
        )

    def create(self, document: Document) -> Document:
        self.db.add(document)
        self.db.flush()
        return document

    def update_status(
        self,
        document: Document,
        *,
        status: int,
        error_message: str | None = None,
    ) -> Document:
        if status == DocumentStatus.FAILED:
            # 失败记录留给排查用，清空摘要后同一份文件才能重试。
            document.upload_hash = None
        document.status = status
        document.error_message = error_message
        self.db.flush()
        return document

    def list_by_tenant(self, tenant_id: str, kb_id: str | None = None) -> list[Document]:
        stmt = select(Document).where(Document.tenant_id == tenant_id)
        if kb_id:
            stmt = stmt.where(Document.kb_id == kb_id)
        stmt = stmt.order_by(Document.created_at.desc())
        return list(self.db.scalars(stmt))
