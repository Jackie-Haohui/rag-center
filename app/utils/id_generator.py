from uuid import uuid4


# 写入前就生成字符串 ID，数据库和 ES 可以直接共用同一个值。
def generate_uuid() -> str:
    return str(uuid4())

