# Dataset PO Sintetis v2

Dataset berisi 200 pasangan `PO-2026-XXXX.pdf`, `PO-2026-XXXX.png`, dan `PO-2026-XXXX.json`. Seluruh data sintetis berbahasa Indonesia. Lima layout digunakan berulang dengan variasi vendor, item, nilai, font, garis tabel, PPN, dan noise OCR.

Dokumen `PO-2026-0001` sampai `PO-2026-0060` merupakan dataset awal yang digunakan pada evaluasi baseline. Dokumen `PO-2026-0061` sampai `PO-2026-0200` adalah perluasan Dataset v2. Hasil evaluasi yang sudah tersedia di repository tetap diberi label baseline 60 dokumen sampai evaluasi ulang 200 dokumen selesai.

- Layout 1: header kiri, tabel bergaris, PPN.
- Layout 2: header kanan, tabel tanpa garis, tanpa PPN.
- Layout 3: header terpusat, font serif, PPN.
- Layout 4: header banner, garis tipis, PPN.
- Layout 5: header dua kolom, font monospace, tanpa PPN.

Noise diterapkan pada sebagian dokumen: blur ringan, rotasi ±1.5 derajat, dan kontras rendah. Metadata noise tersimpan di ground truth.
