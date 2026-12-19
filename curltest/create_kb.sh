#!/usr/bin/env bash
set -euo pipefail
curl -X POST http://127.0.0.1:8000/api/v1/knowledge-bases/create \
  -H "Content-Type: application/json" \
  -d '{
    "name": "医院健康管理知识库",
    "description": "体检准备、慢病随访与日常健康管理",
    "tenant_id": "tenant_demo"
  }'
