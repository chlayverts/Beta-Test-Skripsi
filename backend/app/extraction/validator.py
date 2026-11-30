from __future__ import annotations

from datetime import date
from decimal import Decimal

from .schema import PurchaseOrderExtraction


def _close(left: Decimal | None, right: Decimal | None, tolerance: Decimal = Decimal('1.00')) -> bool:
    return left is not None and right is not None and abs(left - right) <= tolerance


def validate_business_rules(po: PurchaseOrderExtraction) -> list[dict[str, str]]:
    warnings: list[dict[str, str]] = []
    items = po.items or []
    item_subtotals = [item.subtotal for item in items if item.subtotal is not None]
    if po.subtotal is not None and item_subtotals and not _close(sum(item_subtotals), po.subtotal):
        warnings.append({'field': 'subtotal', 'message': 'Jumlah subtotal item berbeda dari subtotal PO.'})
    if po.subtotal is not None and po.ppn is not None and po.total is not None and not _close(po.subtotal + po.ppn, po.total):
        warnings.append({'field': 'total', 'message': 'subtotal + ppn berbeda dari total PO.'})
    for index, item in enumerate(items):
        if item.qty is not None and item.harga_satuan is not None and item.subtotal is not None and not _close(item.qty * item.harga_satuan, item.subtotal):
            warnings.append({'field': f'items[{index}].subtotal', 'message': 'qty * harga_satuan berbeda dari subtotal item.'})
    for field_name in ('tanggal_po', 'tanggal_pengiriman'):
        value: date | None = getattr(po, field_name)
        if value is not None:
            try:
                date(value.year, value.month, value.day)
            except ValueError:
                warnings.append({'field': field_name, 'message': 'Tanggal tidak valid.'})
    return warnings
