from __future__ import annotations

import sys
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))
from app.auth import hash_password
from app.database import Base, SessionLocal, engine
from app.models import POItem, PurchaseOrder, User, Vendor

Base.metadata.create_all(bind=engine)
db = SessionLocal()
try:
    if not db.query(User).filter(User.email == 'admin@po.local').first():
        db.add(User(nama='Admin Pengadaan', email='admin@po.local', password_hash=hash_password('admin123'), role='admin'))
    if not db.query(User).filter(User.email == 'staf@po.local').first():
        db.add(User(nama='Staf Pengadaan', email='staf@po.local', password_hash=hash_password('staf123'), role='staf_pengadaan'))
    db.flush()
    vendors = []
    for name, address in [('PT Nusantara Teknologi', 'Jl. Sudirman No. 10, Jakarta'), ('CV Sumber Makmur', 'Jl. Gatot Subroto No. 22, Bandung'), ('PT Arunika Logistik', 'Jl. Ahmad Yani No. 8, Surabaya')]:
        vendor = db.query(Vendor).filter(Vendor.nama == name).first() or Vendor(nama=name, alamat=address, email=f'procurement@{name.lower().split()[1]}.co.id', telepon='021-555-0100')
        db.add(vendor); db.flush(); vendors.append(vendor)
    if db.query(PurchaseOrder).count() == 0:
        samples = [('PO-2026-001', vendors[0], 'approved', Decimal('18500000')), ('PO-2026-002', vendors[1], 'reviewed', Decimal('12750000')), ('PO-2026-003', vendors[2], 'extracted', Decimal('9800000')), ('PO-2026-004', vendors[0], 'uploaded', Decimal('24500000')), ('PO-2026-005', vendors[1], 'approved', Decimal('16200000')), ('PO-2026-006', vendors[2], 'extracted', Decimal('7350000'))]
        for idx, (no_po, vendor, status, total) in enumerate(samples):
            subtotal = (total / Decimal('1.11')).quantize(Decimal('0.01')); ppn = total - subtotal
            po = PurchaseOrder(no_po=no_po, tanggal_po=date.today() - timedelta(days=idx * 3), vendor=vendor, subtotal=subtotal, ppn=ppn, total=total, termin_pembayaran='30 hari', tanggal_pengiriman=date.today() + timedelta(days=14), status=status, file_path=None, raw_ocr_text='Data demo hasil OCR sintetis.', extraction_json={'no_po': no_po, 'vendor': {'nama': vendor.nama, 'alamat': vendor.alamat}, 'items': [{'nama_barang': 'Laptop bisnis 14 inci', 'qty': 5, 'satuan': 'unit', 'harga_satuan': float(subtotal / 5), 'subtotal': float(subtotal)}], 'subtotal': float(subtotal), 'ppn': float(ppn), 'total': float(total), '_warnings': [{'field': 'items[].subtotal', 'message': 'Periksa kembali subtotal item terhadap qty × harga satuan.'}] if idx == 1 else []})
            db.add(po); db.flush(); db.add(POItem(purchase_order=po, nama_barang='Laptop bisnis 14 inci', qty=5, satuan='unit', harga_satuan=subtotal / 5, subtotal=subtotal))
    db.commit(); print('Seed selesai. Login: admin@po.local/admin123 atau staf@po.local/staf123')
finally:
    db.close()
