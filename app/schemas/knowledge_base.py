from datetime import datetime

from pydantic import BaseModel, Field


# 新建时只接收归属和描述信息，主键和创建时间由服务端生成。
class CreateKnowledgeBaseRequest(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str | None = None
    tenant_id: str = Field(min_length=1, max_length=128)


class KnowledgeBaseData(BaseModel):
    kb_id: str
    name: str
    tenant_id: str
    description: str | None = None
    created_at: datetime

