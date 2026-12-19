from sqlalchemy.orm import DeclarativeBase


# 所有表共用一份 metadata，Alembic 据此比较模型和现有表结构。
class Base(DeclarativeBase):
    pass

