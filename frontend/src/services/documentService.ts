import { http } from "@/lib/http";
import type {
  ApiResponse,
  DocumentListItem,
  UploadDocumentData,
  UploadDocumentRequest,
} from "@/types/api";

// 这里发送的是浏览器读出的正文，后端接口接收 JSON。
export async function uploadDocument(payload: UploadDocumentRequest) {
  const response = await http.post<ApiResponse<UploadDocumentData>>(
    "/api/v1/documents/upload",
    payload,
  );
  if (response.data.code !== 0) {
    throw new Error(response.data.msg);
  }
  return response.data.data;
}

export async function listDocuments(tenantId: string, kbId?: string) {
  const response = await http.get<ApiResponse<DocumentListItem[]>>(
    "/api/v1/documents",
    { params: { tenant_id: tenantId, kb_id: kbId } },
  );
  if (response.data.code !== 0) {
    throw new Error(response.data.msg);
  }
  return response.data.data;
}
