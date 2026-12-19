from abc import ABC, abstractmethod


# 批量接口的返回顺序必须和输入一致，索引服务按位置配对原文与向量。
class EmbeddingProvider(ABC):
    @abstractmethod
    async def embed_texts(self, texts: list[str]) -> list[list[float]]:
        pass

    @abstractmethod
    async def embed_query(self, query: str) -> list[float]:
        pass

