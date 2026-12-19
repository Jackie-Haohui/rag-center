from abc import ABC, abstractmethod


class LLMProviderError(Exception):
    pass


# 重排服务只读解析好的 JSON，各模型不同的响应格式由实现类处理。
class LLMProvider(ABC):
    @abstractmethod
    async def chat_json(
        self,
        *,
        system_prompt: str,
        user_payload: dict,
        temperature: float = 0.0,
        timeout_seconds: int | None = None,
    ) -> dict:
        pass

