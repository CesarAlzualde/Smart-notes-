"""Esquema inicial

Crea las tablas tal como estaban antes de la migración d7f1d412bcca; las
migraciones siguientes añaden o modifican el resto de columnas. Las bases de
datos que ya estaban migradas no vuelven a ejecutar esta revisión.

Revision ID: 0001_initial
Revises:
"""
from alembic import op
import sqlalchemy as sa

revision = '0001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('username', sa.String(50), nullable=False, unique=True),
        sa.Column('email', sa.String(100), nullable=False, unique=True),
        sa.Column('password_hash', sa.String(255), nullable=False),
        sa.Column('name', sa.String(100)),
        sa.Column('created_at', sa.DateTime()),
        sa.Column('updated_at', sa.DateTime()),
        sa.Column('is_active', sa.Boolean()),
        sa.Column('role', sa.String(20)),
        sa.Column('security_question', sa.String(255)),
        sa.Column('security_answer_hash', sa.String(255)),
        sa.Column('recovery_code', sa.String(20)),
        sa.Column('recovery_code_expiry', sa.DateTime()),
    )
    op.create_table(
        'files',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('filename', sa.String(255), nullable=False),
        sa.Column('original_filename', sa.String(255), nullable=False),
        sa.Column('filepath', sa.String(255), nullable=False),
        sa.Column('mimetype', sa.String(100), nullable=False),
        sa.Column('size', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id')),
        sa.Column('uploaded_at', sa.DateTime()),
        sa.Column('processed', sa.Boolean()),
        sa.Column('processing_status', sa.String(50)),
        sa.Column('extract_text', sa.Text()),
        sa.Column('thumbnail_path', sa.String(255)),
        sa.Column('file_metadata', sa.Text()),
    )
    op.create_table(
        'notes',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('title', sa.String(255), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('summary', sa.Text()),
        sa.Column('main_topic', sa.String(100)),
        sa.Column('main_topic_score', sa.Float()),
        sa.Column('source_type', sa.String(50)),
        sa.Column('image_url', sa.String(255)),
        sa.Column('note_metadata', sa.Text()),
        sa.Column('created_at', sa.DateTime()),
        sa.Column('updated_at', sa.DateTime()),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id')),
    )
    op.create_table(
        'tags',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('name', sa.String(50), nullable=False, unique=True),
        sa.Column('created_at', sa.DateTime()),
    )
    op.create_table(
        'topics',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('name', sa.String(100), nullable=False, unique=True),
        sa.Column('description', sa.Text()),
        sa.Column('created_at', sa.DateTime()),
        sa.Column('updated_at', sa.DateTime()),
    )
    for table, other in (('note_tag', 'tag'), ('note_topic', 'topic')):
        op.create_table(
            table,
            sa.Column('note_id', sa.Integer(), sa.ForeignKey('notes.id'), primary_key=True),
            sa.Column(f'{other}_id', sa.Integer(), sa.ForeignKey(f'{other}s.id'), primary_key=True),
        )


def downgrade():
    for table in ('note_topic', 'note_tag', 'topics', 'tags', 'notes', 'files', 'users'):
        op.drop_table(table)
