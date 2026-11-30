from __future__ import annotations

import csv
import io
import logging
import os
import shutil
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import UUID

from fastapi import Depends, FastAPI, File, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import func, or_, text
from sqlalchemy.orm import Session, joinedload

from .auth import create_access_token, current_user, hash_password, require_roles, verify_password
from .database import get_db
from .extraction.extractor import POExtractor
from .extraction.schema import PurchaseOrderExtraction
from .extraction.validator import validate_business_rules
from .models import ExtractionLog, POItem, PurchaseOrder, User, Vendor
from .ocr.engines import create_engine
from .ocr.pipeline import recognize_document
from .ocr.preprocessing import PreprocessConfig
from .schemas import DashboardSummary, HealthResponse, LoginRequest, POItemRead, PurchaseOrderRead, PurchaseOrderUpdate, TokenResponse, UserRead, VendorCreate, VendorRead

logger = logging.getLogger(__name__)
app = FastAPI(title='Sistem Ekstraksi Purchase Order API', version='0.4.0', description='API prototype fungsional untuk ekstraksi informasi purchase order menggunakan Large Language Model dan Optical Character Recognition.')
app.add_middleware(CORSMiddleware, allow_origins=os.getenv('CORS_ORIGINS', 'http://localhost:3000').split(','), allow_credentials=True, allow_methods=['*'], allow_headers=['*'])
STORAGE_DIR = Path(os.getenv('UPLOAD_DIR', Path(__file__).resolve().parents[2] / 'storage' / 'uploads'))
STORAGE_DIR.mkdir(parents=True, exist_ok=True)
app.mount('/storage', StaticFiles(directory=STORAGE_DIR.parent), name='storage')


def _read(po: PurchaseOrder) -> dict:
    data = PurchaseOrderRead.model_validate(po).model_dump()
    data['vendor_nama'] = po.vendor.nama if po.vendor else None
    data['warnings'] = (po.extraction_json or {}).get('_warnings', [])
    data['extraction_json'] = po.extraction_json
    return data


def _get_po(db: Session, po_id: UUID) -> PurchaseOrder:
    po = db.query(PurchaseOrder).options(joinedload(PurchaseOrder.vendor), joinedload(PurchaseOrder.items)).filter(PurchaseOrder.id == po_id).first()
    if not po:
        raise HTTPException(status_code=404, detail='Purchase order tidak ditemukan.')
    return po


def _vendor(db: Session, nama: str, alamat: str | None = None) -> Vendor:
    item = db.query(Vendor).filter(func.lower(Vendor.nama) == nama.strip().lower()).first()
    if item:
        if alamat and not item.alamat:
            item.alamat = alamat
        return item
    item = Vendor(nama=nama.strip(), alamat=alamat)
    db.add(item)
    db.flush()
    return item

@app.get('/health', response_model=HealthResponse)
def health(db: Session = Depends(get_db)):
    db.execute(text('SELECT 1'))
    return {'status': 'ok', 'service': 'po-extraction-backend'}

@app.post('/api/auth/login', response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower().strip()).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail='Email atau kata sandi salah.')
    return {'access_token': create_access_token(user), 'user': UserRead.model_validate(user)}

@app.get('/api/auth/me', response_model=UserRead)
def me(user: User = Depends(current_user)):
    return user

@app.get('/api/purchase-orders', response_model=list[PurchaseOrderRead])
def list_purchase_orders(
    status: str | None = None,
    vendor: str | None = None,
    tanggal_mulai: date | None = None,
    tanggal_akhir: date | None = None,
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    user: User = Depends(current_user),
):
    query = db.query(PurchaseOrder).options(joinedload(PurchaseOrder.vendor), joinedload(PurchaseOrder.items))
    if status: query = query.filter(PurchaseOrder.status == status)
    if vendor: query = query.join(Vendor).filter(Vendor.nama.ilike(f'%{vendor}%'))
    if tanggal_mulai: query = query.filter(PurchaseOrder.tanggal_po >= tanggal_mulai)
    if tanggal_akhir: query = query.filter(PurchaseOrder.tanggal_po <= tanggal_akhir)
    return [_read(po) for po in query.order_by(PurchaseOrder.created_at.desc()).limit(limit).all()]

