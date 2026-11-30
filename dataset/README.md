# Dataset PO Sintetis

Dataset berisi 60 pasangan `po_XXXX.pdf`, `po_XXXX.png`, dan `po_XXXX.json`. Seluruh data sintetis berbahasa Indonesia. Lima layout digunakan berulang dengan variasi vendor, item, nilai, font, garis tabel, PPN, dan noise OCR.

- Layout 1: header kiri, tabel bergaris, PPN.
- Layout 2: header kanan, tabel tanpa garis, tanpa PPN.
- Layout 3: header terpusat, font serif, PPN.
- Layout 4: header banner, garis tipis, PPN.
- Layout 5: header dua kolom, font monospace, tanpa PPN.

Noise diterapkan pada sebagian dokumen: blur ringan, rotasi ±1.5 derajat, dan kontras rendah. Metadata noise tersimpan di ground truth.
