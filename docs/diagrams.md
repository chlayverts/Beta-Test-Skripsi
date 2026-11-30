# Diagram Sistem Tahap 5

## Use case diagram

```mermaid
flowchart LR
  Admin([Admin])
  Staf([Staf Pengadaan])
  Sistem((Procure))
  Admin -->|login| Sistem
  Staf -->|login| Sistem
  Admin -->|kelola vendor| Sistem
  Staf -->|kelola vendor| Sistem
  Staf -->|upload PO| Sistem
  Staf -->|review hasil ekstraksi| Sistem
  Staf -->|approve PO| Sistem
  Admin -->|hapus PO/vendor| Sistem
  Sistem -->|tampilkan dashboard, daftar, CSV| Admin
  Sistem -->|tampilkan dashboard, daftar, CSV| Staf
```

## Activity diagram alur ekstraksi

```mermaid
flowchart TD
  A([Mulai]) --> B[Login dan validasi role]
  B --> C[Upload file PO]
  C --> D{File valid dan tidak kosong?}
  D -- Tidak --> E[Tampilkan error validasi]
  E --> Z([Selesai])
  D -- Ya --> F[Simpan file asli]
  F --> G{PDF memiliki teks digital?}
  G -- Ya --> H[Ekstrak teks dengan PyMuPDF]
  G -- Tidak --> I[Preprocessing OpenCV]
  I --> J[OCR Tesseract/PaddleOCR]
  H --> K[Kirim raw OCR ke LLM]
  J --> K
  K --> L{JSON valid dan sesuai schema?}
  L -- Tidak --> M[Retry maksimal 2 kali]
  M --> L
  L -- Ya --> N[Validasi aturan bisnis]
  N --> O[Simpan PO, item, log, warning]
  O --> P[Status extracted]
  P --> Q[Reviewer edit dan simpan]
  Q --> R[Status reviewed]
  R --> S{Approve?}
  S -- Ya --> T[Status approved]
  S -- Tidak --> Z
  T --> Z
```

## Sequence diagram upload sampai approve

```mermaid
sequenceDiagram
  actor Staf as Staf Pengadaan
  participant UI as Next.js
  participant API as FastAPI
  participant OCR as OCR Pipeline
  participant LLM as LLM Provider
  participant DB as PostgreSQL
  Staf->>UI: Pilih dan upload dokumen
  UI->>API: POST /api/purchase-orders/upload
  API->>API: Validasi JWT dan role
  API->>OCR: recognize_document(file)
  OCR-->>API: raw_text + elapsed_ms
  API->>LLM: structured extraction(raw_text)
  LLM-->>API: JSON PO
  API->>API: Pydantic + business-rule validation
  API->>DB: Simpan vendor, PO, item, log, warning
  DB-->>API: PO status extracted
  API-->>UI: Detail PO
  Staf->>UI: Edit field dan klik Simpan
  UI->>API: PATCH /api/purchase-orders/{id}
  API->>DB: Update hasil review
  DB-->>API: status reviewed
  Staf->>UI: Klik Approve
  UI->>API: POST /api/purchase-orders/{id}/approve
  API->>DB: Transisi status approved
  DB-->>API: PO approved
  API-->>UI: Detail PO terbaru
```

## Arsitektur sistem

```mermaid
flowchart TB
  Browser[Browser pengguna\nNext.js + Tailwind]
  API[FastAPI REST API\nJWT + RBAC + Pydantic]
  OCR[OCR module\nPyMuPDF + OpenCV + Tesseract/PaddleOCR]
  EXT[Extraction module\nPrompt + OpenAI-compatible LLM\nPydantic + business validator]
  DB[(PostgreSQL\nusers, vendors, purchase_orders,\npo_items, extraction_logs)]
  STORE[(Local/object storage\nfile PO asli)]
  Browser -->|HTTPS JSON/multipart| API
  API --> OCR
  API --> EXT
  API --> DB
  API --> STORE
  OCR --> EXT
  EXT --> DB
```
