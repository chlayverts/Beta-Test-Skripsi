# BAB V
# KESIMPULAN DAN SARAN

## 5.1 Kesimpulan

Berdasarkan perancangan, implementasi, dan evaluasi sistem, dapat ditarik beberapa kesimpulan berikut.

1. Sistem administrasi pengadaan berbasis web berhasil dirancang sebagai prototype dengan arsitektur monorepo yang terdiri dari backend FastAPI, frontend Next.js, PostgreSQL, modul OCR, modul ekstraksi LLM, validator aturan bisnis, autentikasi JWT, role-based access control, workflow review/approve, dan master vendor. Alur utama yang tersedia adalah login, upload dokumen, ekstraksi, review, persetujuan, pencarian data, ekspor CSV, dan pengelolaan vendor.

2. Modul OCR berhasil menangani PDF digital melalui ekstraksi teks langsung menggunakan PyMuPDF serta dokumen scan atau gambar melalui pipeline OCR. Pada 60 dokumen, Tesseract berhasil dijalankan tanpa error runtime. Konfigurasi dengan preprocessing menghasilkan CER rata-rata `0,540399`, lebih rendah dibandingkan konfigurasi tanpa preprocessing sebesar `0,555339`. Namun, WER meningkat dari `0,738397` menjadi `0,915757`, sehingga preprocessing tidak dapat dinyatakan lebih baik pada seluruh metrik.

3. PaddleOCR belum dapat dievaluasi secara numerik pada environment pengujian karena runtime PaddlePaddle mengalami SIGSEGV. Oleh karena itu, tidak dapat disimpulkan bahwa PaddleOCR lebih baik atau lebih buruk daripada Tesseract berdasarkan eksperimen ini. Metrik PaddleOCR sengaja tidak diisi untuk menghindari klaim yang tidak didukung data.

4. Modul ekstraksi LLM memberikan hasil yang lebih baik daripada baseline regex/rule-based pada dataset yang diuji. LLM zero-shot memperoleh macro-F1 `0,945000`, sedangkan regex memperoleh macro-F1 `0,602493`. LLM zero-shot juga menghasilkan exact match tertinggi, yaitu `25 dari 60 dokumen` atau `41,67%`. Hasil ini menunjukkan bahwa LLM lebih mampu menangani struktur nested, variasi layout, dan field yang tidak selalu memiliki pola teks tetap.

5. Keunggulan akurasi LLM disertai trade-off waktu proses. Regex memiliki rata-rata waktu `781,50 ms`, sedangkan LLM membutuhkan sekitar `3.991,30–4.157,05 ms` per dokumen. Dengan demikian, LLM lebih sesuai untuk meningkatkan kualitas ekstraksi dalam workflow yang memiliki review, tetapi penggunaan pada volume besar memerlukan optimasi asynchronous processing atau queue.

6. Validator aturan bisnis berhasil digunakan untuk menandai hasil ekstraksi yang perlu diperiksa. Warning terbanyak ditemukan pada `items[].subtotal`, sebanyak 21 kejadian lintas tiga konfigurasi prompt. Temuan ini memperkuat pentingnya workflow human-in-the-loop, karena hasil dengan macro-F1 tinggi belum menjamin seluruh field pada sebuah dokumen benar secara bersamaan.

7. Black-box testing pada frontend mode demo menghasilkan `9/9 PASS` untuk fitur login, dashboard, upload, review, warning, simpan, approve, filter, ekspor CSV, dan tambah vendor. Contract test backend menghasilkan `4 PASS` dan `1 SKIP`. Test yang di-skip berstatus BLOCKED karena PostgreSQL dan environment staging belum tersedia, sehingga integration persistence dan provider LLM belum dapat diklaim lulus.

8. Tujuan prototyping tercapai pada tingkat prototype fungsional dan evaluasi algoritmik. Sistem sudah cukup untuk memperlihatkan alur operasional pengadaan dan membandingkan pendekatan OCR serta ekstraksi, tetapi belum dapat dianggap sebagai sistem production-ready sebelum integration test, security hardening, dan usability study dengan responden nyata selesai.

## 5.2 Keterbatasan Penelitian dan Sistem

