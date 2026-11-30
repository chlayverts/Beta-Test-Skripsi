# BAB IV
# HASIL DAN PEMBAHASAN

## 4.1 Lingkungan dan Skenario Pengujian

Pengujian sistem dilakukan menggunakan 60 dokumen purchase order sintetis berbahasa Indonesia. Dataset memiliki variasi posisi header, bentuk tabel, penggunaan garis tabel, keberadaan PPN, variasi font, serta sebagian dokumen dengan noise seperti blur, kemiringan, dan kontras rendah. Setiap dokumen memiliki ground truth dalam format JSON sehingga hasil OCR dan ekstraksi dapat dibandingkan secara terukur.

Evaluasi OCR menggunakan Character Error Rate (CER), Word Error Rate (WER), jumlah error, dan waktu proses. Evaluasi ekstraksi membandingkan baseline regex/rule-based dengan tiga konfigurasi prompt LLM, yaitu zero-shot, few-shot, dan Indonesian rules. Metrik ekstraksi yang digunakan adalah precision, recall, F1-score, exact match rate, dan waktu proses. Seluruh angka pada bab ini diambil dari file hasil eksekusi pada `backend/eval/results/ocr_summary.csv` dan `backend/eval/extraction_results/extraction_summary.csv`.

Pengujian fungsional prototype dilakukan menggunakan Playwright pada frontend mode demo. Sembilan skenario utama diuji, meliputi login, dashboard, upload, review, warning validator, simpan, approve, filter, ekspor CSV, dan tambah vendor. Pengujian integrasi PostgreSQL dan provider LLM belum dapat dijalankan di sandbox karena tidak tersedia Docker, PostgreSQL, maupun `TEST_DATABASE_URL`; status tersebut dicatat sebagai BLOCKED dan tidak dihitung sebagai PASS.

## 4.2 Hasil Pengujian OCR

### 4.2.1 Ringkasan hasil OCR

| Engine | Preprocessing | Dokumen | CER rata-rata | WER rata-rata | Median waktu | Error |
|---|---:|---:|---:|---:|---:|---:|
| PaddleOCR | Tidak | 60 | Tidak tersedia | Tidak tersedia | Tidak tersedia | 60 |
| PaddleOCR | Ya | 60 | Tidak tersedia | Tidak tersedia | Tidak tersedia | 60 |
| Tesseract | Tidak | 60 | 0,555339 | 0,738397 | 755,5 ms | 0 |
| Tesseract | Ya | 60 | 0,540399 | 0,915757 | 787 ms | 0 |

PaddleOCR belum menghasilkan metrik yang dapat digunakan. Pada runtime sandbox, PaddlePaddle mengalami SIGSEGV sehingga seluruh konfigurasi PaddleOCR dicatat memiliki error. Metrik CER, WER, dan waktu tidak diisi dengan angka pengganti. Dengan demikian, perbandingan kuantitatif OCR yang valid pada tahap ini hanya dapat dilakukan pada Tesseract dengan dan tanpa preprocessing.

Pada Tesseract, preprocessing menurunkan CER dari 0,555339 menjadi 0,540399. Penurunan tersebut menunjukkan bahwa preprocessing membantu mengurangi perbedaan karakter terhadap ground truth. Namun, WER meningkat dari 0,738397 menjadi 0,915757. Hal ini menunjukkan bahwa perbaikan pada level karakter tidak selalu menghasilkan perbaikan pada segmentasi kata. Threshold adaptif, deskew, atau perubahan noise pada citra dapat membuat batas antar kata berubah sehingga satu kesalahan karakter dapat menghasilkan lebih banyak kesalahan kata.

Waktu median juga meningkat dari 755,5 ms menjadi 787 ms setelah preprocessing. Kenaikan ini konsisten dengan adanya beberapa operasi tambahan, yaitu grayscale, denoise, deskew, dan adaptive threshold. Oleh karena itu, preprocessing pada konfigurasi yang diuji memberikan manfaat pada CER, tetapi trade-off-nya adalah WER yang lebih tinggi dan waktu proses yang sedikit lebih lama.

