import { http } from "@/lib/http";
import type { ApiResponse, RetrieveData, RetrieveRequest } from "@/types/api";

// 检索成功也可能没有命中，空列表由页面展示，不当作请求失败。
export async function retrieve(payload: RetrieveRequest) {
  const response = await http.post<ApiResponse<RetrieveData>>(
    "/api/v1/rag/retrieve",
    payload,
  );
  if (response.data.code !== 0) {
    throw new Error(response.data.msg);
  }
  return response.data.data;
}
