# Black-box Testing Tahap 5

## Ruang lingkup

Pengujian black-box memeriksa perilaku yang terlihat oleh pengguna tanpa menguji implementasi internal. Suite Playwright dijalankan terhadap frontend Next.js pada mode demo lokal. Mode ini sengaja digunakan karena PostgreSQL dan provider LLM tidak aktif di sandbox; hasil yang disebut PASS di bawah adalah bukti alur UI, bukan bukti integrasi database/LLM produksi.

Perintah yang dijalankan:

```bash
cd frontend
node tests/blackbox.mjs
```

Hasil eksekusi terakhir: **9/9 PASS**. Detail mesin juga tersimpan dalam `docs/testing/blackbox_results.json` dan tabel otomatis dalam `docs/testing/blackbox_results.md`.

## Matriks hasil

| ID | Skenario | Input | Hasil diharapkan | Hasil aktual | Status |
|---|---|---|---|---|---|
| BB-01 | Login akun demo valid | `admin@po.local / admin123` | Form login tampil dan dapat digunakan | Form login tampil dan akun demo siap digunakan | PASS |
| BB-02 | Dashboard setelah login | Klik Masuk ke workspace | Dashboard menampilkan metrik status dan PO terbaru | Dashboard dan tabel PO terbaru tampil | PASS |
| BB-03 | Upload PO dan status proses | File dokumen demo | Progress selesai dan status sukses | Status selesai tampil dan diarahkan ke review demo | PASS |
| BB-04 | Review dua kolom dan warning | Buka `PO-2026-002` | Preview, form editable, dan warning amber tampil | Heading review dan warning validator tampil | PASS |
| BB-05 | Simpan hasil review | Edit nama vendor lalu Simpan | Pesan perubahan tersimpan | Pesan perubahan tersimpan tampil | PASS |
| BB-06 | Approve PO | Klik Approve PO | PO masuk status approved | Pesan `PO disetujui` tampil | PASS |
| BB-07 | Filter daftar PO | Status = approved | Hanya baris approved tampil | Hasil filter menampilkan baris approved | PASS |
| BB-08 | Ekspor CSV | Klik Ekspor CSV | Browser membuat file CSV | Download event diterima dan filename CSV tersedia | PASS |
| BB-09 | Tambah vendor | `PT Vendor Uji` | Kartu vendor baru tampil | Kartu vendor baru tampil | PASS |

## Pemeriksaan tambahan

`python3 -m compileall -q app scripts` berhasil. Import aplikasi FastAPI berhasil dan menghasilkan 21 route. `npm run build` berhasil untuk seluruh route frontend. Pemeriksaan ini bukan pengganti integration test dengan PostgreSQL, Tesseract, dan provider LLM aktif.

## Gap yang belum dapat diberi status PASS

Mutation API nyata, login terhadap tabel `users`, foreign key/cascade database, upload multipart ke FastAPI, OCR runtime di endpoint upload, structured output provider LLM, dan role enforcement API belum dijalankan end-to-end pada database aktif. Semua area tersebut harus diuji pada environment staging dengan `.env` yang sesuai sebelum deployment.
