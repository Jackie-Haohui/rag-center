import * as React from "react";
import { cn } from "@/lib/utils";

// 保留 htmlFor，点击标签时浏览器会聚焦到对应的输入框。
export function Label({ className, ...props }: React.LabelHTMLAttributes<HTMLLabelElement>) {
  return <label className={cn("text-sm font-medium", className)} {...props} />;
}

