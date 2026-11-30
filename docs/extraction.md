# Modul Ekstraksi LLM — Tahap 3

## Komponen

- `backend/app/extraction/schema.py` — schema Pydantic `PurchaseOrderExtraction`, `VendorExtraction`, dan `POItemExtraction`. Field yang tidak ditemukan dapat bernilai `null`; extra field ditolak.
- `backend/app/extraction/extractor.py` — provider OpenAI-compatible dengan structured JSON schema, validasi Pydantic, dan maksimal dua retry setelah percobaan awal gagal.
- `backend/app/extraction/prompts.py` — prompt `zero_shot`, `few_shot`, dan `indonesian_rules`.
- `backend/app/extraction/validator.py` — warning aturan subtotal item, subtotal + PPN, qty × harga, dan tanggal.
- `backend/app/extraction/baseline.py` — baseline OCR + regex/rule-based.
- `backend/eval/eval_extraction.py` — evaluator seluruh PNG yang tersedia, dengan precision/recall/F1 per field, exact match, waktu proses, dan error. Output yang tersimpan saat ini adalah baseline 60 dokumen.

## Konfigurasi provider

Salin `.env.example` lalu isi API key. Default evaluasi menggunakan model `gpt-6-luna`, tetapi provider dapat diganti tanpa mengubah kode:

```env
LLM_PROVIDER=openai_compatible
LLM_MODEL=gpt-6-luna
LLM_API_KEY=...
LLM_BASE_URL=https://...
LLM_TIMEOUT_SECONDS=120
```

Kode membaca `LLM_API_KEY` dari environment; jika kosong, fallback ke `OPENAI_API_KEY`. `LLM_BASE_URL` opsional untuk endpoint OpenAI-compatible lain. Structured output menggunakan `response_format.type=json_schema` dengan schema ketat.

## Menjalankan evaluasi

```bash
cd backend
python eval/eval_extraction.py
```

File keluaran:

- `backend/eval/extraction_results/extraction_results.csv` — satu baris per dokumen dan metode.
- `backend/eval/extraction_results/extraction_summary.csv` — precision, recall, F1 per field, exact match rate, waktu, dan error.

## Hasil aktual 60 dokumen

| Metode | Macro precision | Macro recall | Macro F1 | Exact match | Rata-rata waktu |
|---|---:|---:|---:|---:|---:|
| Regex | 0.603333 | 0.601667 | 0.602493 | 0/60 (0.000000) | 781.50 ms |
| LLM zero-shot | 0.970000 | 0.930000 | 0.945000 | 25/60 (0.416667) | 3991.30 ms |
| LLM few-shot | 0.970000 | 0.930000 | 0.945000 | 24/60 (0.400000) | 4022.00 ms |
| LLM Indonesian rules | 0.953333 | 0.913333 | 0.928333 | 21/60 (0.350000) | 4157.05 ms |

Seluruh 180 panggilan LLM (60 dokumen × 3 prompt) selesai tanpa error provider dan tanpa retry yang diperlukan pada hasil evaluasi ini. Regex juga selesai tanpa exception.

### F1 per field yang paling rendah

- Regex: `vendor.alamat`, `ppn`, dan `termin_pembayaran` masing-masing F1 `0.000000`; `items` F1 `0.083333`.
- Zero-shot dan few-shot: `ppn` F1 `0.750000`, `items` F1 `0.800000`, `vendor.alamat` F1 `0.933333`.
- Indonesian rules: `items` F1 `0.633333`, `ppn` F1 `0.750000`, `vendor.alamat` F1 `0.933333`.

### Warning aturan bisnis

Warning yang tercatat berasal dari hasil LLM dan berjumlah 8 per versi prompt. Secara total lintas tiga prompt, pola paling sering adalah mismatch `items[].subtotal` (21 warning: indeks item berbeda), disusul mismatch `total` (3 warning). Tidak ada warning tanggal pada hasil batch.

### Interpretasi

Pada dataset ini, LLM jauh lebih baik daripada regex untuk metadata vendor, termin, PPN, dan baris item. Zero-shot memiliki exact match tertinggi (`25/60`) dan waktu rata-rata terendah di antara tiga prompt. Few-shot memiliki metrik field agregat yang sama tetapi exact match sedikit lebih rendah. Instruksi format Indonesia justru paling rendah pada exact match dan item F1; aturan format tidak otomatis memperbaiki pembacaan tabel.

Perbandingan ini mengukur **OCR Tesseract mentah + ekstraksi**, bukan pembacaan gambar langsung oleh LLM. Karena itu, kesalahan OCR tetap menjadi sumber error upstream. Evaluator membandingkan field secara exact setelah normalisasi whitespace, tanggal ISO, dan angka Decimal.
