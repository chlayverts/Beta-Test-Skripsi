# Checklist Finalisasi Skripsi

## Artefak implementasi

- [x] Monorepo backend FastAPI, frontend Next.js, dataset, dan docs.
- [x] Modul OCR Tesseract/PaddleOCR adapter dan preprocessing.
- [x] Modul ekstraksi LLM dengan schema Pydantic dan retry maksimal dua kali.
- [x] Validator aturan bisnis dan baseline regex.
- [x] JWT authentication dan role admin/staf pengadaan.
- [x] Upload, review, approve, daftar PO, ekspor CSV, dan vendor CRUD.
- [x] Seed akun serta data demo.

## Artefak evaluasi

- [x] CSV evaluasi OCR baseline 60 dokumen.
- [ ] Jalankan dan arsipkan evaluasi ulang OCR/ekstraksi untuk seluruh Dataset v2 200 dokumen.
- [x] CSV evaluasi ekstraksi 240 detail rows.
- [x] Tabel dan grafik Bab 4.
- [x] Black-box test 9/9 PASS pada frontend mode demo.
- [x] Backend contract test 4 PASS.
- [ ] Integration test PostgreSQL/provider LLM nyata; saat ini BLOCKED karena environment belum tersedia.
- [ ] Pengumpulan dan analisis kuesioner SUS dari responden nyata.

## Dokumen skripsi

- [x] Bab 4 hasil dan pembahasan.
- [x] Bab 5 kesimpulan dan saran.
- [x] Keterbatasan sistem dan penelitian.
- [x] Diagram use case, activity, sequence, dan arsitektur.
- [x] Lima screenshot prototype.
- [ ] Sesuaikan format heading, penomoran tabel/gambar, dan gaya sitasi dengan template kampus.
- [ ] Tambahkan daftar tabel dan daftar gambar setelah dokumen utama digabung.
- [ ] Verifikasi seluruh cross-reference tabel/gambar di naskah final.

## Sebelum sidang/demo

- [ ] Jalankan `docker compose up --build` pada komputer yang memiliki Docker.
- [ ] Jalankan migration dan seed.
- [ ] Isi konfigurasi provider LLM tanpa menaruh secret di repository.
- [ ] Uji upload satu PDF sintetis dan simpan screenshot log.
- [ ] Pastikan akun demo dan password presentasi diganti setelah demo.
- [ ] Simpan salinan arsip project dan hasil evaluasi.
