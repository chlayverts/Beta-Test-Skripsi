from __future__ import annotations

from datetime import date
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field, field_validator


class VendorExtraction(BaseModel):
    model_config = ConfigDict(extra='forbid')
    nama: str | None = None
    alamat: str | None = None


class POItemExtraction(BaseModel):
    model_config = ConfigDict(extra='forbid')
    nama_barang: str | None = None
    qty: Decimal | None = None
    satuan: str | None = None
    harga_satuan: Decimal | None = None
    subtotal: Decimal | None = None


class PurchaseOrderExtraction(BaseModel):
    model_config = ConfigDict(extra='forbid')
    no_po: str | None = None
    tanggal_po: date | None = None
    vendor: VendorExtraction | None = None
    items: list[POItemExtraction] | None = None
    subtotal: Decimal | None = None
    ppn: Decimal | None = None
    total: Decimal | None = None
    termin_pembayaran: str | None = None
    tanggal_pengiriman: date | None = None

    @field_validator('tanggal_po', 'tanggal_pengiriman', mode='before')
    @classmethod
    def parse_indonesian_date(cls, value):
        if isinstance(value, str) and '/' in value:
            parts = value.split('/')
            if len(parts) == 3 and len(parts[2]) == 4:
                return f'{parts[2]}-{parts[1].zfill(2)}-{parts[0].zfill(2)}'
        return value

    def as_json_dict(self) -> dict:
        return self.model_dump(mode='json')