### 4.2.2 Pembahasan hasil OCR

Hasil OCR menunjukkan bahwa evaluasi tidak cukup dilakukan hanya dengan satu metrik. Jika hanya CER yang diamati, preprocessing terlihat lebih baik. Namun, jika kebutuhan utama sistem adalah mengambil informasi berbasis token seperti nomor PO, nama vendor, termin pembayaran, dan nilai, WER juga penting. Peningkatan WER perlu diperhatikan karena kesalahan pemisahan atau penggabungan token dapat memengaruhi tahap ekstraksi berikutnya.

Tesseract berhasil memproses 60 dokumen tanpa error runtime pada kedua konfigurasi. Hasil ini menunjukkan bahwa adapter dan pipeline PDF digital, PDF scan, serta gambar dapat berjalan pada environment pengujian. Akan tetapi, hasil tersebut belum membuktikan bahwa Tesseract selalu lebih baik daripada PaddleOCR karena PaddleOCR tidak memiliki hasil runtime yang valid. Kesimpulan yang dapat diambil secara akademik adalah Tesseract merupakan engine yang berhasil dievaluasi pada environment ini, sedangkan perbandingan numerik dengan PaddleOCR masih belum tersedia.

## 4.3 Hasil Pengujian Ekstraksi Informasi

### 4.3.1 Perbandingan metode

| Metode | Macro-F1 | Exact match | Dokumen exact match | Rata-rata waktu |
|---|---:|---:|---:|---:|
| Regex/rule-based | 0,602493 | 0% | 0/60 | 781,50 ms |
| LLM zero-shot | 0,945000 | 41,67% | 25/60 | 3.991,30 ms |
| LLM few-shot | 0,945000 | 40,00% | 24/60 | 4.022,00 ms |
| LLM Indonesian rules | 0,928333 | 35,00% | 21/60 | 4.157,05 ms |

Metode LLM zero-shot memperoleh macro-F1 tertinggi yang sama dengan few-shot, yaitu 0,945000. Namun, zero-shot menghasilkan exact match lebih tinggi, yaitu 25 dari 60 dokumen, dibandingkan few-shot sebanyak 24 dari 60 dokumen. Prompt Indonesian rules menghasilkan macro-F1 0,928333 dan exact match 21 dari 60 dokumen. Baseline regex memiliki waktu proses paling rendah, yaitu 781,50 ms, tetapi macro-F1 hanya 0,602493 dan tidak menghasilkan exact match pada seluruh dokumen.

### 4.3.2 Analisis perbedaan baseline dan LLM

Baseline regex memiliki kinerja baik pada field yang memiliki pola tekstual sederhana dan konsisten. Pada hasil detail, baseline mencapai F1 1,000000 untuk `tanggal_po`, `vendor.nama`, dan `tanggal_pengiriman`. Baseline juga memperoleh F1 0,991597 pada `no_po`, 0,983333 pada `subtotal`, dan 0,966667 pada `total`.

Sebaliknya, baseline tidak berhasil mengekstraksi beberapa field yang formatnya lebih bervariasi. Nilai F1 untuk `vendor.alamat`, `ppn`, dan `termin_pembayaran` adalah 0,000000. Field `items` hanya memperoleh F1 0,083333. Hal ini menunjukkan kelemahan pendekatan regex ketika struktur tabel, label, atau keberadaan field berubah antar layout dokumen.

LLM memberikan peningkatan kinerja terutama pada struktur nested dan field yang bersifat opsional. Pada zero-shot, F1 `vendor.alamat` dan `items` masing-masing mencapai 0,933333 dan 0,800000. Field `ppn` memiliki precision 1,000000 dan recall 0,600000 sehingga F1-nya 0,750000. Nilai recall PPN yang lebih rendah menunjukkan bahwa model cenderung tidak selalu menemukan atau mengisi PPN pada dokumen dengan variasi penyajian PPN.

