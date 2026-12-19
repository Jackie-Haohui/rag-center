import * as React from "react";
import { cn } from "@/lib/utils";

// 文档状态和检索分数共用这个标签，具体显示内容由调用处决定。
export function Badge({ className, ...props }: React.HTMLAttributes<HTMLSpanElement>) {
  return (
    <span
      className={cn(
        "inline-flex items-center rounded-md bg-muted px-2 py-1 text-xs font-medium text-muted-foreground",
        className,
      )}
      {...props}
    />
  );
}

