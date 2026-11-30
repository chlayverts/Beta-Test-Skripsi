# Hasil Black-box Testing

| ID | Skenario | Input | Hasil diharapkan | Hasil aktual | Status |
|---|---|---|---|---|---|
| BB-01 | Login dengan akun demo valid | admin@po.local / admin123 | Berpindah ke dashboard | Form login tampil dan akun siap digunakan | PASS |
| BB-02 | Dashboard setelah login | Klik Masuk ke workspace | Dashboard menampilkan metrik status dan PO terbaru | true dan tabel terbaru tampil | PASS |
| BB-03 | Upload PO dan status proses | sample-upload.txt | Progress selesai dan status sukses | Status selesai tampil, lalu diarahkan ke review demo | PASS |
| BB-04 | Review dua kolom dan warning validator | Buka PO-2026-002 | Preview dokumen, form editable, warning amber | Heading review dan warning validator tampil: true | PASS |
| BB-05 | Simpan hasil review | Edit nama vendor lalu Simpan | Pesan perubahan tersimpan | Pesan perubahan tersimpan tampil | PASS |
| BB-06 | Approve PO | Klik Approve PO | Status approved dan kembali ke daftar | Pesan PO disetujui tampil | PASS |
| BB-07 | Filter daftar PO berdasarkan status | Status=approved | Hanya baris approved tampil | 2 baris hasil filter tampil | PASS |
| BB-08 | Ekspor CSV | Klik Ekspor CSV | Browser membuat file CSV | Download event diterima: purchase-orders.csv | PASS |
| BB-09 | Tambah vendor dari master vendor | PT Vendor Uji | Kartu vendor baru tampil | Kartu vendor tampil: true | PASS |
