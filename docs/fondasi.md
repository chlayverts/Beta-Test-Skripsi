# Catatan Fondasi Tahap 1

Arsitektur awal menggunakan alur **upload → OCR → LLM extraction → review → approval**. Nilai status PO dibatasi pada `uploaded`, `extracted`, `reviewed`, dan `approved`.

Metode pengembangan prototyping didukung dengan pemisahan frontend/backend: kontrak API dapat berubah cepat tanpa mencampur logika UI dengan akses database. Dataset sintetis memakai lima layout dasar dan noise terkontrol sehingga pipeline OCR dapat diuji berulang pada kondisi yang terdokumentasi.

Untuk penelitian, simpan versi model (`model`) dan payload mentah (`raw_ocr_text`, `extraction_json`) agar hasil dapat direproduksi dan dibandingkan antar konfigurasi.
