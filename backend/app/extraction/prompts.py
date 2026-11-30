from __future__ import annotations

from .schema import PurchaseOrderExtraction


OUTPUT_RULES = """
Keluarkan hanya JSON sesuai schema. Jangan menebak. Jika nilai tidak ditemukan atau tidak terbaca, gunakan null.
items boleh null jika tabel barang tidak terbaca. Nilai numerik harus berupa angka tanpa simbol mata uang.
Tanggal output harus ISO YYYY-MM-DD. Jangan menambahkan field di luar schema.
"""


def schema_description() -> str:
    return str(PurchaseOrderExtraction.model_json_schema())


def build_prompt(version: str, raw_ocr_text: str) -> tuple[str, str]:
    system = 'Anda adalah extractor Purchase Order Indonesia yang konservatif dan akurat.'
    if version == 'zero_shot':
        user = f"Ekstrak informasi dari OCR berikut ke schema PurchaseOrderExtraction. {OUTPUT_RULES}\nSchema: {schema_description()}\nOCR:\n{raw_ocr_text}"
    elif version == 'few_shot':
        examples = """
Contoh 1 OCR: No PO PO-01; tanggal 01/02/2026; vendor PT A; total Rp 1.100.
Contoh 1 JSON: {\"no_po\":\"PO-01\",\"tanggal_po\":\"2026-02-01\",\"vendor\":{\"nama\":\"PT A\",\"alamat\":null},\"items\":null,\"subtotal\":1000,\"ppn\":100,\"total\":1100,\"termin_pembayaran\":null,\"tanggal_pengiriman\":null}
Contoh 2 OCR: Vendor CV B, barang Pulpen qty 2 harga 5000 subtotal 10000.
Contoh 2 JSON: {\"no_po\":null,\"tanggal_po\":null,\"vendor\":{\"nama\":\"CV B\",\"alamat\":null},\"items\":[{\"nama_barang\":\"Pulpen\",\"qty\":2,\"satuan\":null,\"harga_satuan\":5000,\"subtotal\":10000}],\"subtotal\":null,\"ppn\":null,\"total\":null,\"termin_pembayaran\":null,\"tanggal_pengiriman\":null}
"""
        user = f"{examples}\nSekarang ekstrak OCR berikut. {OUTPUT_RULES}\nSchema: {schema_description()}\nOCR:\n{raw_ocr_text}"
    elif version == 'indonesian_rules':
        user = f"Ekstrak PO Indonesia dengan aturan format berikut: gunakan titik sebagai pemisah ribuan pada input seperti Rp 1.250.000, hilangkan Rp dan titik saat output angka; tanggal input dd/mm/yyyy harus menjadi YYYY-MM-DD; pertahankan nama dan satuan persis; jangan mengisi nilai yang tidak ada. {OUTPUT_RULES}\nSchema: {schema_description()}\nOCR:\n{raw_ocr_text}"
    else:
        raise ValueError(f'Prompt version tidak dikenal: {version}')
    return system, user
