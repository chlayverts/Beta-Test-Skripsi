# Sistem Ekstraksi Purchase Order

Monorepo skripsi **Implementasi Large Language Model dan Optical Character Recognition untuk Ekstraksi Informasi Purchase Order pada Sistem Administrasi Pengadaan Berbasis Web**. Implementasi ini mengikuti metode prototyping: fondasi database dan dataset sintetis pada Tahap 1, OCR pada Tahap 2, ekstraksi LLM pada Tahap 3, dan prototype alur operasional pada Tahap 4.

## Struktur

`backend/` berisi REST API FastAPI, model SQLAlchemy, migration Alembic, modul OCR, extractor LLM, validator bisnis, autentikasi JWT, dan seed demo. `frontend/` berisi Next.js App Router + TypeScript + Tailwind dengan halaman login, dashboard, upload, review, daftar PO, dan master vendor. `dataset/` berisi 60 PO sintetis PDF/PNG beserta ground truth JSON. `docs/` menyimpan ERD, catatan evaluasi, dan screenshot dokumentasi. `docker-compose.yml` menjalankan PostgreSQL, backend, dan frontend.

## Menjalankan dengan Docker

Salin `.env.example` menjadi `.env`, isi `JWT_SECRET`, dan isi `LLM_API_KEY` bila ingin mencoba upload nyata melalui provider LLM.

```bash
cp .env.example .env
docker compose up --build
```

Frontend tersedia di `http://localhost:3000`, backend di `http://localhost:8000`, dan Swagger UI di `http://localhost:8000/docs`. PostgreSQL memakai database `po_extraction`, user `po_user`, dan password `po_password`. Setelah service database siap, jalankan seed dari container backend:

```bash
docker compose exec backend python scripts/seed_demo.py
```

Migration Alembic tetap menjadi sumber perubahan schema. Jika image yang digunakan belum menjalankan migration otomatis, jalankan `docker compose exec backend alembic upgrade head` sebelum seed.

## Menjalankan secara lokal

Backend membutuhkan Python 3.12, Tesseract dengan bahasa `ind` dan `eng`, serta PostgreSQL.

```bash
cd backend
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
python scripts/seed_demo.py
uvicorn app.main:app --reload --port 8000
```

Pada terminal lain:

```bash
cd frontend
npm install
npm run dev
```

Frontend membaca `NEXT_PUBLIC_API_URL` dan default ke `http://localhost:8000`. Bila backend belum aktif, frontend menyediakan mode demo lokal ketika login dengan salah satu akun demo; mode ini memungkinkan alur UI dan screenshot didemokan tanpa mengarang respons API.

## Akun demo

| Peran | Email | Kata sandi | Hak akses |
|---|---|---|---|
| Admin | `admin@po.local` | `admin123` | Semua operasi termasuk hapus vendor dan PO |
| Staf pengadaan | `staf@po.local` | `staf123` | Upload, review, approve, dan kelola vendor |

## Kontrak endpoint Tahap 4

Autentikasi menggunakan `POST /api/auth/login` dengan body JSON `{email,password}` dan bearer JWT. `GET /api/auth/me` mengembalikan pengguna aktif. Dashboard tersedia pada `GET /api/dashboard/summary`.

Alur dokumen menggunakan `POST /api/purchase-orders/upload` (multipart `file`) untuk menyimpan file, menjalankan OCR, memanggil extractor LLM, memvalidasi business rules, lalu menyimpan PO berstatus `extracted`. `GET /api/purchase-orders` menerima filter `status`, `vendor`, `tanggal_mulai`, `tanggal_akhir`, dan `limit`. Detail ada di `GET /api/purchase-orders/{id}`. Hasil review diperbarui melalui `PATCH /api/purchase-orders/{id}`, persetujuan melalui `POST /api/purchase-orders/{id}/approve`, dan penghapusan melalui `DELETE /api/purchase-orders/{id}`; penghapusan dibatasi untuk admin. `GET /api/purchase-orders/export.csv` mengekspor data.

Master vendor memakai `GET/POST /api/vendors`, `PATCH /api/vendors/{id}`, dan `DELETE /api/vendors/{id}`. Semua mutation memvalidasi role di server, bukan mempercayai UI. File upload lokal disajikan melalui path `/storage/uploads/...`; pada deployment produksi, direktori ini sebaiknya diganti object storage durable.

## Fitur frontend

