"""add_pgvector_and_embeddings_table

Revision ID: 51c6aee41122
Revises: 37a9e250455d
Create Date: 2026-02-11 03:13:26.923252

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from pgvector.sqlalchemy import Vector


# revision identifiers, used by Alembic.
revision: str = '51c6aee41122'
down_revision: Union[str, None] = '37a9e250455d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Enable pgvector extension
    op.execute('CREATE EXTENSION IF NOT EXISTS vector')

    # Create patient_note_embeddings table
    op.create_table(
        'patient_note_embeddings',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('patient_id', sa.String(36), sa.ForeignKey('patients.id', ondelete='CASCADE'), nullable=False, index=True),
        sa.Column('note_id', sa.String(36), sa.ForeignKey('patient_notes.id', ondelete='CASCADE'), nullable=False, index=True),
        sa.Column('chunk_index', sa.Integer, nullable=False),
        sa.Column('content', sa.Text, nullable=False),
        sa.Column('embedding', Vector(1536), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
    )

    # Create indexes
    op.create_index('idx_embeddings_patient_note', 'patient_note_embeddings', ['patient_id', 'note_id'])

    # Create vector similarity index using HNSW (Hierarchical Navigable Small World)
    # This significantly speeds up similarity searches
    op.execute(
        'CREATE INDEX idx_embeddings_vector ON patient_note_embeddings '
        'USING hnsw (embedding vector_cosine_ops)'
    )


def downgrade() -> None:
    op.drop_index('idx_embeddings_vector', table_name='patient_note_embeddings')
    op.drop_index('idx_embeddings_patient_note', table_name='patient_note_embeddings')
    op.drop_table('patient_note_embeddings')
    op.execute('DROP EXTENSION IF EXISTS vector')
