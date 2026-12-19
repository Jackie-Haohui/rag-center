import { useState } from "react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { listKnowledgeBases } from "@/services/knowledgeBaseService";
import type { KnowledgeBaseData } from "@/types/api";

export function KnowledgeBaseList() {
  const [tenantId, setTenantId] = useState("tenant_demo");
  const [items, setItems] = useState<KnowledgeBaseData[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // 点击查询后再请求列表，输入租户 ID 的过程中不发请求。
  async function handleQuery() {
    setLoading(true);
    setError(null);
    try {
      setItems(await listKnowledgeBases(tenantId));
    } catch (e) {
      setError(e instanceof Error ? e.message : "查询失败");
    } finally {
      setLoading(false);
    }
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>知识库列表</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="flex flex-col gap-4">
          <div className="flex items-end gap-3">
            <div className="flex-1 space-y-2">
              <Label htmlFor="kb-list-tenant">tenant_id</Label>
              <Input
                id="kb-list-tenant"
                value={tenantId}
                onChange={(e) => setTenantId(e.target.value)}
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
            {items.map((kb) => (
              <div key={kb.kb_id} className="rounded-md border border-border p-3 text-sm">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-medium">{kb.name}</span>
                  <Badge>{kb.tenant_id}</Badge>
                </div>
                <p className="mt-1 break-all font-mono text-xs text-muted-foreground">{kb.kb_id}</p>
                {kb.description ? (
                  <p className="mt-1 text-xs text-muted-foreground">{kb.description}</p>
                ) : null}
              </div>
            ))}
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