@app.get('/api/purchase-orders/export.csv')
def export_csv(status: str | None = None, db: Session = Depends(get_db), user: User = Depends(current_user)):
    query = db.query(PurchaseOrder).options(joinedload(PurchaseOrder.vendor)).order_by(PurchaseOrder.tanggal_po.desc())
    if status: query = query.filter(PurchaseOrder.status == status)
    output = io.StringIO(); writer = csv.writer(output); writer.writerow(['No PO', 'Tanggal', 'Vendor', 'Subtotal', 'PPN', 'Total', 'Status'])
    for po in query.all(): writer.writerow([po.no_po, po.tanggal_po, po.vendor.nama if po.vendor else '', po.subtotal, po.ppn, po.total, po.status])
    return StreamingResponse(iter([output.getvalue()]), media_type='text/csv', headers={'Content-Disposition': 'attachment; filename=purchase-orders.csv'})

@app.get('/api/purchase-orders/{po_id}', response_model=PurchaseOrderRead)
def purchase_order_detail(po_id: UUID, db: Session = Depends(get_db), user: User = Depends(current_user)):
    return _read(_get_po(db, po_id))

@app.get('/api/dashboard/summary', response_model=DashboardSummary)
def dashboard(db: Session = Depends(get_db), user: User = Depends(current_user)):
    rows = db.query(PurchaseOrder).options(joinedload(PurchaseOrder.vendor), joinedload(PurchaseOrder.items)).order_by(PurchaseOrder.created_at.desc()).limit(8).all()
    counts = {key: db.query(PurchaseOrder).filter(PurchaseOrder.status == key).count() for key in ('uploaded', 'extracted', 'reviewed', 'approved')}
    now = datetime.now(timezone.utc)
    first = date(now.year, now.month, 1)
    total = db.query(func.coalesce(func.sum(PurchaseOrder.total), 0)).filter(PurchaseOrder.tanggal_po >= first).scalar() or 0
    return {'counts': counts, 'total_bulan_ini': total, 'recent': [_read(po) for po in rows]}

