from fastapi import APIRouter

from app.api.v1.routes import documents, knowledge_bases, rag

# 版本号只在这里加一次。各业务路由只管自己的路径。
api_router = APIRouter(prefix="/api/v1")
api_router.include_router(knowledge_bases.router)
api_router.include_router(documents.router)
api_router.include_router(rag.router)

