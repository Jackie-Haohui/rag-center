#!/usr/bin/env bash
set -euo pipefail
: "${KB_ID:?请先设置创建知识库时返回的 KB_ID}"
cd "$(dirname "$0")/.."

make_payload() {
  # 正文含换行和引号，交给 JSON 编码器处理。
  python -X utf8 - "$KB_ID" "$1" <<'PY'
import json
import sys
from pathlib import Path

path = Path(sys.argv[2])
print(json.dumps({
    "tenant_id": "tenant_demo",
    "kb_id": sys.argv[1],
    "title": path.name,
    "content": path.read_text(encoding="utf-8"),
}))
PY
}

check_result() {
  # 业务错误也可能返回 HTTP 200。
  python -X utf8 -c '
import json, sys
response = json.load(sys.stdin)
if response["code"]:
    sys.exit(response["msg"])
print(response["data"])'
}

for file in 医院健康管理知识库/*.md; do
  echo "上传 $file"
  make_payload "$file" | curl -fsS -H 'Content-Type: application/json' --data-binary @- \
    http://127.0.0.1:8000/api/v1/documents/upload | check_result
done
