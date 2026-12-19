from typing import Any

from pydantic import BaseModel

from app.core.exceptions import ErrorCode


# 业务成功用 code=0 表示。失败时 data 也可能带字段校验详情。
class ApiResponse(BaseModel):
    code: int = 0
    msg: str = "success"
    data: Any = None


def success_response(data: Any) -> dict:
    return {"code": 0, "msg": "success", "data": data}


def error_response(code: int | ErrorCode, msg: str | None = None, data: Any = None) -> dict:
    if isinstance(code, ErrorCode):
        return {"code": code.code, "msg": msg or code.msg, "data": data}
    return {"code": code, "msg": msg or "请求失败", "data": data}
