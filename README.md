# RAG Center

面向多知识库的文档索引与检索服务。FastAPI 提供接口，React 管理文档，PostgreSQL + pgvector 保存文档和向量，Elasticsearch 可选。服务返回带来源的切片，供上层问答系统使用。

## 本地运行

需要 Python 3.11+、Node.js 22 和 Docker Compose。以下为项目根目录下的 PowerShell 命令。

```powershell
if (!(Test-Path .env)) { Copy-Item .env.example .env }
if (!(Test-Path .venv)) { py -3.11 -m venv .venv }
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
docker compose up -d --wait postgres
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000
```

启动前在 .env 填写 MODEL_API_KEY。模板使用向量模式，向量维度须与初始迁移的 1536 一致。已有 .env 请检查 KEYWORD_SEARCH_PROVIDER，设置为 none 可关闭 ES 写入。要用混合检索，先执行 `docker compose up -d --wait elasticsearch`，再设置 KEYWORD_SEARCH_PROVIDER=elasticsearch 和 RETRIEVAL_MODE=hybrid，重启服务后导入数据。开启 ES 前上传的文档不会自动补建关键词索引。仅启用模型重排时需要 LLM_API_KEY。

另开终端执行 `npm.cmd --prefix frontend ci` 和 `npm.cmd --prefix frontend run dev`，访问 http://localhost:5173 。接口文档在 http://127.0.0.1:8000/docs 。

## 健康管理资料

[阅读 24 页合订手册](output/医院健康管理手册.pdf) · [分篇打印版](output/pdf/) · [入库用 Markdown 原文](医院健康管理知识库/)

每篇两页，第二页有实际场景和记录表。上传时选择 Markdown 目录。新版内容比旧版长，建议建新库验证，避免命中同名旧文档。

## 用医院健康管理知识库验收

1. 创建「医院健康管理知识库」，上传同名目录中的 12 篇 Markdown 文档。上传接口为 POST /api/v1/documents/upload。
2. 再次上传同一文件，前端应显示“已复用已有索引”，返回的 document_id 和切片数保持一致。再改动正文上传，确认生成新文档，旧版仍可检索。
3. 在接口文档调用 POST /api/v1/rag/retrieve，替换以下租户和知识库 ID，检查命中的标题、内容和来源。

```json
{"tenant_id":"tenant_demo","kb_id":"替换为知识库 ID","user_id":"reader","query":"在家量血压前要坐多久？","top_k":5,"retrieval_options":{"mode":"vector"}}
```

| 试着这样问 | 预期命中文档 |
| --- | --- |
| 明天验血，早上还要吃药吗？ | [空腹抽血与晨间用药](医院健康管理知识库/02-空腹抽血与晨间用药.md) |
| 量血压前要休息几分钟？ | [家庭血压测量](医院健康管理知识库/04-家庭血压测量.md) |
| 血糖仪已经存了数字，复诊还要记什么？ | [糖尿病血糖日记](医院健康管理知识库/06-糖尿病血糖日记.md) |
| 晚上总醒，看医生前怎么记录？ | [睡眠管理与就诊记录](医院健康管理知识库/11-睡眠管理与就诊记录.md) |

也可以在 Bash 中从项目根目录运行 `bash curltest/create_kb.sh`，复制响应里的 data.kb_id，执行 `export KB_ID="刚复制的值"`，再依次运行 `bash curltest/upload_dc.sh` 和 `bash curltest/rag_query.sh`。脚本需要 Python 3 和 curl。上传会调用配置的向量模型。

示例内容依据公开资料整理，每篇末尾有来源。文档用于演示健康科普检索，未经过医院临床审核。请勿上传真实病历或在查询中包含个人身份信息。更换本地示例文件不会修改已入库的数据，请为演示新建独立知识库。

业务接口沿用 code=0 表示成功的约定。排查问题可用响应头 X-Request-ID 关联日志。GET /health/live 检测进程，GET /health/db 检查数据库和文档迁移列，失败返回 503。两者均不探测外部模型或 ES。

## 数据一致性与升级

- 部署新代码前执行 Alembic 迁移。0002 新增可空 upload_hash 和租户、知识库、摘要联合唯一约束。旧文档没有原始全文，保留空摘要，首次重新上传会产生新记录。回退到 0001_initial 会丢失摘要。
- 摘要由标题与去除首尾空白的正文计算。首次请求先提交处理中记录，再调用模型。相同请求遇到处理中记录返回 50001，已成功则返回 reused=true。索引异常回滚切片并释放摘要，可重新上传。切分参数和模型版本未纳入摘要，换模型时应使用新知识库重建。
- 进程被强制终止可能遗留处理中记录。确认原任务已停止且无已提交切片后，管理员可按文档 ID 和 status=3 限定，将该行改为 status=2、upload_hash=NULL，再重传。当前没有自动回收任务。
- ES 提供候选排名，数据库批量核对租户、知识库、文档状态并提供正文。无效候选会被过滤，可能少于 top_k，ES 中残留的索引仍需清理。
- 租户 ID 由客户端提供。对外开放前需接入鉴权并从可信身份确定租户。Compose 仅适合本机开发。HTTP 正文与模型载荷日志默认关闭，已有环境变量可覆盖。检索表仍保存问题及命中正文，异常日志可能包含上游错误信息，应限制访问并设置保留期限。

## 回归检查

```powershell
.\.venv\Scripts\ruff.exe check app tests
.\.venv\Scripts\python.exe -m pytest -q
npm.cmd --prefix frontend run build
```

默认使用内存 SQLite 和模拟外部服务。将 TEST_DATABASE_URL 设为专用 pgvector 测试库的 SQLAlchemy 连接串后运行 `python -m pytest tests/test_indexing.py -q`，每个用例在随机 schema 执行迁移并回滚外层事务。并发冲突用例模拟首次查询未命中，再由数据库触发唯一约束。GitHub Actions 工作流见 .github/workflows/quality.yml。
