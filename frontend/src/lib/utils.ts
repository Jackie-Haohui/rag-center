import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";

// 先展开条件类名，再合并冲突的 Tailwind 样式，让调用处能覆盖默认值。
export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

