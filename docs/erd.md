# ERD Sistem Ekstraksi Informasi Purchase Order (LLM & OCR)

```mermaid
erDiagram
    USERS {
        uuid id PK
        varchar nama
        varchar email UK
        varchar password_hash
        varchar role
        timestamptz created_at
    }
    VENDORS {
        uuid id PK
        varchar nama
        varchar alamat
        varchar email
        varchar telepon
        timestamptz created_at
    }
    PURCHASE_ORDERS {
        uuid id PK
        varchar no_po UK
        date tanggal_po
        uuid vendor_id FK
        numeric subtotal
        numeric ppn
        numeric total
        varchar termin_pembayaran
        date tanggal_pengiriman
        varchar status
        varchar file_path
        text raw_ocr_text
        jsonb extraction_json
        timestamptz created_at
    }
    PO_ITEMS {
        uuid id PK
        uuid po_id FK
        varchar nama_barang
        numeric qty
        varchar satuan
        numeric harga_satuan
        numeric subtotal
    }
    EXTRACTION_LOGS {
        uuid id PK
        uuid po_id FK
        integer waktu_ocr_ms
        integer waktu_llm_ms
        varchar model
        text error
        timestamptz created_at
    }
    VENDORS ||--o{ PURCHASE_ORDERS : menerbitkan
    PURCHASE_ORDERS ||--o{ PO_ITEMS : memiliki
    PURCHASE_ORDERS ||--o{ EXTRACTION_LOGS : dicatat
```

## Catatan desain

- `vendors` dipisah agar satu vendor dapat direferensikan banyak PO dan data vendor konsisten.
- `purchase_orders` menyimpan field hasil ekstraksi yang sudah dinormalisasi, sekaligus `raw_ocr_text` dan `extraction_json` untuk audit, eksperimen prompt, dan perbandingan hasil LLM.
- `po_items` dibuat child table karena satu PO memiliki banyak baris barang; `subtotal` item memungkinkan validasi aritmetika.
- `extraction_logs` menyimpan metrik latensi OCR/LLM, model yang digunakan, dan error tanpa menimpa riwayat percobaan.
- `users` disiapkan untuk autentikasi dan pelacakan peran pada iterasi berikutnya. Relasi ke PO dapat ditambahkan saat kebutuhan audit pengguna ditetapkan.
