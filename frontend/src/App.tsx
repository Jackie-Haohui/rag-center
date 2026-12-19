import { Navigate, NavLink, Route, Routes } from "react-router-dom";
import { KnowledgeUploadPage } from "@/pages/KnowledgeUploadPage";
import { RetrievalPage } from "@/pages/RetrievalPage";

// 根路径和检索页共用导航，根链接用 end 避免进入子路径时两个菜单同时高亮。
function navClass({ isActive }: { isActive: boolean }) {
  return isActive
    ? "font-medium text-foreground"
    : "text-muted-foreground hover:text-foreground";
}

export function App() {
  return (
    <div className="min-h-screen">
      <nav className="border-b border-border bg-muted/40">
        <div className="mx-auto flex max-w-7xl items-center gap-6 px-6 py-3 text-sm">
          <NavLink to="/" end className={navClass}>
            知识库与文档
          </NavLink>
          <NavLink to="/query" className={navClass}>
            检索提问
          </NavLink>
        </div>
      </nav>
      <Routes>
        <Route path="/" element={<KnowledgeUploadPage />} />
        <Route path="/query" element={<RetrievalPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </div>
  );
}