Angka evaluasi yang dilaporkan dalam bab ini berasal dari baseline 60 dokumen sintetis. Dataset v2 telah diperluas menjadi 200 dokumen, tetapi evaluasi ulang penuh terhadap 200 dokumen belum dijalankan sehingga belum boleh digunakan untuk menggantikan angka baseline pada bab ini. Distribusi layout dan noise sintetis juga belum sepenuhnya mewakili dokumen vendor nyata. PaddleOCR tidak menghasilkan metrik akibat kegagalan runtime PaddlePaddle pada environment pengujian. Evaluasi integrasi backend dengan PostgreSQL dan provider LLM juga belum dapat dijalankan karena keterbatasan environment sandbox.

Exact match LLM zero-shot masih sebesar 41,67%, sehingga sistem membutuhkan pemeriksaan reviewer. Kesalahan paling sering pada subtotal item menunjukkan bahwa pembacaan tabel numerik masih menjadi tantangan. Penyimpanan file masih menggunakan direktori lokal prototype, bukan object storage durable. Selain itu, konfigurasi JWT, akun demo, rate limiting, rotasi secret, audit log lengkap, dan monitoring produksi masih perlu diperkuat.

Evaluasi usability menggunakan SUS belum menghasilkan skor karena kuesioner baru disiapkan dan belum diisi oleh responden. Oleh karena itu, penerimaan pengguna belum dapat disimpulkan secara kuantitatif dari penelitian ini.

## 5.3 Saran Pengembangan

1. Menjalankan integration test pada environment staging dengan PostgreSQL aktif, migration dari database kosong, seed demo, Tesseract, dan provider LLM yang dikonfigurasi. Pengujian perlu memeriksa row vendor, purchase order, item, dan extraction log setelah upload.

2. Mengulang evaluasi PaddleOCR pada environment yang stabil atau menggunakan container dengan versi PaddlePaddle yang kompatibel. Hasilnya perlu dibandingkan dengan Tesseract pada dataset, preprocessing, dan metrik yang sama.

3. Mengembangkan strategi preprocessing adaptif berdasarkan kualitas dan tipe dokumen. Pemilihan konfigurasi sebaiknya mempertimbangkan CER, WER, dan akurasi field hasil ekstraksi secara bersamaan.

4. Meningkatkan ekstraksi tabel item dengan pendekatan layout-aware OCR, table detection, atau model vision-language yang dapat mempertahankan hubungan kolom quantity, harga satuan, dan subtotal.

5. Menambahkan asynchronous job queue untuk pipeline OCR dan LLM agar request upload tidak menunggu proses panjang. Sistem juga perlu idempotency key, retry budget, timeout, status job, serta notifikasi progres yang tersimpan.

6. Mengembangkan audit trail untuk perubahan hasil review dan approval. Setiap perubahan sebaiknya mencatat pengguna, waktu, nilai sebelum, nilai sesudah, dan alasan perubahan.

7. Mengganti penyimpanan lokal dengan object storage, menambahkan antivirus/file inspection, validasi MIME berbasis isi file, signed URL, dan kebijakan retensi dokumen.

8. Melakukan security hardening sebelum deployment, termasuk secret management, refresh token atau session policy, rate limiting login, lockout, security headers, pembatasan CORS, dan penghapusan akun demo.

9. Mengumpulkan respons SUS dari pengguna sasaran, minimal staf pengadaan dan admin, lalu melaporkan skor per responden, rata-rata, median, distribusi, dan komentar kualitatif.

10. Memperluas dataset menggunakan dokumen anonim dari beberapa vendor dan menambahkan skenario multi-halaman, cap, tanda tangan, scan miring, kontras rendah, serta field PPN yang tidak konsisten.

## 5.4 Pernyataan Kesiapan Prototype

Prototype siap digunakan untuk demonstrasi alur dan pembahasan hasil eksperimen pada skripsi. Fitur antarmuka utama telah diuji secara black-box pada mode demo dan artefak evaluasi telah direproduksi dari CSV hasil eksperimen. Prototype belum dinyatakan siap sebagai deployment produksi karena integration test PostgreSQL/provider LLM, usability study SUS, penguatan keamanan, dan validasi dokumen vendor nyata masih harus dilakukan.
