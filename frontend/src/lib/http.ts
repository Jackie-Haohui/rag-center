import axios from "axios";

export const http = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "",
  // 上传请求要等切片和向量化完成，单位是毫秒。
  timeout: 120000,
});

