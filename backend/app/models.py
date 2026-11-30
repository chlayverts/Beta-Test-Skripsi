import uuid
from datetime import date, datetime
from decimal import Decimal
from sqlalchemy import Date, DateTime, ForeignKey, Integer, Numeric, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .database import Base

class User(Base):
    __tablename__ = 'users'
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    nama: Mapped[str] = mapped_column(String(150))
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(30), default='reviewer')
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

class Vendor(Base):
    __tablename__ = 'vendors'
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    nama: Mapped[str] = mapped_column(String(200))
    alamat: Mapped[str | None] = mapped_column(String(300))
    email: Mapped[str | None] = mapped_column(String(255))
    telepon: Mapped[str | None] = mapped_column(String(50))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    purchase_orders: Mapped[list['PurchaseOrder']] = relationship(back_populates='vendor')

class PurchaseOrder(Base):
    __tablename__ = 'purchase_orders'
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    no_po: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    tanggal_po: Mapped[date] = mapped_column(Date)
    vendor_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('vendors.id'))
    subtotal: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    ppn: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
    total: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    termin_pembayaran: Mapped[str | None] = mapped_column(String(100))
    tanggal_pengiriman: Mapped[date | None] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(20), default='uploaded')
    file_path: Mapped[str | None] = mapped_column(String(500))
    raw_ocr_text: Mapped[str | None] = mapped_column(Text)
    extraction_json: Mapped[dict | None] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    vendor: Mapped[Vendor] = relationship(back_populates='purchase_orders')
    items: Mapped[list['POItem']] = relationship(back_populates='purchase_order', cascade='all, delete-orphan')
    extraction_logs: Mapped[list['ExtractionLog']] = relationship(back_populates='purchase_order', cascade='all, delete-orphan')

class POItem(Base):
    __tablename__ = 'po_items'
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    po_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('purchase_orders.id', ondelete='CASCADE'), index=True)
    nama_barang: Mapped[str] = mapped_column(String(250))
    qty: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    satuan: Mapped[str] = mapped_column(String(30))
    harga_satuan: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    subtotal: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    purchase_order: Mapped[PurchaseOrder] = relationship(back_populates='items')

class ExtractionLog(Base):
    __tablename__ = 'extraction_logs'
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    po_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('purchase_orders.id', ondelete='CASCADE'), index=True)
    waktu_ocr_ms: Mapped[int | None] = mapped_column(Integer)
    waktu_llm_ms: Mapped[int | None] = mapped_column(Integer)
    model: Mapped[str | None] = mapped_column(String(100))
    error: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    purchase_order: Mapped[PurchaseOrder] = relationship(back_populates='extraction_logs')
