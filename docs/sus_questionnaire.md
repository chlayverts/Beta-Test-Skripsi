# Kuesioner System Usability Scale (SUS)

## Judul Google Form

Evaluasi Kemudahan Penggunaan Sistem Administrasi Purchase Order

## Deskripsi

Kuesioner ini digunakan untuk menilai persepsi kemudahan penggunaan prototype Procure. Jawablah berdasarkan pengalaman Anda setelah mencoba alur login, melihat dashboard, upload dokumen, review hasil ekstraksi, approve PO, mencari data, dan mengelola vendor. Tidak ada jawaban benar atau salah.

## Skala jawaban

Gunakan tipe pertanyaan **Linear scale** dengan rentang 1–5 untuk setiap pernyataan:

1 = Sangat tidak setuju; 2 = Tidak setuju; 3 = Netral; 4 = Setuju; 5 = Sangat setuju.

## Pertanyaan standar SUS dalam Bahasa Indonesia

1. Saya ingin menggunakan sistem ini lagi.
2. Saya merasa sistem ini terlalu rumit untuk digunakan.
3. Saya merasa sistem ini mudah digunakan.
4. Saya membutuhkan bantuan orang lain atau petunjuk teknis untuk dapat menggunakan sistem ini.
5. Saya merasa fungsi-fungsi dalam sistem ini terintegrasi dengan baik.
6. Saya merasa terdapat terlalu banyak ketidakkonsistenan dalam sistem ini.
7. Saya membayangkan sebagian besar orang dapat belajar menggunakan sistem ini dengan cepat.
8. Saya merasa sistem ini sangat sulit digunakan.
9. Saya merasa percaya diri saat menggunakan sistem ini.
10. Saya perlu mempelajari banyak hal sebelum dapat menggunakan sistem ini.

## Pertanyaan profil opsional

- Peran responden: Admin / Staf pengadaan / Pengguna lain.
- Frekuensi menggunakan sistem administrasi pengadaan: Belum pernah / Jarang / Kadang-kadang / Sering.
- Komentar atau saran perbaikan: jawaban paragraf.

## Aturan perhitungan

Untuk pertanyaan bernomor ganjil, kontribusi = jawaban − 1. Untuk pertanyaan bernomor genap, kontribusi = 5 − jawaban. Jumlahkan seluruh kontribusi, kemudian kalikan 2,5. Nilai akhir SUS berada pada rentang 0–100. File `sus_score.py` dapat menghitung skor per responden dari CSV export Google Forms.