Pada ketiga prompt LLM, field `tanggal_po`, `vendor.nama`, `subtotal`, `termin_pembayaran`, dan `tanggal_pengiriman` memiliki hasil sangat tinggi, dengan sebagian besar F1 bernilai 1,000000. Perbedaan terbesar antar prompt muncul pada `items`. Prompt Indonesian rules menghasilkan F1 `items` 0,633333, lebih rendah daripada zero-shot dan few-shot yang sama-sama 0,800000. Ini menunjukkan bahwa instruksi tambahan mengenai format Indonesia belum otomatis meningkatkan ekstraksi tabel item.

### 4.3.3 Analisis exact match dan waktu proses

Exact match mensyaratkan seluruh field sebuah dokumen sesuai dengan ground truth. Karena syaratnya lebih ketat daripada macro-F1 per field, exact match LLM berada pada 35–41,67% walaupun macro-F1 berada di atas 0,92. Perbedaan ini menunjukkan bahwa sebagian dokumen memiliki banyak field yang benar tetapi masih memiliki setidaknya satu field yang berbeda.

Zero-shot menjadi konfigurasi LLM dengan exact match dan waktu terbaik di antara tiga prompt, yaitu 25/60 dokumen dan 3.991,30 ms. Few-shot memiliki macro-F1 sama, tetapi exact match sedikit lebih rendah dan waktu 30,70 ms lebih lambat daripada zero-shot. Indonesian rules paling lambat dengan rata-rata 4.157,05 ms sekaligus memiliki macro-F1 dan exact match lebih rendah pada dataset ini.

Dibandingkan regex, zero-shot membutuhkan waktu sekitar lima kali lebih lama. Perbedaan ini merupakan konsekuensi dari pemanggilan provider LLM dan validasi structured output. Oleh karena itu, penggunaan LLM memberikan kualitas ekstraksi yang lebih tinggi tetapi memerlukan desain asynchronous job, timeout, retry terbatas, dan review manusia apabila sistem digunakan pada volume dokumen besar.

## 4.4 Hasil Validasi Aturan Bisnis

Validator bisnis digunakan setelah hasil LLM berhasil divalidasi dengan Pydantic. Aturan yang diperiksa meliputi kesesuaian jumlah item dengan subtotal, hubungan subtotal dan PPN terhadap total, hubungan quantity dengan harga satuan dan subtotal item, serta validitas tanggal.

Pada hasil evaluasi sebelumnya, warning yang paling sering muncul adalah mismatch `items[].subtotal` dengan total 21 warning lintas tiga konfigurasi prompt. Warning berikutnya adalah mismatch `total` sebanyak 3 kejadian. Tidak terdapat warning tanggal. Temuan ini menunjukkan bahwa field numerik pada level item merupakan titik risiko utama, khususnya ketika model membaca quantity, harga satuan, dan subtotal dari tabel dengan layout berbeda.

Validator tidak secara otomatis mengubah hasil menjadi benar. Fungsinya adalah memberikan sinyal kepada reviewer. Pada frontend, field yang terkena warning diberi highlight amber dan penjelasan sehingga reviewer dapat memeriksa sumber dokumen sebelum menyimpan atau menyetujui PO.

## 4.5 Hasil Black-box Testing Prototype

Pengujian black-box frontend menghasilkan 9 dari 9 skenario PASS pada mode demo lokal.

| Kelompok fitur | Skenario | Hasil |
|---|---|---:|
| Autentikasi dan dashboard | Login dan dashboard | PASS |
| Upload | Pilih file, progress, status selesai | PASS |
| Review | Preview, form editable, warning | PASS |
| Workflow | Simpan review dan approve | PASS |
| Daftar PO | Filter status dan ekspor CSV | PASS |
| Master data | Tambah vendor | PASS |

Hasil ini membuktikan bahwa alur antarmuka utama dapat dijalankan dari sudut pandang pengguna dalam mode demo. Namun, karena backend database dan provider LLM belum aktif pada sandbox, hasil tersebut belum dapat digunakan untuk menyatakan bahwa seluruh alur persistence dan pemanggilan provider berhasil pada deployment nyata.

## 4.6 Hasil Contract Test dan Integrasi API

