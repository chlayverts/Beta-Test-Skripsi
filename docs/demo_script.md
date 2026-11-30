# Naskah Demo Sidang

## Durasi target

Demo utama ditargetkan 5–7 menit. Gunakan akun `admin@po.local` / `admin123` pada mode demo jika environment provider/database belum tersedia.

## Urutan demo

1. **Login — 30 detik.** Jelaskan bahwa sistem memiliki role admin dan staf pengadaan. Masuk ke workspace Procure.
2. **Dashboard — 45 detik.** Tunjukkan jumlah PO per status, total nilai bulan berjalan, dan tabel PO terbaru. Tekankan bahwa dashboard membantu menentukan dokumen yang perlu ditinjau.
3. **Upload — 60 detik.** Buka Upload PO, pilih PDF/PNG, tunjukkan drag-and-drop atau tombol pilih file, progress, dan status pipeline OCR → LLM → validator.
4. **Review — 2 menit.** Tunjukkan preview dokumen di kiri dan form hasil ekstraksi di kanan. Buka contoh `PO-2026-002` agar warning `items[].subtotal` terlihat. Jelaskan bahwa highlight amber bukan error final, melainkan sinyal untuk verifikasi manusia.
5. **Simpan dan Approve — 45 detik.** Edit satu field, klik Simpan review, lalu Approve PO. Tunjukkan perubahan status.
6. **Daftar dan ekspor — 45 detik.** Gunakan filter status approved, lalu klik Ekspor CSV. Jelaskan bahwa data dapat ditelusuri berdasarkan status/vendor/bulan.
7. **Master vendor — 30 detik.** Tunjukkan kartu vendor dan form tambah vendor.
8. **Hasil penelitian — 60 detik.** Sampaikan macro-F1 LLM zero-shot `0,945000`, regex `0,602493`, exact match terbaik `25/60`, dan CER Tesseract preprocessing `0,540399`. Jelaskan secara eksplisit bahwa PaddleOCR dan integration PostgreSQL masih BLOCKED pada environment pengujian.

## Jawaban untuk pertanyaan umum

**Mengapa memakai LLM?** Karena hasil evaluasi menunjukkan LLM lebih mampu menangani nested item dan variasi layout dibandingkan regex.

**Mengapa masih perlu review?** Exact match terbaik baru 41,67% dan warning subtotal item paling sering muncul, sehingga keputusan akhir tetap berada pada reviewer.

**Mengapa PaddleOCR belum dibandingkan?** Runtime PaddlePaddle mengalami SIGSEGV pada sandbox. Penelitian tidak mengarang angka ketika engine tidak berhasil dieksekusi.

**Apakah sistem sudah production-ready?** Belum. Prototype sudah siap demonstrasi, tetapi perlu integration test PostgreSQL/provider LLM, security hardening, storage durable, dan SUS dengan responden.
