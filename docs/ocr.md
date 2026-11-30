# Modul OCR — Tahap 2

## Komponen

- `backend/app/ocr/preprocessing.py` menyediakan `PreprocessConfig` dan pipeline OpenCV berurutan: grayscale, median denoise, deskew, dan adaptive threshold. Semua langkah dapat diaktifkan/nonaktifkan melalui parameter boolean.
- `backend/app/ocr/engines.py` mendefinisikan interface `OCREngine` dan `OCRResult`, dengan adapter `TesseractEngine(lang='ind+eng')` serta `PaddleOCREngine`.
- `backend/app/ocr/pipeline.py` mendeteksi PDF digital dengan PyMuPDF. Jika `page.get_text()` menghasilkan teks, teks dikembalikan langsung sebagai `source_type=digital_pdf`. PDF scan dirender menjadi gambar lalu diproses oleh engine OCR. File gambar langsung diproses sebagai `source_type=image`.
- `backend/eval/eval_ocr.py` memakai PNG sintetis agar setiap dokumen pada dataset yang dipilih benar-benar melewati OCR; PDF sintetisnya bersifat digital sehingga akan diproses lewat jalur teks langsung PyMuPDF. Output yang tersimpan saat ini adalah baseline 60 dokumen.

## Endpoint

```text
POST /api/ocr?engine=tesseract&preprocess=true
```

Parameter preprocessing:

```text
&grayscale=true
&denoise=true
&deskew=true
&adaptive_threshold=true
```

Contoh:

```bash
curl -X POST \
  'http://localhost:8000/api/ocr?engine=tesseract&preprocess=true&deskew=false' \
  -F 'file=@dataset/png/PO-2026-0001.png'
```

Response berisi `text`, `elapsed_ms`, `engine`, `source_type`, `pages`, `preprocess_config`, dan `error`.

## Evaluasi

```bash
cd backend
python eval/eval_ocr.py
```

Output:

- `backend/eval/results/ocr_results.csv` — metrik per dokumen dan konfigurasi.
- `backend/eval/results/ocr_summary.csv` — rata-rata CER/WER, median waktu, dan jumlah error.
- `backend/eval/results/ocr_comparison.png` — grafik perbandingan.

CER dan WER dihitung dengan jarak Levenshtein terhadap teks referensi yang dibentuk dari ground truth JSON: metadata PO, vendor, item, subtotal, PPN, dan total.

## Hasil eksekusi aktual

Evaluasi Tesseract berhasil pada 60 PNG tanpa preprocessing dan 60 PNG dengan preprocessing:

| Engine | Preprocessing | Dokumen | Mean CER | Mean WER | Median waktu (ms) | Error |
|---|---:|---:|---:|---:|---:|---:|
| Tesseract | Tidak | 60 | 0.55533876 | 0.73839699 | 755.5 | 0 |
| Tesseract | Ya | 60 | 0.54039858 | 0.91575715 | 787.0 | 0 |

PaddleOCR berhasil diimplementasikan sebagai adapter, tetapi pada sandbox ini preflight subprocess berakhir dengan return code `-11` (SIGSEGV) dari runtime native PaddlePaddle setelah model dimuat. Karena itu, 120 baris PaddleOCR dicatat sebagai `unavailable` dengan CER/WER kosong; tidak ada angka yang diimputasi atau dibuat-buat.

Kesimpulan yang dapat dipertanggungjawabkan dari eksekusi ini: belum dapat ditetapkan engine yang lebih akurat secara lintas-engine karena PaddleOCR tidak menghasilkan prediksi yang valid pada runtime ini. Untuk Tesseract sendiri, preprocessing menurunkan CER dari `0.55533876` menjadi `0.54039858`, tetapi menaikkan WER dari `0.73839699` menjadi `0.91575715`; jadi preprocessing pada konfigurasi ini membantu kesalahan karakter rata-rata, namun merugikan segmentasi/kesalahan kata. Perbandingan PaddleOCR yang fair perlu dijalankan pada environment CPU yang kompatibel dengan PaddlePaddle.
