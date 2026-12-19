from datetime import UTC, datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


def utc_now() -> datetime:
    return datetime.now(UTC)


class Document(Base):
    __tablename__ = "documents"

    __table_args__ = (
        UniqueConstraint("tenant_id", "kb_id", "upload_hash", name="uq_documents_upload"),
    )
    # 迁移前的文档没有原文可供计算摘要，和索引失败的记录一样允许为空。
    upload_hash: Mapped[str | None] = mapped_column(String(64))

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    tenant_id: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    kb_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("knowledge_bases.id", ondelete="CASCADE"), index=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    source_type: Mapped[str] = mapped_column(String(32), nullable=False, default="text")
    status: Mapped[int] = mapped_column(Integer, nullable=False)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now
    )

    knowledge_base = relationship("KnowledgeBase", back_populates="documents")
    # 切片依附于文档。这里的级联只处理数据库记录，ES 需要单独清理。
    chunks = relationship("Chunk", back_populates="document", cascade="all, delete-orphan")

