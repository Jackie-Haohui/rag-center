from pydantic import BaseModel


class RerankCandidate(BaseModel):
    chunk_id: str
    document_id: str
    title: str
    content: str
    vector_score: float


# 模型可能打乱候选顺序，匹配分数时看 chunk_id，不看数组位置。
class RerankRanking(BaseModel):
    chunk_id: str
    rerank_score: float
    reason: str | None = None

