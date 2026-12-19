from app.providers.rerank.base import RerankProvider


class NoopRerankProvider(RerankProvider):
    async def rerank(
        self,
        *,
        query: str,
        chunks: list[dict],
        top_n: int,
    ) -> list[dict]:
        # 关闭重排时沿用原顺序，仍然按接口约定返回 rerank_score。
        return [{**chunk, "rerank_score": None} for chunk in chunks[:top_n]]

