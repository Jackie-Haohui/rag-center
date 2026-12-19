// 字段名与 FastAPI 返回的 JSON 保持一致，页面需要的展示字段在各自组件里转换。
export interface ApiResponse<T> {
  code: number;
  msg: string;
  data: T;
}

export interface CreateKnowledgeBaseRequest {
  name: string;
  description?: string;
  tenant_id: string;
}

export interface KnowledgeBaseData {
  kb_id: string;
  name: string;
  tenant_id: string;
  description?: string | null;
  created_at: string;
}

export interface UploadDocumentRequest {
  tenant_id: string;
  kb_id: string;
  title: string;
  content: string;
}

export interface UploadDocumentData {
  document_id: string;
  kb_id: string;
  status: number;
  chunk_count: number;
  reused?: boolean;
}

export interface UploadFileResult {
  fileName: string;
  relativePath: string;
  status: "success" | "failed";
  documentId?: string;
  chunkCount?: number;
  message?: string;
}

export interface DocumentListItem {
  document_id: string;
  kb_id: string;
  title: string;
  status: number;
  error_message?: string | null;
  chunk_count: number;
  created_at: string;
}

export interface RetrieveRequest {
  tenant_id: string;
  kb_id: string;
  user_id: string;
  query: string;
  top_k?: number;
}

export interface RetrievedChunkData {
  document_id: string;
  chunk_id: string;
  title: string;
  content: string;
  score: number;
  retrieval_source?: string | null;
  rerank_score?: number | null;
}

export interface RetrieveData {
  query: string;
  kb_id: string;
  retrieved_chunks: RetrievedChunkData[];
  metadata: Record<string, unknown>;
}
