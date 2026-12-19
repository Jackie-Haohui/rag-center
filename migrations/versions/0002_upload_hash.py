"""Reserve uploads per tenant and knowledge base."""
import sqlalchemy as sa
from alembic import op

revision = "0002_upload_hash"
down_revision = "0001_initial"


# 历史文档没有完整原文，保留空摘要，避免用拼接后的重叠切片误判重复。
def upgrade() -> None:
    op.add_column("documents", sa.Column("upload_hash", sa.String(64), nullable=True))
    op.create_unique_constraint(
        "uq_documents_upload", "documents", ["tenant_id", "kb_id", "upload_hash"]
    )


def downgrade() -> None:
    op.drop_constraint("uq_documents_upload", "documents", type_="unique")
    op.drop_column("documents", "upload_hash")
