from __future__ import annotations

import re
from datetime import datetime
from decimal import Decimal, InvalidOperation

from .schema import POItemExtraction, PurchaseOrderExtraction, VendorExtraction


def _number(value: str) -> Decimal | None:
    cleaned = re.sub(r'[^0-9,.-]', '', value or '')
    if not cleaned:
        return None
    # Dataset uses Indonesian thousands dots; a final comma is treated as decimal separator.
    if ',' in cleaned and '.' in cleaned:
        cleaned = cleaned.replace('.', '').replace(',', '.')
    elif cleaned.count('.') > 1:
        cleaned = cleaned.replace('.', '')
    elif ',' in cleaned:
        cleaned = cleaned.replace(',', '.')
    try:
        return Decimal(cleaned)
    except InvalidOperation:
        return None


def _date(value: str | None):
    if not value:
        return None
    for fmt in ('%d/%m/%Y', '%d-%m-%Y', '%Y-%m-%d'):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            pass
    return None


def extract_rules(raw_text: str) -> PurchaseOrderExtraction:
    text = raw_text.replace('\r', '\n')
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    flat = ' '.join(lines)
    no_po = None
    match = re.search(r'(?i)(?:no\.?\s*po|purchase\s*order)\s*[:#-]?\s*(PO[-\s]?\d{4}[-\s]?\d{4})', flat)
    if not match:
        match = re.search(r'(?im)^\s*(PO[-\s]?\d{4}[-\s]?\d{4})\b', text)
    if match:
        no_po = re.sub(r'\s+', '-', match.group(1 if match.lastindex == 1 else 1).upper())
    dates = re.findall(r'\b(?:\d{1,2}[/-]\d{1,2}[/-]\d{4}|\d{4}-\d{2}-\d{2})\b', flat)
    tanggal_po = _date(dates[0]) if dates else None
    tanggal_pengiriman = _date(dates[1]) if len(dates) > 1 else None
    vendor_name = None
    for i, line in enumerate(lines):
        if re.search(r'(?i)^vendor\b', line):
            value = re.sub(r'(?i)^vendor\s*[:\-]?\s*', '', line).strip()
            vendor_name = value if re.search(r'(?i)\b(?:pt|cv|ud)\b', value) else None
            if not vendor_name:
                for following in lines[i:i + 4]:
                    company = re.search(r'(?i)\b(?:pt|cv|ud)\s+[^\d]+', following)
                    if company:
                        vendor_name = company.group(0).strip(); break
            break
    address = None
    address_match = re.search(r'(?i)(?:alamat|address)\s*[:\-]?\s*(.+?)(?=\s+(?:tanggal|termin|mata uang)\b|$)', flat)
    if address_match:
        address = address_match.group(1).strip()
    vendor = VendorExtraction(nama=vendor_name, alamat=address) if vendor_name or address else None
    items = []
    units = r'(?:unit|rim|botol|pak|pcs|buah|set|meter|lusin)'
    item_pattern = re.compile(rf'(?i)^(.+?)\s+(\d+(?:[.,]\d+)?)\s+({units})\s+(?:rp\s*)?([\d.,]+)\s+(?:rp\s*)?([\d.,]+)$')
    for line in lines:
        candidate = line.replace('|', ' ')
        match = item_pattern.match(candidate)
        if match and not re.search(r'(?i)nama barang|subtotal|total|harga', line):
            item_name = re.sub(r'^\s*\d+\s+', '', match.group(1).strip())
            items.append(POItemExtraction(nama_barang=item_name, qty=_number(match.group(2)), satuan=match.group(3).lower(), harga_satuan=_number(match.group(4)), subtotal=_number(match.group(5))))
    def labelled_number(label: str):
        if label == 'ppn':
            match = re.search(r'(?i)\bppn\b.*?(?:rp\s*)?([\d.,]+)', flat)
        else:
            match = re.search(rf'(?i)\b{label}\b\s*[:=]?\s*(?:rp\s*)?([\d.,]+)', flat)
        return _number(match.group(1)) if match else None
    subtotal = labelled_number('subtotal')
    ppn = labelled_number('ppn')
    total = labelled_number('total')
    termin = None
    match = re.search(r'(?i)termin\s*(?:pembayaran)?\s*[:\-]?\s*(.+?)(?=\s+(?:mata uang|tanggal|pengiriman)\b|$)', flat)
    if match:
        termin = re.sub(r'(?i)\b(?:mata uang|rupiah\s*\(idr\))\b', '', match.group(1)).strip()
    return PurchaseOrderExtraction(no_po=no_po, tanggal_po=tanggal_po, vendor=vendor, items=items or None, subtotal=subtotal, ppn=ppn, total=total, termin_pembayaran=termin, tanggal_pengiriman=tanggal_pengiriman)
