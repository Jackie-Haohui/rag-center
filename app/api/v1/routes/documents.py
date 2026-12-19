from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.common import success_response
from app.schemas.document import UploadDocumentRequest
from app.services.document_service import DocumentService

router = APIRouter(prefix="/documents", tags=["documents"])


# 请求里直接传正文。文件读取在浏览器完成，后端不接收本地路径。
@router.post("/upload")
async def upload_document(request: UploadDocumentRequest, db: Session = Depends(get_db)) -> dict:
    data = await DocumentService(db).upload(request)
    return success_response(data.model_dump(mode="json"))


# 不传 kb_id 时列出当前租户下的全部文档，包括索引失败的记录。
@router.get("")
def list_documents(tenant_id: str, kb_id: str | None = None, db: Session = Depends(get_db)) -> dict:
    data = DocumentService(db).list(tenant_id, kb_id)
    return success_response([item.model_dump(mode="json") for item in data])

