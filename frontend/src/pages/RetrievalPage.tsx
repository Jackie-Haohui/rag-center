import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation } from "@tanstack/react-query";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { retrieve } from "@/services/ragService";
import type { RetrieveData } from "@/types/api";

const schema = z.object({
  tenant_id: z.string().min(1, "请输入 tenant_id"),
  kb_id: z.string().min(1, "请输入 kb_id"),
  user_id: z.string().min(1, "请输入 user_id"),
  query: z.string().min(1, "请输入问题"),
});

type FormValues = z.infer<typeof schema>;

export function RetrievalPage() {
  // 保留服务端返回的顺序。启用重排后，页面上的召回分未必从高到低。
  const [result, setResult] = useState<RetrieveData | null>(null);

  const form = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: {
      tenant_id: "tenant_demo",
      kb_id: "",
      user_id: "user_demo",
      query: "",
    },
  });

  // 查询会写入检索记录，只在提交表单时触发。
  const mutation = useMutation({
    mutationFn: retrieve,
    onSuccess: (data) => setResult(data),
  });

  return (
    <main className="px-6 py-6">
      <div className="mx-auto flex max-w-7xl flex-col gap-6">
        <header className="flex flex-col gap-2 border-b border-border pb-5">
          <h1 className="text-2xl font-semibold tracking-normal">检索提问</h1>
          <p className="max-w-3xl text-sm text-muted-foreground">
            查找健康管理资料，结果仅供科普参考。请勿输入患者姓名、病历号等个人信息。
          </p>
        </header>

        <Card>
          <CardHeader>
            <CardTitle>提问</CardTitle>
          </CardHeader>
          <CardContent>
            <form
              className="flex flex-col gap-4"
              onSubmit={form.handleSubmit((values) => mutation.mutate(values))}
            >
              {mutation.error ? (
                <p className="text-sm text-destructive">{mutation.error.message}</p>
              ) : null}
              <div className="grid gap-4 md:grid-cols-3">
                <div className="space-y-2">
                  <Label htmlFor="q-tenant">tenant_id</Label>
                  <Input id="q-tenant" {...form.register("tenant_id")} />
                  {form.formState.errors.tenant_id ? (
                    <p className="text-sm text-destructive">
                      {form.formState.errors.tenant_id.message}
                    </p>
                  ) : null}
                </div>
                <div className="space-y-2">
                  <Label htmlFor="q-kb">kb_id</Label>
                  <Input id="q-kb" placeholder="知识库 id" {...form.register("kb_id")} />
                  {form.formState.errors.kb_id ? (
                    <p className="text-sm text-destructive">
                      {form.formState.errors.kb_id.message}
                    </p>
                  ) : null}
                </div>
                <div className="space-y-2">
                  <Label htmlFor="q-user">user_id</Label>
                  <Input id="q-user" {...form.register("user_id")} />
                  {form.formState.errors.user_id ? (
                    <p className="text-sm text-destructive">
                      {form.formState.errors.user_id.message}
                    </p>
                  ) : null}
                </div>
              </div>
              <div className="space-y-2">
                <Label htmlFor="q-query">问题</Label>
                <Textarea
                  id="q-query"
                  placeholder="例如：在家量血压前要坐多久？"
                  {...form.register("query")}
                />
                {form.formState.errors.query ? (
                  <p className="text-sm text-destructive">
                    {form.formState.errors.query.message}
                  </p>
                ) : null}
              </div>
              <Button type="submit" disabled={mutation.isPending}>
                {mutation.isPending ? "检索中..." : "提问"}
              </Button>
            </form>
          </CardContent>
        </Card>

        {result ? (
          <Card>
            <CardHeader>
              <CardTitle>检索结果（{result.retrieved_chunks.length} 条）</CardTitle>
            </CardHeader>
            <CardContent>
              {result.retrieved_chunks.length === 0 ? (
                <p className="text-sm text-muted-foreground">没有检索到相关内容</p>
              ) : (
                <div className="space-y-3">
                  {result.retrieved_chunks.map((chunk, index) => (
                    <div
                      key={chunk.chunk_id}
                      className="rounded-md border border-border p-4 text-sm"
                    >
                      <div className="mb-2 flex items-center justify-between gap-2">
                        <span className="font-medium">
                          {index + 1}. {chunk.title}
                        </span>
                        <Badge>score: {chunk.score.toFixed(4)}</Badge>
                      </div>
                      <p className="whitespace-pre-wrap text-muted-foreground">{chunk.content}</p>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        ) : null}
      </div>
    </main>
  );
}
