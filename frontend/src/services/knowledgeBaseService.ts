import { http } from "@/lib/http";
import type {
  ApiResponse,
  CreateKnowledgeBaseRequest,
  KnowledgeBaseData,
} from "@/types/api";

// 即便 HTTP 请求成功，也要先检查业务码，再把新库的信息交给表单。
export async function createKnowledgeBase(payload: CreateKnowledgeBaseRequest) {
  const response = await http.post<ApiResponse<KnowledgeBaseData>>(
    "/api/v1/knowledge-bases/create",
    payload,
  );
  if (response.data.code !== 0) {
    throw new Error(response.data.msg);
  }
  return response.data.data;
}

export async function listKnowledgeBases(tenantId: string) {
  const response = await http.get<ApiResponse<KnowledgeBaseData[]>>(
    "/api/v1/knowledge-bases",
    { params: { tenant_id: tenantId } },
  );
  if (response.data.code !== 0) {
    throw new Error(response.data.msg);
  }
  return response.data.data;
}
