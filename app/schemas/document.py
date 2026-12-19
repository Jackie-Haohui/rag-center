from datetime import datetime

from pydantic import BaseModel, Field


class UploadDocumentRequest(BaseModel):
    tenant_id: str = Field(min_length=1, max_length=128)
    kb_id: str = Field(min_length=1, max_length=36)
    title: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1)


class UploadDocumentData(BaseModel):
    document_id: str
    kb_id: str
    status: int
    chunk_count: int
    # 复用成功时返回原文档 ID 和原切片数，前端据此提示用户。
    reused: bool = False


# 列表只展示索引状态和数量，正文要等检索命中后再返回。
class DocumentListItem(BaseModel):
    document_id: str
    kb_id: str
    title: str
    status: int
    error_message: str | None = None
    chunk_count: int = 0
    created_at: datetime
