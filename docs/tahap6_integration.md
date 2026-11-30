# Tahap 6 — Integrasi dan Pengujian API

## Status environment

Pada saat pengujian, sandbox tidak menyediakan Docker CLI, `psql`, binary PostgreSQL, atau service PostgreSQL pada port 5432. Provider LLM juga belum dikonfigurasi sebagai service aplikasi yang dapat dipanggil melalui endpoint. Oleh sebab itu, pengujian dibagi menjadi contract test yang dapat dijalankan lokal dan integration test yang menunggu `TEST_DATABASE_URL` pada staging.

## Perubahan hardening

Route `GET /api/purchase-orders/export.csv` dipindahkan sebelum route dinamis `GET /api/purchase-orders/{po_id}`. Tanpa perubahan ini, path `export.csv` berpotensi diproses sebagai UUID dan menghasilkan 422. Endpoint upload juga sekarang menolak ekstensi selain PDF/PNG/JPG/JPEG dengan 415 dan ukuran lebih dari 15 MB dengan 413. Pesan error pipeline dibuat generik untuk client dan detail dicatat melalui logger server.

## Contract test

Perintah:

```bash
/tmp/po-venv/bin/python -m pytest -q backend/tests/test_api_integration.py -rs
```

Hasil aktual: **4 passed, 1 skipped**. Test yang lulus memverifikasi password hashing, pembentukan JWT, urutan route CSV terhadap route UUID, dan keberadaan endpoint utama. Satu test integration berstatus skipped/BLOCKED karena `TEST_DATABASE_URL` tidak diset dan PostgreSQL tidak tersedia.

## Cara menjalankan integration test nyata

Pada environment staging yang memiliki PostgreSQL:

```bash
export TEST_DATABASE_URL='postgresql+psycopg://po_user:po_password@localhost:5432/po_extraction_test'
export DATABASE_URL="$TEST_DATABASE_URL"
cd backend
alembic upgrade head
python scripts/seed_demo.py
cd ..
/tmp/po-venv/bin/python -m pytest -q backend/tests/test_api_integration.py -rs
```

Untuk pengujian pipeline upload penuh, set `LLM_API_KEY`, `LLM_BASE_URL` bila provider compatible digunakan, dan pastikan Tesseract bahasa `ind` serta `eng` terpasang. Test berikutnya harus menambahkan assertion terhadap row `purchase_orders`, `po_items`, `vendors`, dan `extraction_logs` setelah upload berhasil.

## Risiko yang tersisa

Belum ada bukti eksekusi nyata pada PostgreSQL, foreign-key cascade, migration dari database kosong, LLM structured output melalui endpoint, atau role enforcement dengan data database. Status tersebut sengaja dicatat sebagai BLOCKED, bukan PASS.
