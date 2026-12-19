#!/usr/bin/env bash
set -euo pipefail
: "${KB_ID:?请先设置创建知识库时返回的 KB_ID}"
python -X utf8 - "$KB_ID" "${1:-在家量血压前要坐多久？}" <<'PY' | curl -fsS -H 'Content-Type: application/json' --data-binary @- http://127.0.0.1:8000/api/v1/rag/retrieve
import json, sys
print(json.dumps(dict(tenant_id="tenant_demo", kb_id=sys.argv[1],
                      user_id="user_demo", query=sys.argv[2])))
PY
