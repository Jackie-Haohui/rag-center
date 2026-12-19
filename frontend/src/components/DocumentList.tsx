import { useState } from "react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { listDocuments } from "@/services/documentService";
import type { DocumentListItem } from "@/types/api";

// 编号与后端 DocumentStatus 对应，遇到新状态先显示原始值。
const STATUS_LABEL: Record<number, string> = {
  1: "成功",
  2: "失败",
  3: "处理中",
};

export function DocumentList() {
  const [tenantId, setTenantId] = useState("tenant_demo");
  const [kbId, setKbId] = useState("");
  const [items, setItems] = useState<DocumentListItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleQuery() {
    setLoading(true);
    setError(null);
    try {
      // 未填知识库 ID 时省略查询参数，查看该租户下的所有文档。
      setItems(await listDocuments(tenantId, kbId || undefined));
    } catch (e) {
      setError(e instanceof Error ? e.message : "查询失败");
    } finally {
      setLoading(false);
    }
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>文档列表</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="flex flex-col gap-4">
          <div className="flex items-end gap-3">
            <div className="flex-1 space-y-2">
              <Label htmlFor="doc-list-tenant">tenant_id</Label>
              <Input
                id="doc-list-tenant"
                value={tenantId}
                onChange={(e) => setTenantId(e.target.value)}
              />
            </div>
            <div className="flex-1 space-y-2">
              <Label htmlFor="doc-list-kb">kb_id（可选）</Label>
              <Input
                id="doc-list-kb"
                value={kbId}
                onChange={(e) => setKbId(e.target.value)}
                placeholder="留空则查全部"
              />
            </div>
            <Button onClick={handleQuery} disabled={loading}>
              {loading ? "查询中..." : "查询"}
            </Button>
          </div>
          {error ? <p className="text-sm text-destructive">{error}</p> : null}
          {items.length === 0 && !error ? (
            <p className="text-sm text-muted-foreground">暂无数据，点击「查询」</p>
          ) : null}
          <div className="space-y-2">
            {items.map((doc) => (
              <div key={doc.document_id} className="rounded-md border border-border p-3 text-sm">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-medium">{doc.title}</span>
                  <Badge>{STATUS_LABEL[doc.status] ?? doc.status}</Badge>
                </div>
                <p className="mt-1 break-all font-mono text-xs text-muted-foreground">
                  {doc.document_id}
                </p>
                <p className="mt-1 text-xs text-muted-foreground">切片数：{doc.chunk_count}</p>
                {doc.error_message ? (
                  <p className="mt-1 text-xs text-destructive">{doc.error_message}</p>
                ) : null}
              </div>
            ))}
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
