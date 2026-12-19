# 集中加载有相互引用的模型，确保 ORM 能按类名找到关联表。
from app.models.chunk import Chunk
from app.models.document import Document
from app.models.knowledge_base import KnowledgeBase
from app.models.retrieval_log import RetrievalLog

__all__ = ["Chunk", "Document", "KnowledgeBase", "RetrievalLog"]

