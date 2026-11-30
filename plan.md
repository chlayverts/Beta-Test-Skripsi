# Rencana Tahap 4 — Prototype Iteratif

## Design Read

- artifact: aplikasi administrasi purchase order B2B
- audience: staf pengadaan dan admin
- visual-language: information architecture yang tenang, editorial, dan berorientasi data
- mode: extension dari fondasi dashboard Tahap 1
- visual-variance: 3/10
- motion-intensity: 2/10
- information-density: 8/10
- asset-dependence: 1/10
- brand-fidelity: 2/10

## Design decisions

- Warna: ink navy untuk navigasi dan struktur, off-white sebagai kanvas, teal untuk success, amber untuk warning, merah hanya untuk destructive/error.
- Tipografi: system sans untuk keterbacaan B2B; ukuran berbasis 8px dan heading dengan kontras jelas.
- Layout: sidebar tetap di desktop, top bar ringkas, konten berbasis panel; halaman review menggunakan split pane dokumen/form.
- Interaction: state loading/error/empty terlihat, focus ring selalu tersedia, drag-and-drop memiliki tombol pilih file sebagai alternatif keyboard.
- Accessibility: bahasa halaman Indonesia, label form eksplisit, aria-live untuk status proses, tombol native, target interaksi minimal 44px.

## Implementasi

1. Backend auth JWT dan role admin/staf pengadaan.
2. Endpoint upload→OCR→LLM→persist, list/detail/review/approve/delete, dashboard, CSV, dan vendor CRUD.
3. Seed data demo dengan akun admin dan staf pengadaan.
4. Frontend route Login, Dashboard, Upload, Review, Daftar PO, Vendor.
5. Screenshot lima halaman utama untuk dokumentasi.