@app.post('/api/purchase-orders/upload', response_model=PurchaseOrderRead, status_code=201)
async def upload_purchase_order(file: UploadFile = File(...), db: Session = Depends(get_db), user: User = Depends(require_roles('admin', 'staf_pengadaan'))):
    suffix = Path(file.filename or '').suffix.lower() or '.bin'
    allowed_suffixes = {'.pdf', '.png', '.jpg', '.jpeg'}
    if suffix not in allowed_suffixes:
        raise HTTPException(status_code=415, detail='Format file tidak didukung. Gunakan PDF, PNG, atau JPG.')
    payload = await file.read()
    if not payload: raise HTTPException(status_code=400, detail='File kosong.')
    if len(payload) > 15 * 1024 * 1024:
        raise HTTPException(status_code=413, detail='Ukuran file melebihi batas 15 MB.')
    safe_name = f'{datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")}_{Path(file.filename or "dokumen").name.replace("/", "_")}'
    target = STORAGE_DIR / safe_name
    target.write_bytes(payload)
    try:
        with NamedTemporaryFile(suffix=suffix, delete=True) as temporary:
            temporary.write(payload); temporary.flush()
            ocr = recognize_document(temporary.name, create_engine('tesseract'), preprocess=True, preprocess_config=PreprocessConfig())
        if not ocr.text: raise HTTPException(status_code=422, detail='OCR tidak menghasilkan teks.')
        started = datetime.now(timezone.utc)
        extraction, meta = POExtractor().extract(ocr.text, prompt_version='zero_shot')
        if meta.get('error'): raise HTTPException(status_code=503, detail=f'Ekstraksi LLM gagal: {meta["error"]}')
        if not extraction.no_po or not extraction.tanggal_po or not extraction.vendor or not extraction.vendor.nama:
            raise HTTPException(status_code=422, detail='Hasil ekstraksi belum memiliki nomor PO, tanggal, atau vendor.')
        if db.query(PurchaseOrder).filter(PurchaseOrder.no_po == extraction.no_po).first():
            raise HTTPException(status_code=409, detail=f'Nomor PO {extraction.no_po} sudah terdaftar.')
        vendor = _vendor(db, extraction.vendor.nama, extraction.vendor.alamat)
        po = PurchaseOrder(no_po=extraction.no_po, tanggal_po=extraction.tanggal_po, vendor=vendor, subtotal=extraction.subtotal or 0, ppn=extraction.ppn or 0, total=extraction.total or 0, termin_pembayaran=extraction.termin_pembayaran, tanggal_pengiriman=extraction.tanggal_pengiriman, status='extracted', file_path=f'/storage/uploads/{safe_name}', raw_ocr_text=ocr.text)
        payload_json = extraction.as_json_dict(); payload_json['_warnings'] = meta.get('warnings', [])
        po.extraction_json = payload_json
        db.add(po); db.flush()
        for item in extraction.items or []:
            if item.nama_barang:
                db.add(POItem(purchase_order=po, nama_barang=item.nama_barang, qty=item.qty or 0, satuan=item.satuan or '-', harga_satuan=item.harga_satuan or 0, subtotal=item.subtotal or 0))
        db.add(ExtractionLog(po_id=po.id, waktu_ocr_ms=ocr.elapsed_ms, waktu_llm_ms=meta.get('elapsed_ms'), model=os.getenv('LLM_MODEL', 'gpt-6-luna')))
        db.commit(); db.refresh(po)
        return _read(_get_po(db, po.id))
    except HTTPException:
        db.rollback(); raise
    except Exception as exc:
        db.rollback(); logger.exception('Pipeline upload gagal', extra={'filename': file.filename})
        raise HTTPException(status_code=500, detail='Pipeline upload gagal. Periksa log server untuk detail.') from exc

@app.patch('/api/purchase-orders/{po_id}', response_model=PurchaseOrderRead)
def update_purchase_order(po_id: UUID, payload: PurchaseOrderUpdate, db: Session = Depends(get_db), user: User = Depends(require_roles('admin', 'staf_pengadaan'))):
    po = _get_po(db, po_id)
    vendor = _vendor(db, payload.vendor_nama, payload.vendor_alamat)
    po.no_po, po.tanggal_po, po.vendor_id = payload.no_po, payload.tanggal_po, vendor.id
    po.subtotal, po.ppn, po.total = payload.subtotal, payload.ppn, payload.total
    po.termin_pembayaran, po.tanggal_pengiriman, po.status = payload.termin_pembayaran, payload.tanggal_pengiriman, 'reviewed'
    po.items.clear()
    for item in payload.items:
        po.items.append(POItem(nama_barang=item.nama_barang, qty=item.qty, satuan=item.satuan, harga_satuan=item.harga_satuan, subtotal=item.subtotal))
    extracted = {'no_po': payload.no_po, 'tanggal_po': payload.tanggal_po, 'vendor': {'nama': payload.vendor_nama, 'alamat': payload.vendor_alamat}, 'items': [i.model_dump() for i in payload.items], 'subtotal': payload.subtotal, 'ppn': payload.ppn, 'total': payload.total, 'termin_pembayaran': payload.termin_pembayaran, 'tanggal_pengiriman': payload.tanggal_pengiriman}
    warnings = validate_business_rules(PurchaseOrderExtraction.model_validate(extracted))
    po.extraction_json = PurchaseOrderExtraction.model_validate(extracted).as_json_dict() | {'_warnings': warnings}
    db.commit(); db.refresh(po)
    return _read(_get_po(db, po.id))

