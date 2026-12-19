from abc import ABC, abstractmethod


# 输入是召回阶段的候选，top_n 限制重排后保留的条数。
class RerankProvider(ABC):
    @abstractmethod
    async def rerank(
        self,
        *,
        query: str,
        chunks: list[dict],
        top_n: int,
    ) -> list[dict]:
        pass

