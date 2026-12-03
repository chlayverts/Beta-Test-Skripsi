# Sistem Ekstraksi Informasi Purchase Order (LLM & OCR)

![Status](https://img.shields.io/badge/status-prototype%20ready%20for%20demo-success)
![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-REST%20API-009688?logo=fastapi&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-16-000000?logo=nextdotjs&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-database-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)

![Frontend Build](https://img.shields.io/badge/frontend%20build-passing-success)
![Black Box](https://img.shields.io/badge/black--box-9%2F9%20PASS-success)
![Contract Test](https://img.shields.io/badge/contract%20test-4%20PASS%20%7C%201%20BLOCKED-yellow)

Prototype aplikasi administrasi pengadaan berbasis web untuk mengekstraksi informasi **Purchase Order (PO)** menggunakan **Optical Character Recognition (OCR)** dan **Large Language Model (LLM)**.

Project ini merupakan implementasi skripsi:

> **Implementasi Large Language Model dan Optical Character Recognition untuk Ekstraksi Informasi Purchase Order pada Sistem Administrasi Pengadaan Berbasis Web**

Metode pengembangan yang digunakan adalah **Prototyping**. Repository ini mencakup aplikasi, dataset sintetis, evaluasi OCR dan ekstraksi, pengujian, serta dokumentasi Bab 4 dan Bab 5.

> **Status:** prototype fungsional dan siap didemonstrasikan. Project belum diklaim sebagai sistem production-ready.

## 🚀 Fitur utama

- Autentikasi JWT dengan role **admin** dan **staf pengadaan**.
- Dashboard jumlah PO berdasarkan status, nilai PO bulan berjalan, dan PO terbaru.
- Upload PO PDF/PNG dengan pipeline OCR → ekstraksi LLM → validasi aturan bisnis.
- Dukungan ekstraksi PDF digital menggunakan PyMuPDF dan OCR gambar menggunakan Tesseract/PaddleOCR adapter.
- Review hasil ekstraksi dengan form yang dapat diedit.
- Highlight warning validator, termasuk pemeriksaan subtotal item dan total PO.
- Workflow status `uploaded` → `extracted` → `reviewed` → `approved`.
- Daftar PO dengan filter status, vendor, dan rentang tanggal.
- Ekspor data PO ke CSV.
- Master data vendor: tambah, ubah, dan hapus sesuai role.
- Dataset v2 berisi 200 PO sintetis dalam format PDF/PNG dengan ground truth JSON.
- Dokumentasi evaluasi, black-box testing, diagram Mermaid, dan naskah demo.

## 🧰 Teknologi

| Komponen | Teknologi |
|---|---|
| Backend | Python 3.13, FastAPI, SQLAlchemy 2, Alembic, Pydantic |
| Frontend | Node.js 22, Next.js 16, React 19.2, TypeScript, Tailwind CSS |
| Database | PostgreSQL |
| OCR | PyMuPDF, OpenCV, Tesseract, PaddleOCR adapter |
| Ekstraksi | OpenAI-compatible provider dengan structured JSON output |
| Auth | JWT dan PBKDF2 password hashing |
| Testing | Pytest dan Playwright |
| Deployment lokal | Docker Compose |

## Arsitektur singkat

```text
Pengguna
   │
   ▼
Next.js + Tailwind
   │ REST API + JWT
   ▼
FastAPI
   ├── OCR: PyMuPDF / Tesseract / PaddleOCR adapter
   ├── Ekstraksi: LLM provider + Pydantic schema
   ├── Validator aturan bisnis
   └── Workflow review dan approval
          │
          ├── PostgreSQL
          └── Storage file upload
```

## 📁 Struktur repository

```text
.
├── backend/                 # FastAPI, OCR, ekstraksi, migration, test
├── frontend/                # Next.js App Router dan halaman aplikasi
├── dataset/                 # 200 PO sintetis, PDF/PNG, dan ground truth
├── docs/                    # evaluasi, diagram, bab skripsi, screenshot
├── storage/                 # file upload lokal; diabaikan oleh Git
├── docker-compose.yml       # PostgreSQL, backend, dan frontend untuk development
├── docker-compose.prod.yml  # Compose deployment tanpa source mount/hot reload
├── .env.example             # template konfigurasi lokal
└── README.md
```

## Persyaratan

Untuk menjalankan melalui Docker:

- Docker Engine dan Docker Compose.

Untuk menjalankan secara lokal:

- Python 3.13.
- Node.js 22 dan npm.
- PostgreSQL.
- Tesseract OCR dengan bahasa `ind` dan `eng`.
- API key provider LLM yang kompatibel dengan API OpenAI, jika ingin menguji upload nyata.

## ⚙️ Menjalankan dengan Docker

1. Salin konfigurasi contoh dan isi secret lokal:

   ```bash
   cp .env.example .env
   ```

2. Atur minimal `JWT_SECRET`. Isi `LLM_API_KEY`, `LLM_BASE_URL`, dan `LLM_MODEL` jika pipeline LLM akan digunakan.

3. Jalankan seluruh service:

   ```bash
   docker compose up --build
   ```

4. Jika migration belum dijalankan otomatis, jalankan:

   ```bash
   docker compose exec backend alembic upgrade head
   ```

5. Isi data demo:

   ```bash
   docker compose exec backend python scripts/seed_demo.py
   ```

Alamat service:

- Frontend: <http://localhost:3000>
- Backend API: <http://localhost:8000>
- Swagger UI: <http://localhost:8000/docs>
- PostgreSQL: `localhost:5432`

Konfigurasi database default pada Docker menggunakan database `po_extraction`, user `po_user`, dan password `po_password`. Gunakan nilai berbeda untuk deployment nyata.

### Environment variable

Template lengkap tersedia pada [`.env.example`](.env.example). Untuk Docker Compose, file `.env` dibaca dari root repository. Jangan commit `.env` karena dapat berisi secret.

| Variable | Wajib | Fungsi dan contoh |
|---|---|---|
| `POSTGRES_DB` | Docker | Nama database PostgreSQL, default `po_extraction` |
| `POSTGRES_USER` | Docker | User PostgreSQL, default `po_user` |
| `POSTGRES_PASSWORD` | Docker | Password PostgreSQL lokal, default `po_password`; ganti untuk deployment nyata |
| `DATABASE_URL` | Lokal/backend | URL koneksi SQLAlchemy, misalnya `postgresql+psycopg://po_user:po_password@localhost:5432/po_extraction` |
| `NEXT_PUBLIC_API_URL` | Frontend | URL backend yang dipanggil browser, default `http://localhost:8000` |
| `BACKEND_PORT` | Opsional | Port host untuk backend pada Compose production, default `8000` |
| `FRONTEND_PORT` | Opsional | Port host untuk frontend pada Compose production, default `3000` |
| `JWT_SECRET` | Ya untuk deployment | Secret penandatangan JWT; gunakan nilai panjang dan acak |
| `UPLOAD_DIR` | Opsional | Direktori penyimpanan file upload, default `./storage/uploads` saat lokal |
| `CORS_ORIGINS` | Opsional | Daftar origin frontend dipisahkan koma, misalnya `http://localhost:3000` |
| `LLM_PROVIDER` | LLM | Provider extractor, saat ini `openai_compatible` atau `openai` |
| `LLM_MODEL` | LLM | Nama model provider, default `gpt-6-luna` |
| `LLM_API_KEY` | LLM | API key provider untuk upload/ekstraksi nyata |
| `LLM_BASE_URL` | LLM | Base URL provider OpenAI-compatible; kosong jika memakai default client |
| `LLM_TIMEOUT_SECONDS` | LLM | Timeout request LLM dalam detik, default `120` |
| `OPENAI_API_KEY` | Fallback opsional | API key fallback jika `LLM_API_KEY` kosong |
| `OPENAI_API_BASE` | Fallback opsional | Base URL fallback jika `LLM_BASE_URL` kosong |
| `PADDLEOCR_ENABLE_MKLDNN` | Opsional | `false` secara default untuk stabilitas CPU; gunakan `true` hanya saat benchmark oneDNN |
| `TEST_DATABASE_URL` | Testing | URL database khusus integration test PostgreSQL; disediakan oleh `docker-compose.test.yml` |

Prioritas konfigurasi LLM adalah `LLM_API_KEY` di atas `OPENAI_API_KEY`, dan `LLM_BASE_URL` di atas `OPENAI_API_BASE`. Jika seluruh API key kosong, aplikasi tetap dapat berjalan untuk login, dashboard demo, dan fitur yang tidak memanggil provider LLM, tetapi upload nyata yang membutuhkan ekstraksi LLM akan gagal dengan pesan konfigurasi.

Untuk deployment produksi, jangan gunakan password PostgreSQL atau JWT secret default. Batasi `CORS_ORIGINS` ke domain frontend yang benar-benar digunakan dan gunakan object storage durable untuk `UPLOAD_DIR`.

### Deployment dengan Docker Compose production

File `docker-compose.yml` ditujukan untuk development dan masih menggunakan bind mount serta hot reload. Untuk deployment, gunakan `docker-compose.prod.yml`. Compose production membangun frontend Next.js, menjalankan backend tanpa `--reload`, tidak memasang source code repository ke container, menjalankan migration saat backend start, serta menggunakan healthcheck dan volume persisten.

1. Salin template environment dan isi nilai production:

   ```bash
   cp .env.example .env
   ```

2. Ubah minimal nilai berikut di `.env`:

   ```env
   POSTGRES_PASSWORD=password-database-kuat
   JWT_SECRET=secret-jwt-acak-yang-panjang
   CORS_ORIGINS=http://localhost:3000
   NEXT_PUBLIC_API_URL=http://localhost:8000
   ```

   Untuk domain publik, ganti `CORS_ORIGINS` dan `NEXT_PUBLIC_API_URL` dengan URL yang dapat diakses browser pengguna. Jangan commit `.env`.

3. Validasi konfigurasi sebelum start:

   ```bash
   docker compose --env-file .env -f docker-compose.prod.yml config
   ```

4. Build dan jalankan service di background:

   ```bash
   docker compose --env-file .env -f docker-compose.prod.yml up -d --build
   ```

5. Periksa status dan healthcheck:

   ```bash
   docker compose --env-file .env -f docker-compose.prod.yml ps
   docker compose --env-file .env -f docker-compose.prod.yml logs -f backend
   ```

   Deployment dianggap siap jika `db`, `backend`, dan `frontend` berstatus `Up` serta healthcheck backend/frontend menunjukkan `healthy`.

6. Isi seed demo hanya jika diperlukan:

   ```bash
   docker compose --env-file .env -f docker-compose.prod.yml exec backend python scripts/seed_demo.py
   ```

   Untuk menghentikan service tanpa menghapus data:

   ```bash
   docker compose --env-file .env -f docker-compose.prod.yml down
   ```

   Jangan menggunakan `down -v` kecuali memang ingin menghapus database dan file upload yang tersimpan pada volume Docker.

#### Deployment otomatis di Windows

Script [`scripts/deploy-docker.ps1`](scripts/deploy-docker.ps1) mengotomatisasi pemeriksaan Docker, validasi `.env`, validasi Compose, build image, startup service, penantian healthcheck, dan opsi seed demo. Tetap diperlukan satu kali pengisian secret pada `.env`; script sengaja berhenti jika masih menggunakan nilai contoh.

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\deploy-docker.ps1
```

Untuk sekaligus mengisi data demo:

```powershell
.\scripts\deploy-docker.ps1 -SeedDemo
```

Untuk build ulang tanpa cache:

```powershell
.\scripts\deploy-docker.ps1 -NoCache
```

## Menjalankan di Windows PowerShell

Panduan ini ditujukan untuk Windows 10/11 dengan Docker Desktop yang sudah terpasang dan sedang berjalan.

1. Buka **PowerShell** dan masuk ke folder project:

   ```powershell
   cd C:\lokasi\po-extraction-llm-ocr
   ```

2. Buat file environment dari template:

   ```powershell
   Copy-Item .env.example .env
   ```

3. Buka `.env` menggunakan Notepad, lalu ubah minimal nilai secret:

   ```powershell
   notepad .env
   ```

   ```env
   JWT_SECRET=ganti-dengan-secret-panjang-untuk-demo
   ```

   Jika ingin mencoba upload dengan provider LLM, isi juga `LLM_API_KEY`, `LLM_BASE_URL`, dan `LLM_MODEL`. Jangan commit file `.env` ke GitHub.

4. Build dan jalankan service:

   ```powershell
   docker compose up --build
   ```

   Biarkan terminal ini tetap terbuka. Buka PowerShell kedua untuk perintah berikutnya.

5. Jalankan migration dan seed data demo:

   ```powershell
   docker compose exec backend alembic upgrade head
   docker compose exec backend python scripts/seed_demo.py
   ```

6. Buka alamat berikut di Chrome atau browser lain:

   - Frontend: <http://localhost:3000>
   - Backend API: <http://localhost:8000>
   - Swagger UI: <http://localhost:8000/docs>

7. Login menggunakan akun demo yang tersedia pada bagian [Akun demo](#akun-demo).

Perintah PowerShell yang berguna:

```powershell
# Melihat log seluruh service
docker compose logs -f

# Melihat log backend saja
docker compose logs -f backend

# Menghentikan container tanpa menghapus data PostgreSQL
docker compose down

# Menjalankan ulang setelah perubahan Dockerfile atau dependency
docker compose up --build
```

Perintah berikut menghapus volume database dan seluruh data PostgreSQL lokal, sehingga gunakan hanya jika ingin reset data demo:

```powershell
docker compose down -v
```

Jika muncul pesan bahwa Docker daemon tidak tersedia, buka Docker Desktop dan tunggu statusnya menjadi **Running**, kemudian ulangi `docker compose up --build`. Jika port `3000` atau `8000` sedang digunakan, hentikan aplikasi yang memakai port tersebut atau sesuaikan port pada konfigurasi Docker Compose.

## Menjalankan di macOS atau MacBook

Panduan ini berlaku untuk MacBook Intel maupun Apple Silicon seperti M1, M2, M3, dan M4. Pastikan Docker Desktop for Mac sudah terpasang dan sedang berjalan. Pada Apple Silicon, gunakan versi Docker Desktop yang sesuai dengan arsitektur Mac dan aktifkan opsi **Rosetta** jika Docker Desktop memintanya untuk kompatibilitas image tertentu.

1. Buka **Terminal** dan masuk ke folder project:

   ```bash
   cd ~/po-extraction-llm-ocr
   ```

2. Jika Docker Desktop belum berjalan, buka melalui Terminal atau menu Applications:

   ```bash
   open -a Docker
   ```

   Tunggu sampai Docker Desktop menyatakan bahwa engine sudah berjalan.

3. Buat file environment dari template:

   ```bash
   cp .env.example .env
   nano .env
   ```

   Isi minimal secret berikut, lalu simpan dengan `Ctrl+O`, tekan `Enter`, dan keluar dengan `Ctrl+X`:

   ```env
   JWT_SECRET=ganti-dengan-secret-panjang-untuk-demo
   ```

   Jika ingin mencoba upload dengan provider LLM, isi juga `LLM_API_KEY`, `LLM_BASE_URL`, dan `LLM_MODEL`. File `.env` tidak boleh diunggah ke GitHub.

4. Build dan jalankan service:

   ```bash
   docker compose up --build
   ```

   Biarkan Terminal ini tetap terbuka. Buka Terminal kedua untuk migration dan seed.

5. Jalankan migration dan seed data demo:

   ```bash
   docker compose exec backend alembic upgrade head
   docker compose exec backend python scripts/seed_demo.py
   ```

6. Buka alamat berikut di Safari, Chrome, atau browser lain:

   - Frontend: <http://localhost:3000>
   - Backend API: <http://localhost:8000>
   - Swagger UI: <http://localhost:8000/docs>

Perintah macOS yang berguna:

```bash
# Melihat log seluruh service
docker compose logs -f

# Melihat log backend saja
docker compose logs -f backend

# Menghentikan container tanpa menghapus data PostgreSQL
docker compose down

# Menjalankan ulang setelah perubahan Dockerfile atau dependency
docker compose up --build
```

Untuk reset seluruh data PostgreSQL lokal, gunakan perintah berikut dengan hati-hati:

```bash
docker compose down -v
```

Jika muncul pesan `Cannot connect to the Docker daemon`, buka Docker Desktop dan tunggu engine siap. Jika MacBook menggunakan Apple Silicon dan ada masalah saat build image, periksa arsitektur dengan `uname -m`, pastikan Docker Desktop sudah diperbarui, lalu coba ulangi build. Konflik port `3000` atau `8000` dapat diselesaikan dengan menghentikan aplikasi yang sedang memakai port tersebut.

## Menjalankan secara lokal

### Backend

```bash
cd backend
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
python scripts/seed_demo.py
uvicorn app.main:app --reload --port 8000
```

### Frontend

Pada terminal lain:

```bash
cd frontend
npm install
npm run dev
```

Frontend membaca `NEXT_PUBLIC_API_URL` dan secara default menggunakan `http://localhost:8000`. Jika backend belum aktif, beberapa alur UI dapat didemokan melalui mode demo lokal.

## Akun demo

Akun berikut digunakan untuk demonstrasi lokal setelah seed dijalankan:

| Role | Email | Password | Hak akses |
|---|---|---|---|
| Admin | `admin@po.local` | `admin123` | Seluruh operasi, termasuk penghapusan |
| Staf pengadaan | `staf@po.local` | `staf123` | Upload, review, approve, dan vendor |

Ganti password dan `JWT_SECRET` sebelum deployment. Jangan menyimpan `.env` atau API key ke Git.

## Endpoint utama

| Method | Endpoint | Keterangan |
|---|---|---|
| `POST` | `/api/auth/login` | Login dan memperoleh JWT |
| `GET` | `/api/auth/me` | Pengguna aktif |
| `GET` | `/api/dashboard/summary` | Ringkasan dashboard |
| `POST` | `/api/purchase-orders/upload` | Upload dan proses PO |
| `GET` | `/api/purchase-orders` | Daftar dan filter PO |
| `GET` | `/api/purchase-orders/{id}` | Detail PO |
| `PATCH` | `/api/purchase-orders/{id}` | Simpan hasil review |
| `POST` | `/api/purchase-orders/{id}/approve` | Approve PO |
| `DELETE` | `/api/purchase-orders/{id}` | Hapus PO, khusus admin |
| `GET` | `/api/purchase-orders/export.csv` | Ekspor CSV |
| `GET/POST` | `/api/vendors` | Daftar atau tambah vendor |
| `PATCH/DELETE` | `/api/vendors/{id}` | Ubah atau hapus vendor |

Dokumentasi interaktif seluruh endpoint tersedia melalui Swagger UI pada `/docs`.

## 📊 Hasil evaluasi utama

Angka berikut berasal dari eksekusi baseline 60 dokumen dan tidak diestimasi. Dataset v2 sekarang berisi 200 dokumen; evaluasi ulang penuh terhadap 200 dokumen belum diklaim selesai.

| Eksperimen | Hasil |
|---|---:|
| Tesseract tanpa preprocessing — CER | `0,55533876` |
| Tesseract dengan preprocessing — CER | `0,54039858` |
| Regex/rule-based — macro-F1 | `0,602493` |
| LLM zero-shot — macro-F1 | `0,945000` |
| LLM few-shot — macro-F1 | `0,945000` |
| LLM aturan Bahasa Indonesia — macro-F1 | `0,928333` |
| Exact match terbaik | `25/60` dokumen |
| Black-box frontend | `9/9 PASS` |
| Backend contract test | `4 PASS`, `1 BLOCKED` |

PaddleOCR belum memiliki metrik valid karena runtime PaddlePaddle mengalami SIGSEGV pada environment pengujian. PostgreSQL integration test dan provider LLM end-to-end juga berstatus **BLOCKED** ketika dependency staging tidak tersedia. Skor SUS belum dicantumkan karena belum ada respons responden.

## 🧪 Menjalankan pengujian

### Frontend build

```bash
cd frontend
npm run build
```

### Backend compile dan contract test

```bash
cd backend
python3 -m compileall -q app scripts
pip install -r requirements-dev.txt
pytest -q tests/test_api_integration.py -rs
```

Integration test PostgreSQL memerlukan environment staging dan `TEST_DATABASE_URL`. Status PASS dan BLOCKED harus dilaporkan terpisah; ketiadaan database bukan hasil PASS.

### Automated testing penuh dengan Docker

File [`docker-compose.test.yml`](docker-compose.test.yml) menyediakan environment test terisolasi yang terdiri dari PostgreSQL sementara, backend test, frontend test, dan container Playwright Chromium. Database memakai `tmpfs`, sehingga data test otomatis hilang ketika container dihentikan.

#### Uji coba cepat

Pastikan Docker Desktop sudah berjalan, lalu buka PowerShell di Windows atau Terminal di macOS/Linux pada root repository. Jalankan satu perintah berikut:

```bash
docker compose -f docker-compose.test.yml up --build --exit-code-from e2e-tests e2e-tests
```

Perintah tersebut menjalankan seluruh rangkaian automated test tanpa perlu menjalankan service utama secara manual. Tunggu sampai proses selesai. Testing dianggap berhasil apabila command berakhir dengan **exit code `0`** dan terminal menampilkan:

```text
BLACKBOX 9/9 PASS
```

Jika test gagal, periksa baris error pada terminal. Untuk melihat status atau log service dari terminal lain, gunakan:

```bash
docker compose -f docker-compose.test.yml ps
docker compose -f docker-compose.test.yml logs backend-tests
docker compose -f docker-compose.test.yml logs e2e-tests
```

Setelah testing selesai, bersihkan container, network, dan database sementara:

```bash
docker compose -f docker-compose.test.yml down --volumes --remove-orphans
```

Laporan black-box yang dihasilkan berada pada:

- [`docs/testing/blackbox_results.json`](docs/testing/blackbox_results.json)
- [`docs/testing/blackbox_results.md`](docs/testing/blackbox_results.md)

Perintah tersebut akan menjalankan urutan berikut:

1. Menyalakan PostgreSQL test dan menunggu healthcheck.
2. Menjalankan migration, Python compile check, dan backend Pytest.
3. Menyalakan Next.js frontend test.
4. Menunggu halaman login siap.
5. Menginstal Playwright di container test dan menjalankan 9 skenario black-box menggunakan Chromium.
6. Menulis hasil black-box ke `docs/testing/blackbox_results.json` dan `docs/testing/blackbox_results.md`.

Pada Windows PowerShell, command-nya sama:

```powershell
docker compose -f docker-compose.test.yml up --build --exit-code-from e2e-tests e2e-tests
```

Testing dianggap berhasil jika command berakhir dengan exit code `0`, backend test tidak gagal, dan output black-box menunjukkan `BLACKBOX 9/9 PASS`. Untuk membersihkan container dan network test:

```bash
docker compose -f docker-compose.test.yml down --volumes --remove-orphans
```

Compose test ini menjalankan seluruh test yang sudah tersedia di repository. Test database yang ada saat ini masih berupa guard yang memastikan `TEST_DATABASE_URL` tersedia, sedangkan pengujian persistence upload dan provider LLM nyata tetap memerlukan test case integrasi tambahan serta API key provider. Karena itu hasil tersebut tidak boleh ditulis sebagai bukti bahwa pipeline LLM end-to-end telah lulus.

### Membuat ulang dataset

```bash
cd dataset
python3 generate_dataset.py
```

Hasil evaluasi tersimpan di:

- `backend/eval/results/`
- `backend/eval/extraction_results/`
- `docs/evaluation/`

## Troubleshooting Docker

Gunakan urutan berikut jika project atau automated test mengalami error.

### 1. Docker daemon tidak tersedia

Pastikan Docker Desktop sudah berjalan, lalu periksa:

```bash
docker info
docker compose version
```

Pada macOS, Docker Desktop dapat dibuka dengan `open -a Docker`. Pada Windows, buka Docker Desktop dari Start Menu dan tunggu statusnya menjadi **Running**.

### 2. Periksa konfigurasi dan status container

```bash
docker compose config
docker compose ps
docker compose logs --tail=100 backend
docker compose logs --tail=100 db
docker compose logs --tail=100 frontend
```

Untuk stack testing:

```bash
docker compose -f docker-compose.test.yml ps
docker compose -f docker-compose.test.yml logs --tail=100 backend-tests
docker compose -f docker-compose.test.yml logs --tail=100 e2e-tests
```

### 3. Port sudah digunakan

Project menggunakan port `3000` untuk frontend, `8000` untuk backend, dan `5432` untuk PostgreSQL. Hentikan aplikasi lain yang memakai port tersebut, atau ubah pemetaan port pada Compose. Di Windows, periksa dengan `netstat -ano | findstr :3000`; di macOS/Linux, gunakan `lsof -i :3000`.

### 4. Database atau migration gagal

Periksa log database, lalu jalankan migration dan seed ulang:

```bash
docker compose logs db
docker compose exec backend alembic upgrade head
docker compose exec backend python scripts/seed_demo.py
```

Jika database demo boleh dihapus dan dibuat ulang:

```bash
docker compose down --volumes --remove-orphans
docker compose up --build -d
docker compose exec backend alembic upgrade head
docker compose exec backend python scripts/seed_demo.py
```

Perintah `down --volumes` bersifat destruktif terhadap data PostgreSQL lokal.

### 5. Frontend atau Playwright gagal

Pastikan frontend sudah selesai startup, kemudian lihat log service. Untuk automated test, ulangi dari environment bersih:

```bash
docker compose -f docker-compose.test.yml down --volumes --remove-orphans
docker compose -f docker-compose.test.yml up --build --exit-code-from e2e-tests e2e-tests
```

Test dianggap berhasil jika exit code adalah `0` dan output menampilkan `BLACKBOX 9/9 PASS`. Jika MacBook Apple Silicon mengalami masalah arsitektur image, perbarui Docker Desktop dan periksa arsitektur dengan `uname -m`; jangan menambahkan `platform: linux/amd64` kecuali diminta oleh error yang muncul.

### 6. Informasi saat meminta bantuan

Kirim output `docker version`, `docker compose version`, `docker compose ps`, dan log yang relevan. Jangan membagikan isi `.env`, API key, password database, atau JWT secret.

## 📚 Dokumentasi skripsi

- [Bab 4 — Hasil dan Pembahasan](docs/bab4_hasil_dan_pembahasan.md) · [PDF](docs/bab4_hasil_dan_pembahasan.pdf)
- [Bab 5 — Kesimpulan dan Saran](docs/bab5_kesimpulan_dan_saran.md) · [PDF](docs/bab5_kesimpulan_dan_saran.pdf)
- [Black-box testing](docs/black_box_testing.md)
- [Ringkasan hasil testing](docs/testing/blackbox_results.md)
- [Evaluasi OCR dan ekstraksi](docs/evaluation/)
- [Diagram sistem Mermaid](docs/diagrams.md)
- [ERD](docs/erd.md)
- [Keterbatasan sistem](docs/limitations.md)
- [Kuesioner SUS Bahasa Indonesia](docs/sus_questionnaire.md)
- [Script penghitung SUS](docs/sus_score.py)
- [Checklist finalisasi](docs/finalisasi_skripsi.md)
- [Status release Tahap 9](docs/tahap9_final_release.md)
- [Naskah demo sidang](docs/demo_script.md)
- [Screenshot prototype](docs/screenshots/)

## Keamanan dan batasan

- `.env`, secret, file upload lokal, dependency, cache, dan output build diabaikan melalui [`.gitignore`](.gitignore).
- File upload lokal disimpan pada storage lokal untuk kebutuhan prototype. Deployment produksi sebaiknya menggunakan object storage durable.
- Provider LLM harus dipasang melalui environment variable dan tidak boleh ditulis langsung di source code.
- Hasil ekstraksi harus tetap melalui review manusia karena exact match belum mencapai 100%.
- Repository ini dibuat untuk kebutuhan akademik dan demonstrasi prototype, bukan sebagai konfigurasi production tanpa hardening tambahan.

## Lisensi

Belum ada lisensi open-source yang ditetapkan. Repository ini digunakan untuk project skripsi dan demonstrasi akademik.