@app.post('/api/purchase-orders/{po_id}/approve', response_model=PurchaseOrderRead)
def approve_purchase_order(po_id: UUID, db: Session = Depends(get_db), user: User = Depends(require_roles('admin', 'staf_pengadaan'))):
    po = _get_po(db, po_id)
    if po.status not in ('extracted', 'reviewed'): raise HTTPException(status_code=409, detail='PO hanya dapat di-approve dari status extracted atau reviewed.')
    po.status = 'approved'; db.commit(); db.refresh(po)
    return _read(_get_po(db, po.id))

@app.delete('/api/purchase-orders/{po_id}', status_code=204)
def delete_purchase_order(po_id: UUID, db: Session = Depends(get_db), user: User = Depends(require_roles('admin'))):
    po = _get_po(db, po_id); db.delete(po); db.commit()

@app.get('/api/vendors', response_model=list[VendorRead])
def list_vendors(db: Session = Depends(get_db), user: User = Depends(current_user)):
    return db.query(Vendor).order_by(Vendor.nama.asc()).all()

@app.post('/api/vendors', response_model=VendorRead, status_code=201)
def create_vendor(payload: VendorCreate, db: Session = Depends(get_db), user: User = Depends(require_roles('admin', 'staf_pengadaan'))):
    if db.query(Vendor).filter(func.lower(Vendor.nama) == payload.nama.lower()).first(): raise HTTPException(status_code=409, detail='Vendor sudah ada.')
    item = Vendor(**payload.model_dump()); db.add(item); db.commit(); db.refresh(item); return item

@app.patch('/api/vendors/{vendor_id}', response_model=VendorRead)
def update_vendor(vendor_id: UUID, payload: VendorCreate, db: Session = Depends(get_db), user: User = Depends(require_roles('admin', 'staf_pengadaan'))):
    item = db.get(Vendor, vendor_id)
    if not item: raise HTTPException(status_code=404, detail='Vendor tidak ditemukan.')
    for key, value in payload.model_dump().items(): setattr(item, key, value)
    db.commit(); db.refresh(item); return item

@app.delete('/api/vendors/{vendor_id}', status_code=204)
def delete_vendor(vendor_id: UUID, db: Session = Depends(get_db), user: User = Depends(require_roles('admin'))):
    item = db.get(Vendor, vendor_id)
    if not item: raise HTTPException(status_code=404, detail='Vendor tidak ditemukan.')
    if db.query(PurchaseOrder).filter(PurchaseOrder.vendor_id == vendor_id).first(): raise HTTPException(status_code=409, detail='Vendor masih digunakan oleh PO.')
    db.delete(item); db.commit()

@app.post('/api/ocr')
async def run_ocr(file: UploadFile = File(...), engine: str = Query('tesseract', pattern='^(tesseract|paddleocr)$'), preprocess: bool = Query(True), grayscale: bool = Query(True), denoise: bool = Query(True), deskew: bool = Query(True), adaptive_threshold: bool = Query(True)):
    suffix = Path(file.filename or '').suffix.lower() or '.bin'; payload = await file.read()
    if not payload: raise HTTPException(status_code=400, detail='File kosong.')
    try:
        ocr_engine = create_engine(engine)
        with NamedTemporaryFile(suffix=suffix, delete=True) as temporary:
            temporary.write(payload); temporary.flush(); config = PreprocessConfig(grayscale=grayscale, denoise=denoise, deskew=deskew, adaptive_threshold=adaptive_threshold); result = recognize_document(temporary.name, ocr_engine, preprocess=preprocess, preprocess_config=config)
        return {'filename': file.filename, 'engine': result.engine, 'source_type': result.source_type, 'pages': result.pages, 'preprocessing': preprocess, 'preprocess_config': config.__dict__, 'text': result.text, 'elapsed_ms': result.elapsed_ms, 'error': result.error}
    except (ValueError, RuntimeError) as exc: raise HTTPException(status_code=503, detail=str(exc)) from exc