Dashboard menampilkan jumlah PO per status, total nilai PO bulan berjalan, dan PO terbaru. Upload menyediakan alternatif keyboard untuk drag-and-drop, progress upload, dan status pipeline. Review menggunakan split pane: preview dokumen di kiri, form editable di kanan; warning validator diberi latar amber, ikon teks, dan penjelasan. Daftar PO menyediakan filter status/vendor/bulan dan ekspor CSV. Master vendor menyediakan form create demo dan kartu data vendor. Semua form memiliki label, focus state, live region untuk status, dan dukungan reduced motion.

## Dataset dan evaluasi sebelumnya

Untuk membuat ulang dataset sintetis:

```bash
cd dataset
python3 generate_dataset.py
```

Hasil evaluasi OCR berada di `backend/eval/results/ocr_summary.csv` dan evaluasi ekstraksi di `backend/eval/extraction_results/extraction_summary.csv`. Angka evaluasi Tahap 2–3 pada dokumentasi dipertahankan apa adanya dari eksekusi sebelumnya; PaddleOCR dicatat unavailable saat runtime sandbox mengalami SIGSEGV, tanpa mengarang metrik.

## Screenshot dokumentasi

Lima screenshot prototype berada di [`docs/screenshots/`](docs/screenshots/): login, dashboard, upload, review, dan daftar purchase order. Screenshot direkam pada mode demo lokal agar dapat direproduksi tanpa kredensial provider LLM.

## Tahap 5 — Pengujian untuk skripsi

Dokumen black-box testing dan tabel hasil aktual tersedia pada [`docs/black_box_testing.md`](docs/black_box_testing.md) dan [`docs/testing/blackbox_results.md`](docs/testing/blackbox_results.md). Suite Playwright terakhir menghasilkan 9/9 PASS untuk alur frontend mode demo. Template kuesioner SUS Bahasa Indonesia, template CSV Google Forms, dan skrip penghitung skor tersedia pada [`docs/sus_questionnaire.md`](docs/sus_questionnaire.md), [`docs/sus_template.csv`](docs/sus_template.csv), dan [`docs/sus_score.py`](docs/sus_score.py). Skor SUS belum dilaporkan karena belum ada responden manusia.

Ringkasan evaluasi aktual OCR dan ekstraksi, tabel CSV Bab 4, serta grafik tersedia pada [`docs/evaluation/`](docs/evaluation/). Empat diagram Mermaid berada pada [`docs/diagrams.md`](docs/diagrams.md), sementara keterbatasan sistem ditulis pada [`docs/limitations.md`](docs/limitations.md). Ringkasan navigasi artefak Tahap 5 tersedia pada [`docs/tahap5.md`](docs/tahap5.md).

## Tahap 6 — Integrasi dan pengujian API

Contract test backend tersedia pada [`backend/tests/test_api_integration.py`](backend/tests/test_api_integration.py) dan dapat dijalankan dengan `pytest`. Hasil terbaru adalah 4 test PASS dan 1 test integration BLOCKED karena sandbox tidak menyediakan PostgreSQL. Detail status, perintah staging, dan hardening upload/API tersedia pada [`docs/tahap6_integration.md`](docs/tahap6_integration.md). Gunakan `backend/requirements-dev.txt` untuk memasang dependency pengujian.

## Tahap 7 — Bab 4 hasil dan pembahasan

Narasi siap masuk skripsi, tabel hasil OCR/ekstraksi, analisis exact match, pembahasan validator, hasil black-box, status contract test, dan catatan SUS tersedia pada [`docs/bab4_hasil_dan_pembahasan.md`](docs/bab4_hasil_dan_pembahasan.md). Seluruh angka dibedakan berdasarkan sumber bukti aktual; skor SUS belum dicantumkan karena belum ada responden.

## Tahap 8 — Bab 5 dan finalisasi

Kesimpulan, keterbatasan, saran pengembangan, dan pernyataan kesiapan prototype tersedia pada [`docs/bab5_kesimpulan_dan_saran.md`](docs/bab5_kesimpulan_dan_saran.md). Checklist finalisasi kode, pengujian, dokumen, dan persiapan demo tersedia pada [`docs/finalisasi_skripsi.md`](docs/finalisasi_skripsi.md).

## Tahap 9 — Finalisasi dan rehearsal sidang

Tidak ada batas jumlah tahap yang ditetapkan Manus; penomoran hanya cara mengelompokkan pekerjaan. Tahap 9 ditetapkan sebagai finalisasi prototype dan rehearsal sidang. Status release, blocker, dan pemeriksaan akhir tersedia pada [`docs/tahap9_final_release.md`](docs/tahap9_final_release.md), sementara urutan demo 5–7 menit tersedia pada [`docs/demo_script.md`](docs/demo_script.md). Manifest artefak release tersedia pada [`docs/release_manifest.json`](docs/release_manifest.json).
