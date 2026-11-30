# Tahap 9 — Finalisasi dan Rehearsal Sidang

## Keputusan scope

Tahap 9 adalah tahap finalisasi project skripsi. Tidak ada jumlah tahap baku dari Manus; tahap baru diperlukan hanya jika ada perubahan requirement, bug, revisi pembimbing, atau pengujian tambahan. Dengan artefak di bawah, project dapat dianggap berada pada status prototype siap demonstrasi dengan beberapa item staging yang masih perlu dilakukan.

## Status release

Dataset v2 telah diperluas menjadi 200 PO sintetis. Angka OCR dan ekstraksi yang tercantum dalam release ini masih merupakan baseline dari 60 dokumen yang sudah dieksekusi sebelumnya; perluasan dataset tidak otomatis berarti evaluasi 200 dokumen sudah selesai.

| Area | Status | Bukti |
|---|---|---|
| Backend FastAPI dan 21 route | PASS | Import FastAPI dan compile backend |
| Frontend Next.js | PASS | `npm run build` |
| Frontend black-box mode demo | PASS | 9/9 Playwright test |
| Backend contract test | PASS | 4 test lulus |
| PostgreSQL integration | BLOCKED | PostgreSQL/TEST_DATABASE_URL tidak tersedia di sandbox |
| LLM upload integration | BLOCKED | Provider belum dijalankan melalui staging endpoint |
| OCR Tesseract | PASS | Baseline 60 dokumen, 0 runtime error |
| OCR PaddleOCR | BLOCKED | PaddlePaddle SIGSEGV pada sandbox |
| SUS usability study | PENDING | Belum ada respons responden |
| Bab 4 | READY | Markdown dan PDF tersedia |
| Bab 5 | READY | Markdown dan PDF tersedia |
| Archive | READY | Arsip project dibuat dari repository `po-extraction-llm-ocr` |

## Pemeriksaan final yang dijalankan

```bash
cd frontend
npm run build
node tests/blackbox.mjs

cd ../
python3 -m compileall -q backend/app backend/scripts
/tmp/po-venv/bin/python -m pytest -q backend/tests/test_api_integration.py -rs
```

Expected evidence pada environment saat ini: frontend build PASS, black-box 9/9 PASS, backend compile/import PASS, dan contract test 4 PASS + 1 SKIP/BLOCKED.

## Item wajib sebelum deployment nyata

1. Jalankan PostgreSQL staging, migration, seed, dan integration test.
2. Konfigurasikan provider LLM dan lakukan minimal satu upload PDF sintetis melalui endpoint.
3. Simpan bukti response API, row database, extraction log, dan screenshot hasil review.
4. Ganti `JWT_SECRET`, password akun demo, dan jangan commit `.env`.
5. Uji restore database serta object storage apabila file upload dipindahkan dari local storage.
6. Kumpulkan respons SUS sebelum menulis kesimpulan usability.

## Keputusan akademik

Prototype dapat dipresentasikan untuk menunjukkan alur aplikasi dan hasil eksperimen OCR/LLM. Klaim production readiness, perbandingan PaddleOCR numerik, integrasi PostgreSQL penuh, dan usability SUS belum boleh ditulis sebagai hasil yang sudah terbukti.
