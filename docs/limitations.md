# Keterbatasan Sistem yang Ditemukan

1. **PaddleOCR belum memiliki metrik runtime yang valid.** Adapter PaddleOCR telah dibuat, tetapi runtime PaddlePaddle mengalami SIGSEGV pada sandbox. Karena itu summary OCR baseline mencatat 60 error untuk konfigurasi PaddleOCR dan kolom CER/WER tetap kosong. Tidak ada angka PaddleOCR yang diimputasi.

2. **Preprocessing tidak memperbaiki seluruh metrik.** Pada Tesseract, CER rata-rata turun dari `0.55533876` tanpa preprocessing menjadi `0.54039858` dengan preprocessing, tetapi WER meningkat dari `0.73839699` menjadi `0.91575715`. Artinya dampak preprocessing bergantung pada karakteristik noise dan metrik yang dipakai.

3. **Dataset masih sintetis dan evaluasi belum mencakup seluruh Dataset v2.** Dataset v2 telah diperluas menjadi 200 PO buatan dengan variasi layout, tetapi metrik yang tersedia pada release ini masih berasal dari baseline 60 PO. Dataset sintetis belum mewakili seluruh variasi dokumen vendor nyata, kualitas scan lapangan, tulisan tangan, cap, tanda tangan, atau dokumen multi halaman kompleks.

4. **LLM masih membutuhkan review manusia.** Pada baseline 60 PO, macro-F1 terbaik adalah `0.945000`, tetapi exact match tertinggi hanya `0.416667` (25 dari 60 dokumen). Warning validator paling sering terkait `items[].subtotal`, sehingga hasil ekstraksi tidak boleh langsung dianggap final tanpa pemeriksaan reviewer.

5. **Provider LLM menambah latensi.** Regex memiliki rata-rata waktu `781.50 ms`, sedangkan LLM berada pada `3991.30–4157.05 ms`. Sistem perlu queue/background job, timeout, retry budget, dan observability yang lebih kuat untuk volume produksi.

6. **Integrasi produksi belum dibuktikan di sandbox.** Pengujian Playwright Tahap 5 menjalankan frontend mode demo karena PostgreSQL dan provider LLM tidak aktif. Compile/import backend lulus, tetapi integrasi nyata upload→OCR→LLM→PostgreSQL perlu dijalankan pada staging.

7. **Penyimpanan file masih lokal untuk prototype.** Upload disimpan pada direktori lokal `storage/uploads`. Deployment multi-instance memerlukan object storage durable dan pengaturan akses file yang lebih ketat.

8. **JWT dan akun demo masih konfigurasi development.** `JWT_SECRET` wajib diganti dengan secret kuat dan akun demo wajib dinonaktifkan atau mengganti password sebelum penggunaan nyata. Belum ada refresh token, rotasi secret, rate limiting, atau audit log lengkap.

9. **Skor SUS belum tersedia.** Template dan skrip perhitungan telah dibuat, tetapi belum ada responden manusia yang mengisi kuesioner. Oleh karena itu tidak boleh dilaporkan nilai SUS sebelum data responden dikumpulkan.