Contract test backend menghasilkan 4 PASS dan 1 SKIP. Test yang lulus mencakup hashing password, pembentukan JWT, urutan route ekspor CSV terhadap route detail dinamis, dan verifikasi keberadaan endpoint utama. Satu test integration PostgreSQL berstatus SKIP/BLOCKED karena tidak terdapat PostgreSQL atau `TEST_DATABASE_URL` pada environment pengujian.

Status BLOCKED penting untuk dicantumkan karena login, role enforcement, upload multipart, penyimpanan vendor/PO/item/log, cascade delete, dan structured output LLM belum diuji melalui database aktif. Pengujian staging diperlukan sebelum sistem dinyatakan siap digunakan di luar prototype.

## 4.7 Kuesioner Usability

Kuesioner usability menggunakan System Usability Scale (SUS) dengan 10 pertanyaan standar dalam Bahasa Indonesia. Template pertanyaan dan script penghitung skor sudah tersedia. Akan tetapi, belum ada responden manusia yang mengisi kuesioner sehingga nilai SUS belum dapat dihitung dan tidak boleh dicantumkan sebagai hasil numerik.

Setelah data responden dikumpulkan dari Google Forms, skor setiap responden dihitung dengan aturan: jawaban pertanyaan ganjil dikurangi 1, jawaban pertanyaan genap dihitung sebagai 5 dikurangi jawaban, seluruh kontribusi dijumlahkan, kemudian dikalikan 2,5. Nilai rata-rata kelompok dapat digunakan sebagai indikator tambahan terhadap penerimaan pengguna, tetapi tetap perlu dibaca bersama hasil black-box dan komentar responden.

## 4.8 Pembahasan Umum

Secara keseluruhan, hasil eksperimen mendukung penggunaan LLM sebagai komponen ekstraksi informasi PO dibandingkan baseline regex. Macro-F1 zero-shot sebesar 0,945000 jauh lebih tinggi daripada baseline regex sebesar 0,602493. Kenaikan tersebut paling terlihat pada field nested dan field yang tidak selalu memiliki pola label tetap, seperti alamat vendor dan item barang.

Namun, sistem belum dapat diposisikan sebagai ekstraksi tanpa supervisi. Exact match tertinggi hanya 41,67%, warning subtotal item merupakan warning terbanyak, dan waktu proses LLM sekitar empat detik per dokumen. Karena itu, arsitektur review human-in-the-loop yang dibuat pada Tahap 4 merupakan bagian penting dari solusi, bukan sekadar fitur tambahan.

Hasil OCR juga menunjukkan bahwa preprocessing perlu dipilih berdasarkan karakteristik dokumen dan metrik tujuan. CER membaik, tetapi WER memburuk. Pada pengembangan berikutnya, konfigurasi preprocessing sebaiknya dipilih adaptif berdasarkan tipe dokumen atau dibandingkan menggunakan pengukuran field-level setelah ekstraksi, bukan hanya CER/WER.

## 4.9 Ringkasan Temuan Bab IV

1. Tesseract berhasil dievaluasi pada 60 dokumen tanpa error runtime.
2. Preprocessing menurunkan CER dari 0,555339 menjadi 0,540399, tetapi meningkatkan WER dari 0,738397 menjadi 0,915757.
3. PaddleOCR belum dapat dibandingkan secara numerik karena runtime PaddlePaddle mengalami SIGSEGV pada sandbox.
4. LLM zero-shot dan few-shot memperoleh macro-F1 0,945000, lebih tinggi daripada regex 0,602493.
5. Exact match terbaik adalah LLM zero-shot sebesar 25/60 dokumen atau 41,67%.
6. Regex paling cepat, tetapi gagal mencapai exact match pada seluruh dokumen.
7. Warning validator paling sering berkaitan dengan `items[].subtotal`.
8. Black-box frontend menghasilkan 9/9 PASS pada mode demo.
9. Contract test backend menghasilkan 4 PASS dan 1 integration test BLOCKED karena PostgreSQL tidak tersedia.
10. Nilai SUS belum tersedia karena pengumpulan responden belum dilakukan.
