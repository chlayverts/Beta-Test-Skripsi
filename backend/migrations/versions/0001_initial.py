"""initial purchase order schema"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
revision = '0001_initial'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.create_table('users', sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True), sa.Column('nama', sa.String(150), nullable=False), sa.Column('email', sa.String(255), nullable=False, unique=True), sa.Column('password_hash', sa.String(255), nullable=False), sa.Column('role', sa.String(30), nullable=False, server_default='reviewer'), sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False))
    op.create_table('vendors', sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True), sa.Column('nama', sa.String(200), nullable=False), sa.Column('alamat', sa.String(300)), sa.Column('email', sa.String(255)), sa.Column('telepon', sa.String(50)), sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False))
    op.create_table('purchase_orders', sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True), sa.Column('no_po', sa.String(50), nullable=False, unique=True), sa.Column('tanggal_po', sa.Date(), nullable=False), sa.Column('vendor_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('vendors.id'), nullable=False), sa.Column('subtotal', sa.Numeric(14,2), nullable=False), sa.Column('ppn', sa.Numeric(14,2), nullable=False, server_default='0'), sa.Column('total', sa.Numeric(14,2), nullable=False), sa.Column('termin_pembayaran', sa.String(100)), sa.Column('tanggal_pengiriman', sa.Date()), sa.Column('status', sa.String(20), nullable=False, server_default='uploaded'), sa.Column('file_path', sa.String(500)), sa.Column('raw_ocr_text', sa.Text()), sa.Column('extraction_json', postgresql.JSONB()), sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False), sa.CheckConstraint("status IN ('uploaded','extracted','reviewed','approved')", name='ck_po_status'))
    op.create_table('po_items', sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True), sa.Column('po_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('purchase_orders.id', ondelete='CASCADE'), nullable=False), sa.Column('nama_barang', sa.String(250), nullable=False), sa.Column('qty', sa.Numeric(12,2), nullable=False), sa.Column('satuan', sa.String(30), nullable=False), sa.Column('harga_satuan', sa.Numeric(14,2), nullable=False), sa.Column('subtotal', sa.Numeric(14,2), nullable=False))
    op.create_table('extraction_logs', sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True), sa.Column('po_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('purchase_orders.id', ondelete='CASCADE'), nullable=False), sa.Column('waktu_ocr_ms', sa.Integer()), sa.Column('waktu_llm_ms', sa.Integer()), sa.Column('model', sa.String(100)), sa.Column('error', sa.Text()), sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False))
    op.create_index('ix_purchase_orders_no_po', 'purchase_orders', ['no_po'])
    op.create_index('ix_po_items_po_id', 'po_items', ['po_id'])
    op.create_index('ix_extraction_logs_po_id', 'extraction_logs', ['po_id'])

def downgrade():
    op.drop_table('extraction_logs'); op.drop_table('po_items'); op.drop_table('purchase_orders'); op.drop_table('vendors'); op.drop_table('users')
