import asyncio
import os
from importlib import import_module
from unittest.mock import AsyncMock, Mock
from uuid import uuid4

import pytest
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import create_engine, select
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.exceptions import AppError, ErrorCode
from app.models import Chunk, Document, KnowledgeBase, RetrievalLog
from app.providers.vectorstores.pgvector import PgVectorStore
from app.repositories.chunk_repository import ChunkRepository
from app.schemas.document import UploadDocumentRequest
from app.schemas.rag import RetrieveRequest
from app.services.indexing_service import IndexingService
from app.services.rag_service import RagService
from app.utils.status import DocumentStatus
from app.utils.text_splitter import TextSplitter


@compiles(JSONB, "sqlite")
def sqlite_json(*args, **kwargs):
    return "JSON"


@pytest.fixture
def db():
    url = os.getenv("TEST_DATABASE_URL", "sqlite://")
    engine = create_engine(url)
    with engine.connect() as conn, conn.begin() as tx:
        if conn.dialect.name == "postgresql":
            # 每个用例独占一个 schema，外层事务结束后连同测试表一起撤销。
            schema = "test_" + uuid4().hex
            conn.exec_driver_sql(f"CREATE SCHEMA {schema}")
            conn.exec_driver_sql(f"SET LOCAL search_path TO {schema}, public")
            with Operations.context(MigrationContext.configure(conn)):
                for name in ("0001_initial", "0002_upload_hash"):
                    import_module("migrations.versions." + name).upgrade()
        else:
            for model in (KnowledgeBase, Document, Chunk, RetrievalLog):
                model.__table__.create(conn)
        # 服务内部会 commit，用保存点隔开业务提交和测试的外层事务。
        with Session(
            conn, expire_on_commit=False, join_transaction_mode="create_savepoint"
        ) as session:
            session.add_all(
                [
                    KnowledgeBase(id=k, tenant_id=t, name=k)
                    for k, t in [("kb", "a"), ("other", "a"), ("private", "b")]
                ]
            )
            session.commit()
            yield session
        tx.rollback()
    engine.dispose()


@pytest.fixture
def service(db):
    embed = AsyncMock()
    embed.embed_texts.side_effect = lambda texts: [[1.0] * 1536 for _ in texts]
    return IndexingService(
        db,
        embedding_provider=embed,
        vector_store=PgVectorStore(db),
        text_splitter=TextSplitter(100, 10),
    )


def upload(service, content="hello", kb="kb", tenant="a"):
    req = UploadDocumentRequest(tenant_id=tenant, kb_id=kb, title="manual", content=content)
    return asyncio.run(service.index_document(req))


def test_reuse_and_scope(service):
    first = upload(service)
    repeat = upload(service, " hello ")
    assert repeat.reused and repeat.document_id == first.document_id and repeat.chunk_count == 1
    service.embedding_provider.embed_texts.assert_awaited_once()
    assert not upload(service, "updated").reused
    assert not upload(service, kb="other").reused
    assert not upload(service, kb="private", tenant="b").reused
    with pytest.raises(AppError) as err:
        upload(service, kb="private")
    assert err.value.code == ErrorCode.KNOWLEDGE_BASE_NOT_FOUND.code


def test_inflight_duplicate(service, db, monkeypatch):
    first = upload(service)
    db.get(Document, first.document_id).status = DocumentStatus.PROCESSING
    db.commit()
    # Simulate a competing insert winning between the SELECT and INSERT.
    repo = service.document_repository
    winner = db.get(Document, first.document_id)
    monkeypatch.setattr(repo, "find_upload", Mock(side_effect=[None, winner]))
    with pytest.raises(AppError) as err:
        upload(service)
    assert err.value.code == ErrorCode.SYSTEM_BUSY.code
    service.embedding_provider.embed_texts.assert_awaited_once()


def test_partial_write_and_retry(service, db):
    keyword = AsyncMock()
    keyword.add_chunks.side_effect = AppError(ErrorCode.KEYWORD_SEARCH_ERROR)
    service.keyword_search_provider = keyword
    with pytest.raises(AppError):
        upload(service)
    failed = db.scalars(select(Document)).one()
    assert failed.status == DocumentStatus.FAILED and failed.upload_hash is None
    assert not db.scalar(select(Chunk))
    service.keyword_search_provider = None
    assert upload(service).document_id != failed.id


def test_keyword_hits_are_scoped_and_ordered(service, db):
    for kb, tenant in [("kb", "a"), ("other", "a"), ("private", "b")]:
        upload(service, kb=kb, tenant=tenant)
    upload(service, "second")
    chunks = db.scalars(select(Chunk).order_by(Chunk.id.desc())).all()
    hits = [{"chunk_id": c.id, "content": "stale", "bm25_score": 5} for c in chunks]
    hits.append({"chunk_id": "orphan", "bm25_score": 4})
    resolve = ChunkRepository(db).resolve_keyword_hits
    rows = resolve(hits + hits, "a", "kb")
    assert [r["content"] for r in rows] == [c.content for c in chunks if c.kb_id == "kb"]
    db.get(Document, rows[0]["document_id"]).status = DocumentStatus.FAILED
    db.commit()
    assert resolve(hits, "a", "kb") == rows[1:]


def test_overlap():
    with pytest.raises(ValueError, match="CHUNK_OVERLAP"):
        Settings(chunk_size=100, chunk_overlap=100)


def test_retrieval_and_audit(service, db, monkeypatch):
    upload(service)
    chunk = db.scalar(select(Chunk))
    provider = AsyncMock()
    provider.keyword_search.return_value = [
        {"chunk_id": "orphan", "bm25_score": 10},
        {"chunk_id": chunk.id, "bm25_score": 9, "content": "stale"},
    ]
    rag = RagService(db)
    monkeypatch.setattr(rag, "_build_keyword_search_provider", lambda: provider)
    request = RetrieveRequest(
        tenant_id="a",
        kb_id="kb",
        user_id="reader",
        query="hello",
        retrieval_options={"mode": "bm25"},
        rerank_options={"enabled": False},
    )
    result = asyncio.run(rag.retrieve(request))
    assert [c.content for c in result.retrieved_chunks] == ["hello"]
    assert [c["content"] for c in db.scalar(select(RetrievalLog)).retrieved_chunks] == ["hello"]
