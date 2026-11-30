from datetime import date, datetime
from decimal import Decimal
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field

class HealthResponse(BaseModel):
    status: str
    service: str

class LoginRequest(BaseModel):
    email: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = 'bearer'
    user: 'UserRead'

class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    nama: str
    email: str
    role: str

class POItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    nama_barang: str
    qty: Decimal
    satuan: str
    harga_satuan: Decimal
    subtotal: Decimal

class POItemInput(BaseModel):
    nama_barang: str
    qty: Decimal = Field(ge=0)
    satuan: str
    harga_satuan: Decimal = Field(ge=0)
    subtotal: Decimal = Field(ge=0)

class PurchaseOrderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    no_po: str
    tanggal_po: date
    vendor_id: UUID
    vendor_nama: str | None = None
    subtotal: Decimal
    ppn: Decimal
    total: Decimal
    termin_pembayaran: str | None
    tanggal_pengiriman: date | None
    status: str
    file_path: str | None
    created_at: datetime | None = None
    items: list[POItemRead] = []
    warnings: list[dict] = []
    extraction_json: dict | None = None

class PurchaseOrderUpdate(BaseModel):
    no_po: str
    tanggal_po: date
    vendor_nama: str
    vendor_alamat: str | None = None
    subtotal: Decimal = Field(ge=0)
    ppn: Decimal = Field(ge=0)
    total: Decimal = Field(ge=0)
    termin_pembayaran: str | None = None
    tanggal_pengiriman: date | None = None
    items: list[POItemInput] = []

class VendorCreate(BaseModel):
    nama: str = Field(min_length=2, max_length=200)
    alamat: str | None = None
    email: str | None = None
    telepon: str | None = None

class VendorRead(VendorCreate):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    created_at: datetime | None = None

class DashboardSummary(BaseModel):
    counts: dict[str, int]
    total_bulan_ini: Decimal
    recent: list[PurchaseOrderRead]

TokenResponse.model_rebuild()
