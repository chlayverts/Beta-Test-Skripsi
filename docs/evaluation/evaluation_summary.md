# Ringkasan Evaluasi untuk Bab 4

## OCR

| engine    | preprocessing   |   Dokumen |   CER rata-rata |   WER rata-rata |   Median waktu (ms) |   Error |
|:----------|:----------------|----------:|----------------:|----------------:|--------------------:|--------:|
| paddleocr | False           |        60 |      nan        |      nan        |               nan   |      60 |
| paddleocr | True            |        60 |      nan        |      nan        |               nan   |      60 |
| tesseract | False           |        60 |        0.555339 |        0.738397 |               755.5 |       0 |
| tesseract | True            |        60 |        0.540399 |        0.915757 |               787   |       0 |

Catatan: baris PaddleOCR memiliki 60 error dan metrik kosong; runtime PaddlePaddle mengalami SIGSEGV pada sandbox sehingga tidak ada angka yang diimputasi.

## Ekstraksi

| Metode               |   Macro-F1 |   Exact match rate |   Rata-rata waktu (ms) |   Error |
|:---------------------|-----------:|-------------------:|-----------------------:|--------:|
| LLM few shot         |   0.945    |           0.4      |                4022    |       0 |
| LLM indonesian rules |   0.928333 |           0.35     |                4157.05 |       0 |
| LLM zero shot        |   0.945    |           0.416667 |                3991.3  |       0 |
| Regex                |   0.602493 |           0        |                 781.5  |       0 |

Macro-F1 dihitung sebagai rata-rata F1 seluruh field pada CSV detail. Exact match rate dan waktu proses diambil dari summary aktual per metode/prompt.
