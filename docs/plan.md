# PERSONAL ASSET & FINANCIAL MANAGEMENT
## Master Development Blueprint

**Project Type:** Personal Financial & Asset Management Platform  
**Backend:** Python 3.12+ / FastAPI  
**Frontend:** React + Vite + TypeScript  
**Database:** MySQL 8+ / InnoDB  
**ORM:** SQLAlchemy 2.x  
**Migration:** Alembic  
**Package Manager:** uv  
**Architecture:** Modular Layered Architecture  
**Security:** Argon2id + AES-256-GCM + Opaque Session  
**API Convention:** POST-only  
**Development Approach:** Database-first, modular, test-driven

---

# 1. PROJECT OVERVIEW

## 1.1 Project Description

Aplikasi ini merupakan sistem manajemen aset dan keuangan pribadi yang memungkinkan pengguna mengelola seluruh kepemilikan aset dalam satu platform.

Sistem harus dapat mencatat, menyimpan, menghitung, dan menampilkan informasi seperti:

- Emas fisik.
- Saham.
- Tabungan.
- Aset lainnya.
- Riwayat pembelian dan penjualan.
- Harga pasar dan riwayat harga.
- Keuntungan dan kerugian.
- Target keuangan.
- Dokumentasi aset berupa foto.
- Bukti transaksi berupa foto struk atau nota.

Setiap pengguna memiliki data yang terisolasi dan hanya dapat mengakses aset miliknya sendiri.

## 1.2 Financial Data Encryption Requirement

**Seluruh data yang merepresentasikan nilai uang wajib dienkripsi sebelum disimpan ke database.**

Contohnya:

- Harga pembelian.
- Harga penjualan.
- Harga pasar.
- Harga emas.
- Harga saham.
- Saldo tabungan.
- Nilai aset.
- Target tabungan.
- Jumlah transaksi.
- Biaya transaksi.
- Pajak.
- Keuntungan dan kerugian.
- Modal saham.
- Nilai portofolio.
- Nilai valuasi.

Database tidak boleh menyimpan nominal uang tersebut sebagai angka biasa.

Contoh konsep penyimpanan:

| Data | Nilai sebenarnya | Nilai dalam database |
|---|---:|---|
| Harga beli emas | 1.500.000 | Ciphertext |
| Harga jual emas | 1.650.000 | Ciphertext |
| Saldo tabungan | 25.000.000 | Ciphertext |
| Harga saham | 5.000 | Ciphertext |
| Target tabungan | 50.000.000 | Ciphertext |

Nilai ciphertext akan berbeda karena proses enkripsi menggunakan nonce acak.

**Catatan:** Ciphertext tidak boleh dapat digunakan langsung untuk operasi matematika. Backend wajib mendekripsi data sebelum melakukan kalkulasi.

---

# 2. TECHNOLOGY STACK

## 2.1 Backend

| Technology | Purpose |
|---|---|
| Python 3.12+ | Programming language |
| FastAPI | REST API framework |
| SQLAlchemy 2.x | ORM |
| Alembic | Database migration |
| MySQL 8+ | Database |
| PyMySQL | MySQL driver |
| Pydantic v2 | Validation |
| uv | Dependency management |
| Argon2id | Password hashing |
| cryptography | AES-256-GCM encryption |
| pytest | Testing |
| HTTPX | API testing |
| Pillow | Image validation and processing |

## 2.2 Frontend

| Technology | Purpose |
|---|---|
| React | UI framework |
| Vite | Build tool |
| TypeScript | Type safety |
| TanStack Router | Routing |
| TanStack Query | Server state |
| Axios / Fetch | API communication |
| Tailwind CSS | Styling |
| React Hook Form | Form handling |
| Zod | Validation |
| PWA | Progressive Web App |

## 2.3 Infrastructure

- MySQL 8+.
- HTTPS.
- Environment-based configuration.
- Private encryption key management.
- Database backup.
- Application logging.
- Scheduled background tasks.

---

# 3. PROJECT ARCHITECTURE

## 3.1 Repository Structure

```text
personal-asset-management/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   │
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── database.py
│   │   │   ├── security.py
│   │   │   ├── encryption.py
│   │   ├── dependencies.py
│   │   ├── exceptions.py
│   │   └── logging.py
│   │
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── repositories/
│   │   ├── services/
│   │   ├── routes/
│   │   ├── integrations/
│   │   ├── tasks/
│   │   └── common/
│   │
│   ├── migrations/
│   ├── tests/
│   ├── scripts/
│   ├── pyproject.toml
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   ├── features/
│   │   ├── hooks/
│   │   ├── layouts/
│   │   ├── pages/
│   │   ├── routes/
│   │   ├── stores/
│   │   ├── types/
│   │   └── utils/
│   │
│   ├── public/
│   ├── package.json
│   └── vite.config.ts
│
├── docs/
│
└── README.md
```

## 3.2 Backend Layer Responsibilities

### Routes

Menangani HTTP request, authentication dependency, validation, dan response.

### Schemas

Menangani request dan response validation menggunakan Pydantic.

### Services

Menangani business logic, kalkulasi keuangan, enkripsi, dekripsi, dan transaksi database.

### Repositories

Menangani operasi database menggunakan SQLAlchemy.

### Models

Merepresentasikan struktur tabel database.

### Integrations

Menghubungkan aplikasi dengan sumber harga eksternal.

### Tasks

Menjalankan scheduled jobs seperti sinkronisasi harga.

---

# 4. DATABASE DESIGN

Database harus dirancang terlebih dahulu sebelum implementasi business logic.

Gunakan:

- MySQL 8+.
- InnoDB.
- `BIGINT UNSIGNED` untuk primary key.
- Foreign key.
- Index pada kolom pencarian.
- `DATETIME(6)` untuk timestamp.
- UTC sebagai standar penyimpanan waktu.
- `DECIMAL` hanya untuk data numerik non-uang yang memang memerlukan presisi desimal, misalnya berat emas atau kuantitas saham.
- `VARBINARY` untuk seluruh nilai uang terenkripsi.

## 4.1 Database Encryption Standard

### Encryption Algorithm

Gunakan:

**AES-256-GCM**

AES-256-GCM menyediakan:

- Confidentiality.
- Integrity.
- Authentication tag.
- Deteksi apabila ciphertext dimodifikasi.
- Random nonce untuk setiap proses enkripsi.

Jangan menggunakan AES-ECB atau enkripsi tanpa authentication tag.

### Data Encryption Flow

```text
User Input
    |
    v
Backend Validation
    |
    v
Convert Decimal to Canonical String
    |
    v
AES-256-GCM Encryption
    |
    v
Ciphertext
    |
    v
MySQL VARBINARY Column
```

Ketika data dibaca:

```text
MySQL Ciphertext
    |
    v
Backend Repository
    |
    v
AES-256-GCM Decryption
    |
    v
Decimal Value
    |
    v
Business Calculation
    |
    v
API Response
```

### Contoh

Nilai input:

```text
1500000.00
```

Backend melakukan:

1. Validasi nominal.
2. Konversi menjadi string Decimal yang konsisten.
3. Generate nonce acak.
4. Enkripsi dengan AES-256-GCM.
5. Simpan hasil enkripsi ke database.

Database menyimpan byte ciphertext, bukan angka `1500000.00`.

Ketika data diperlukan, backend melakukan dekripsi dan mengembalikan nilai aslinya.

### Encryption Storage Format

Gunakan format envelope internal yang memiliki:

```text
version
key_id
nonce
ciphertext
authentication_tag
```

Format dapat disimpan sebagai satu binary payload pada kolom `VARBINARY`.

Contoh konsep:

```text
[VERSION][KEY_ID][NONCE][CIPHERTEXT][AUTH_TAG]
```

Panjang payload disesuaikan dengan ukuran nominal dan format envelope.

Jangan menyimpan encryption key di dalam tabel database.

### Key Management

Encryption key harus:

- Berukuran 256-bit.
- Disimpan di environment secret atau secret manager.
- Tidak pernah disimpan sebagai plaintext di database.
- Tidak pernah dikirim ke frontend.
- Tidak ditulis ke log.
- Tidak dimasukkan ke Git repository.
- Memiliki mekanisme key rotation.
- Memiliki backup yang aman.

Untuk production, prioritaskan KMS atau secret manager.

Contoh konfigurasi:

```env
APP_ENCRYPTION_KEY=your-secure-32-byte-key
APP_ENCRYPTION_KEY_ID=key_v1
```

Nilai di atas hanya placeholder. Jangan menggunakan key contoh untuk production.

### Additional Authenticated Data (AAD)

Saat melakukan enkripsi, gunakan AAD untuk mengikat ciphertext dengan konteks datanya.

Contoh AAD:

```text
table_name:asset_transactions
record_id:1001
column_name:amount
user_id:20
```

Tujuannya agar ciphertext tidak dapat dipindahkan begitu saja ke kolom atau record lain tanpa terdeteksi.

### Important Database Limitation

Kolom yang terenkripsi tidak bisa langsung digunakan untuk:

- SQL SUM.
- SQL AVG.
- SQL ORDER BY berdasarkan nilai uang.
- SQL WHERE berdasarkan rentang harga.
- Perbandingan harga secara numerik.

Semua kalkulasi uang harus dilakukan setelah dekripsi di backend.

Untuk MVP, kalkulasi dilakukan di service layer menggunakan Python `Decimal`.

Jangan membuat kolom nominal plaintext sebagai cache atau duplikat.

---

# 5. DATABASE TABLE SCHEMA

## 5.1 users

Menyimpan informasi pengguna.

| Column | Type | Description |
|---|---|---|
| id | BIGINT UNSIGNED PK | User ID |
| name | VARCHAR(150) | Nama |
| email | VARCHAR(191) UNIQUE | Email |
| password_hash | VARCHAR(255) | Argon2id hash |
| status | VARCHAR(30) | Status akun |
| created_at | DATETIME(6) | Created |
| updated_at | DATETIME(6) | Updated |

Password tidak boleh disimpan dalam bentuk plaintext.

## 5.2 user_sessions

Menyimpan sesi login.

| Column | Type | Description |
|---|---|---|
| id | BIGINT UNSIGNED PK | Session ID |
| user_id | BIGINT UNSIGNED FK | User |
| token_hash | CHAR(64) UNIQUE | SHA256 session token |
| expires_at | DATETIME(6) | Expiration |
| revoked_at | DATETIME(6) NULL | Revocation |
| created_at | DATETIME(6) | Created |

Session token asli hanya diberikan kepada client melalui secure cookie.

## 5.3 asset_categories

Kategori umum aset.

| Column | Type |
|---|---|
| id | BIGINT UNSIGNED PK |
| name | VARCHAR(100) |
| slug | VARCHAR(100) UNIQUE |
| description | TEXT NULL |
| created_at | DATETIME(6) |

Contoh:

- Precious Metals.
- Stocks.
- Cash.
- Savings.
- Other Assets.

## 5.4 asset_types

Jenis aset.

| Column | Type |
|---|---|
| id | BIGINT UNSIGNED PK |
| category_id | BIGINT UNSIGNED FK |
| name | VARCHAR(100) |
| slug | VARCHAR(100) UNIQUE |
| description | TEXT NULL |
| created_at | DATETIME(6) |

Contoh:

- Gold Bar.
- Gold Jewelry.
- Antam Gold.
- Stock.
- Bank Deposit.

## 5.5 asset_units

Satuan aset.

| Column | Type |
|---|---|
| id | BIGINT UNSIGNED PK |
| name | VARCHAR(50) |
| symbol | VARCHAR(20) |
| precision | TINYINT UNSIGNED |
| created_at | DATETIME(6) |

Contoh:

- Gram.
- Kilogram.
- Lot.
- Unit.
- Piece.

## 5.6 assets

Menyimpan data utama aset pengguna.

| Column | Type | Description |
|---|---|---|
| id | BIGINT UNSIGNED PK | Asset ID |
| user_id | BIGINT UNSIGNED FK | Owner |
| category_id | BIGINT UNSIGNED FK | Category |
| asset_type_id | BIGINT UNSIGNED FK | Type |
| unit_id | BIGINT UNSIGNED FK NULL | Unit |
| name | VARCHAR(150) | Asset name |
| description | TEXT NULL | Description |
| quantity | DECIMAL(24,8) | Quantity |
| currency | CHAR(3) | Currency code |
| status | VARCHAR(30) | Status |
| created_at | DATETIME(6) | Created |
| updated_at | DATETIME(6) | Updated |

Tidak menyimpan nominal uang plaintext pada tabel ini.

## 5.7 asset_transactions

Mencatat pembelian, penjualan, dan perubahan kepemilikan aset.

| Column | Type | Description |
|---|---|---|
| id | BIGINT UNSIGNED PK | Transaction ID |
| user_id | BIGINT UNSIGNED FK | Owner |
| asset_id | BIGINT UNSIGNED FK | Asset |
| transaction_type | VARCHAR(30) | BUY, SELL, ADJUSTMENT |
| quantity | DECIMAL(24,8) | Quantity |
| amount_encrypted | VARBINARY(512) | Encrypted total amount |
| unit_price_encrypted | VARBINARY(512) NULL | Encrypted unit price |
| fee_encrypted | VARBINARY(512) NULL | Encrypted fee |
| tax_encrypted | VARBINARY(512) NULL | Encrypted tax |
| currency | CHAR(3) | Currency |
| transaction_date | DATETIME(6) | Transaction date |
| notes | TEXT NULL | Notes |
| created_at | DATETIME(6) | Created |
| updated_at | DATETIME(6) | Updated |

**Semua kolom dengan suffix `_encrypted` wajib dienkripsi.**

`quantity` bukan nominal uang sehingga dapat tetap disimpan sebagai DECIMAL biasa.

## 5.8 asset_prices

Menyimpan riwayat harga aset.

| Column | Type | Description |
|---|---|---|
| id | BIGINT UNSIGNED PK | Price ID |
| asset_type_id | BIGINT UNSIGNED FK | Asset type |
| source_id | BIGINT UNSIGNED FK NULL | Price source |
| price_type | VARCHAR(30) | MARKET, BUY, SELL, BUYBACK |
| price_encrypted | VARBINARY(512) | Encrypted price |
| currency | CHAR(3) | Currency |
| recorded_at | DATETIME(6) | Price timestamp |
| created_at | DATETIME(6) | Created |

Harga pasar juga wajib terenkripsi.

Tidak boleh ada harga plaintext sebagai fallback.

## 5.9 price_sources

Menyimpan sumber harga eksternal.

| Column | Type |
|---|---|
| id | BIGINT UNSIGNED PK |
| name | VARCHAR(150) |
| provider_code | VARCHAR(100) UNIQUE |
| base_url | VARCHAR(500) NULL |
| status | VARCHAR(30) |
| created_at | DATETIME(6) |
| updated_at | DATETIME(6) |

API credentials provider harus disimpan di secret manager atau environment, bukan di tabel ini dalam plaintext.

## 5.10 savings_goals

Menyimpan target keuangan.

| Column | Type | Description |
|---|---|---|
| id | BIGINT UNSIGNED PK | Goal ID |
| user_id | BIGINT UNSIGNED FK | Owner |
| name | VARCHAR(150) | Goal name |
| description | TEXT NULL | Description |
| target_amount_encrypted | VARBINARY(512) | Encrypted target |
| currency | CHAR(3) | Currency |
| target_date | DATE NULL | Target date |
| status | VARCHAR(30) | Status |
| created_at | DATETIME(6) | Created |
| updated_at | DATETIME(6) | Updated |

## 5.11 savings_transactions

Mencatat setoran dan penarikan tabungan.

| Column | Type | Description |
|---|---|---|
| id | BIGINT UNSIGNED PK | Transaction ID |
| user_id | BIGINT UNSIGNED FK | Owner |
| goal_id | BIGINT UNSIGNED FK NULL | Goal |
| transaction_type | VARCHAR(30) | DEPOSIT, WITHDRAW |
| amount_encrypted | VARBINARY(512) | Encrypted amount |
| currency | CHAR(3) | Currency |
| transaction_date | DATETIME(6) | Transaction date |
| notes | TEXT NULL | Notes |
| created_at | DATETIME(6) | Created |

## 5.12 stock_instruments

Master instrumen saham.

| Column | Type |
|---|---|
| id | BIGINT UNSIGNED PK |
| symbol | VARCHAR(30) UNIQUE |
| company_name | VARCHAR(200) |
| exchange | VARCHAR(50) |
| currency | CHAR(3) |
| status | VARCHAR(30) |
| created_at | DATETIME(6) |
| updated_at | DATETIME(6) |

## 5.13 stock_lots

Menyimpan lot pembelian saham.

| Column | Type | Description |
|---|---|---|
| id | BIGINT UNSIGNED PK | Lot ID |
| user_id | BIGINT UNSIGNED FK | Owner |
| asset_id | BIGINT UNSIGNED FK | Asset |
| instrument_id | BIGINT UNSIGNED FK | Instrument |
| quantity | DECIMAL(24,8) | Quantity |
| remaining_quantity | DECIMAL(24,8) | Remaining |
| cost_per_unit_encrypted | VARBINARY(512) | Encrypted cost |
| total_cost_encrypted | VARBINARY(512) | Encrypted total cost |
| currency | CHAR(3) | Currency |
| purchased_at | DATETIME(6) | Purchase date |
| created_at | DATETIME(6) | Created |

Modal saham tidak boleh disimpan dalam plaintext.

## 5.14 asset_attachments

Menyimpan foto aset dan bukti transaksi.

Contoh penggunaan:

- Foto emas.
- Foto emas batangan.
- Foto perhiasan.
- Foto sertifikat emas.
- Foto nota pembelian.
- Foto struk penjualan.

| Column | Type | Description |
|---|---|---|
| id | BIGINT UNSIGNED PK | Attachment ID |
| user_id | BIGINT UNSIGNED FK | Owner |
| asset_id | BIGINT UNSIGNED FK | Related asset |
| asset_transaction_id | BIGINT UNSIGNED FK NULL | Related transaction |
| attachment_type | VARCHAR(40) | Attachment type |
| file_name | VARCHAR(255) | Original filename |
| mime_type | VARCHAR(100) | MIME type |
| file_size | BIGINT UNSIGNED | File size |
| file_sha256 | CHAR(64) | File integrity hash |
| image_base64 | LONGTEXT | Base64 file content |
| created_at | DATETIME(6) | Created |
| updated_at | DATETIME(6) | Updated |

Contoh `attachment_type`:

```text
ASSET_PHOTO
PURCHASE_RECEIPT
SELL_RECEIPT
CERTIFICATE
OTHER
```

File Base64 disimpan untuk memenuhi kebutuhan dokumentasi di dalam sistem.

Ketentuan:

- Data attachment bersifat private.
- Setiap attachment harus terhubung dengan aset milik pengguna.
- Bukti transaksi dapat terhubung ke transaksi terkait.
- Backend wajib memverifikasi ownership.
- Base64 tidak boleh dikirim dalam response list.
- Base64 hanya dikirim ketika detail atau preview diminta.
- Batasi ukuran file.
- Validasi MIME type berdasarkan isi file, bukan hanya nama atau request header.
- Tolak SVG dan format aktif lainnya.
- Untuk gambar, validasi dan proses ulang file sebelum penyimpanan.
- Jangan mencatat isi Base64 dalam log.

**Catatan keamanan:** Base64 bukan enkripsi. Karena file dapat berisi informasi pribadi, untuk production sebaiknya isi file juga dienkripsi menggunakan authenticated encryption sebelum dikonversi ke Base64. Kolom tetap dapat bernama `image_base64`, tetapi isinya adalah representasi Base64 dari encrypted binary payload, bukan gambar mentah.

## 5.15 asset_valuations

Menyimpan snapshot valuasi aset.

| Column | Type | Description |
|---|---|---|
| id | BIGINT UNSIGNED PK | Valuation ID |
| user_id | BIGINT UNSIGNED FK | Owner |
| asset_id | BIGINT UNSIGNED FK | Asset |
| quantity | DECIMAL(24,8) | Quantity |
| market_price_encrypted | VARBINARY(512) | Encrypted market price |
| total_value_encrypted | VARBINARY(512) | Encrypted total value |
| currency | CHAR(3) | Currency |
| valuation_date | DATETIME(6) | Valuation date |
| created_at | DATETIME(6) | Created |

Snapshot historis juga harus dienkripsi.

## 5.16 asset_transaction_idempotency

Mencegah transaksi tercatat lebih dari satu kali akibat retry request.

| Column | Type |
|---|---|
| id | BIGINT UNSIGNED PK |
| user_id | BIGINT UNSIGNED FK |
| idempotency_key | VARCHAR(100) |
| request_hash | CHAR(64) |
| created_at | DATETIME(6) |

Unique constraint:

```text
UNIQUE(user_id, idempotency_key)
```

## 5.17 Database Indexes

Minimal index:

```text
users.email

user_sessions.token_hash
user_sessions.user_id
user_sessions.expires_at

assets.user_id
assets.category_id
assets.asset_type_id

asset_transactions.user_id
asset_transactions.asset_id
asset_transactions.transaction_date

asset_prices.asset_type_id
asset_prices.recorded_at
asset_prices.price_type

savings_goals.user_id
savings_transactions.user_id
savings_transactions.goal_id

stock_lots.user_id
stock_lots.asset_id
stock_lots.instrument_id

asset_attachments.user_id
asset_attachments.asset_id
asset_attachments.asset_transaction_id
asset_attachments.attachment_type
```

Jangan membuat index berdasarkan nominal ciphertext untuk kebutuhan pencarian angka.

---

# 6. FINANCIAL ENCRYPTION IMPLEMENTATION

## 6.1 Centralized Encryption Service

Semua proses enkripsi dan dekripsi harus melewati satu modul terpusat.

Lokasi:

```text
backend/app/core/encryption.py
```

Tanggung jawab:

- Generate nonce.
- Encrypt Decimal.
- Decrypt Decimal.
- Validate ciphertext.
- Handle authentication tag errors.
- Support key version.
- Support key rotation.
- Bind AAD.
- Reject corrupted ciphertext.

Jangan membuat implementasi AES secara terpisah di setiap service.

## 6.2 Decimal Handling

Gunakan Python `Decimal`, bukan `float`.

Contoh:

```python
from decimal import Decimal

amount = Decimal("1500000.00")
```

Sebelum enkripsi, ubah nominal menjadi canonical string.

Contoh:

```text
1500000.00
```

Jangan menggunakan:

```python
float(amount)
```

karena dapat menimbulkan masalah presisi.

## 6.3 Encryption Rules

1. Semua nominal uang dienkripsi sebelum masuk repository.
2. Repository menyimpan ciphertext.
3. Ketika membaca nominal, service melakukan dekripsi.
4. Semua kalkulasi menggunakan Decimal.
5. Hasil API dikembalikan sebagai string decimal.
6. Jangan pernah mengembalikan ciphertext untuk ditampilkan sebagai harga.
7. Jangan mencatat nominal plaintext dalam application logs.
8. Jangan menyimpan plaintext dalam kolom tambahan.
9. Jangan menyimpan key di MySQL.
10. Jangan mengirim key ke frontend.

## 6.4 Key Rotation

Sistem harus mendukung beberapa versi encryption key.

Contoh:

```text
key_v1
key_v2
key_v3
```

Setiap ciphertext menyimpan informasi key ID pada envelope.

Ketika membaca:

1. Backend membaca key ID.
2. Backend memilih key yang sesuai.
3. Backend melakukan dekripsi.
4. Jika diperlukan, backend mengenkripsi ulang dengan key terbaru.
5. Update ciphertext dalam transaksi database.

Jangan menghapus key lama sebelum semua data yang menggunakannya berhasil dire-encrypt.

## 6.5 Encryption Failure Handling

Jika dekripsi gagal:

- Jangan mengembalikan nilai default.
- Jangan mengembalikan angka nol.
- Jangan menampilkan ciphertext sebagai nominal.
- Jangan mengabaikan authentication tag error.
- Catat error secara aman tanpa memasukkan data sensitif.
- Kembalikan error internal yang sesuai kepada client.

---

# 7. ASSET IMAGE AND RECEIPT MANAGEMENT

## 7.1 Upload Requirements

Pengguna dapat mengunggah beberapa dokumentasi untuk setiap aset.

Contoh:

```text
Gold Asset
├── Foto Emas 1
├── Foto Emas 2
├── Foto Sertifikat
└── Bukti Pembelian
    ├── Nota 1
    └── Nota 2
```

Satu aset dapat memiliki beberapa foto dan bukti transaksi.

## 7.2 Upload Format

Untuk MVP:

- JPEG.
- PNG.
- WEBP.

Ukuran maksimum awal:

```text
5 MB per file
```

Batas ini harus configurable.

## 7.3 Base64 Upload Flow

```text
Frontend File Input
        |
        v
Read File
        |
        v
Convert to Base64
        |
        v
POST API
        |
        v
Backend Validation
        |
        v
Decode Base64
        |
        v
Validate Actual File Format
        |
        v
Encrypt File Payload
        |
        v
Encode Encrypted Payload as Base64
        |
        v
Store in MySQL
```

Untuk menampilkan:

```text
Database Base64 Payload
        |
        v
Backend Decode Base64
        |
        v
Decrypt File Payload
        |
        v
Return Image Base64
        |
        v
Frontend Preview
```

## 7.4 Attachment Security

- Semua attachment wajib memiliki user ownership.
- Tidak ada public image URL.
- User tidak boleh membaca attachment user lain.
- Validasi ukuran sebelum decode.
- Validasi signature file.
- Gunakan image processing untuk file gambar.
- Hapus metadata EXIF yang tidak dibutuhkan.
- Hindari menyimpan file berbahaya.
- Jangan mencatat Base64 di log.
- Batasi ukuran request body.
- Terapkan rate limiting pada upload dan preview.

## 7.5 Attachment API

```text
POST /api/assets/attachments/upload
POST /api/assets/attachments/list
POST /api/assets/attachments/detail
POST /api/assets/attachments/delete
```

Contoh request upload:

```json
{
  "asset_id": 1001,
  "asset_transaction_id": 2001,
  "attachment_type": "PURCHASE_RECEIPT",
  "file_name": "nota-emas.jpg",
  "mime_type": "image/jpeg",
  "image_base64": "BASE64_CONTENT"
}
```

Contoh response list:

```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "asset_id": 1001,
      "attachment_type": "PURCHASE_RECEIPT",
      "file_name": "nota-emas.jpg",
      "mime_type": "image/jpeg",
      "file_size": 204800
    }
  ]
}
```

Response list tidak boleh mengembalikan seluruh Base64.

---

# 8. AUTHENTICATION AND AUTHORIZATION

## 8.1 Password

Gunakan Argon2id.

Password tidak boleh disimpan dengan enkripsi reversible.

## 8.2 Session

Gunakan opaque random session token.

Flow:

1. Generate random token.
2. Hash token dengan SHA-256.
3. Simpan hash ke database.
4. Kirim token asli melalui secure cookie.
5. Setiap request melakukan validasi session.

Cookie:

```text
HttpOnly
Secure
SameSite
```

Gunakan CSRF protection apabila autentikasi menggunakan cookie.

## 8.3 Authorization

Semua data harus dibatasi berdasarkan `user_id`.

Setiap operasi harus memastikan:

```text
resource.user_id == authenticated_user.id
```

Pengecekan dilakukan di backend service/repository, bukan hanya frontend.

---

# 9. API CONVENTION

Semua endpoint menggunakan POST, termasuk endpoint pembacaan data.

## 9.1 Response Format

Success:

```json
{
  "success": true,
  "message": "Request successful",
  "data": {}
}
```

Error:

```json
{
  "success": false,
  "message": "Request failed",
  "errors": []
}
```

## 9.2 Authentication

```text
POST /api/auth/register
POST /api/auth/login
POST /api/auth/logout
POST /api/auth/me
```

## 9.3 Assets

```text
POST /api/assets/list
POST /api/assets/detail
POST /api/assets/create
POST /api/assets/update
POST /api/assets/delete
```

## 9.4 Asset Transactions

```text
POST /api/assets/transactions/list
POST /api/assets/transactions/detail
POST /api/assets/transactions/create
POST /api/assets/transactions/update
POST /api/assets/transactions/delete
```

## 9.5 Prices

```text
POST /api/prices/current
POST /api/prices/history
POST /api/prices/synchronize
```

## 9.6 Savings

```text
POST /api/savings/goals/list
POST /api/savings/goals/create
POST /api/savings/goals/detail
POST /api/savings/transactions/list
POST /api/savings/transactions/create
```

## 9.7 Dashboard

```text
POST /api/dashboard/summary
POST /api/dashboard/portfolio
POST /api/dashboard/performance
```

Semua response nominal uang harus didekripsi terlebih dahulu di backend.

---

# 10. BUSINESS LOGIC

## 10.1 Gold Management

Informasi emas:

- Nama emas.
- Jenis emas.
- Berat.
- Satuan.
- Kadar.
- Tanggal pembelian.
- Harga pembelian.
- Harga beli kembali.
- Nilai pasar.
- Foto emas.
- Foto sertifikat.
- Foto nota pembelian.

Harga harus dienkripsi di database.

Perhitungan:

```text
Current Value = Weight × Current Price Per Gram

Profit/Loss = Current Value - Total Purchase Cost
```

Semua nominal didekripsi di backend sebelum perhitungan.

Bedakan:

- Harga jual toko.
- Harga beli kembali.
- Harga pasar indikatif.

Jangan mencampurkan ketiganya.

## 10.2 Stock Management

Fitur:

- Stock instruments.
- Stock lots.
- Buy transaction.
- Sell transaction.
- Remaining quantity.
- Average cost.
- FIFO cost basis.
- Realized profit/loss.
- Unrealized profit/loss.

Harga beli, harga pasar, biaya, pajak, dan nilai keuntungan wajib dienkripsi.

Gunakan Decimal untuk seluruh perhitungan.

## 10.3 Savings Management

Fitur:

- Target tabungan.
- Setoran.
- Penarikan.
- Saldo.
- Progress.
- Target date.

Contoh:

```text
Progress = Current Savings / Target Savings × 100
```

Nominal target dan transaksi harus didekripsi sebelum perhitungan.

## 10.4 Portfolio Valuation

Sistem menghitung:

- Total asset value.
- Total purchase cost.
- Total unrealized profit/loss.
- Total realized profit/loss.
- Asset allocation.
- Historical performance.

Semua nilai uang diambil dari ciphertext dan didekripsi oleh service.

Jangan menggunakan SQL aggregation pada ciphertext.

---

# 11. PRICE PROVIDER ARCHITECTURE

Buat adapter agar provider harga dapat diganti tanpa mengubah business logic.

Contoh:

```text
integrations/
├── prices/
│   ├── base.py
│   ├── gold_provider.py
│   ├── stock_provider.py
│   └── currency_provider.py
```

Setiap provider mengembalikan nilai dalam Decimal.

Kemudian service melakukan enkripsi sebelum penyimpanan.

```text
External Provider
       |
       v
Normalize Price
       |
       v
Decimal
       |
       v
Encrypt
       |
       v
asset_prices
```

Jangan menyimpan response harga eksternal mentah apabila mengandung nominal uang plaintext.

---

# 12. FRONTEND REQUIREMENTS

## 12.1 Dashboard

Menampilkan:

- Total nilai aset.
- Total modal.
- Total keuntungan dan kerugian.
- Distribusi aset.
- Performa portofolio.
- Riwayat transaksi.

Semua nilai ditampilkan setelah backend melakukan dekripsi.

## 12.2 Asset Detail

Menampilkan:

- Informasi aset.
- Jumlah kepemilikan.
- Harga pembelian.
- Nilai saat ini.
- Profit/loss.
- Riwayat transaksi.
- Galeri foto aset.
- Bukti pembelian.

## 12.3 Gold Detail

Menampilkan:

- Foto emas.
- Foto nota.
- Berat.
- Kadar.
- Harga beli.
- Harga buyback.
- Estimasi nilai.
- Keuntungan/kerugian.

## 12.4 Frontend Security

Frontend tidak pernah menerima encryption key.

Frontend menerima nominal yang telah didekripsi oleh backend melalui HTTPS.

Jangan melakukan dekripsi finansial menggunakan key yang ditanam di JavaScript.

---

# 13. DATABASE TRANSACTION AND DATA INTEGRITY

Gunakan database transaction untuk operasi yang mengubah beberapa tabel sekaligus.

Contoh pembelian emas:

1. Validasi user.
2. Validasi asset.
3. Validasi nominal.
4. Enkripsi nominal.
5. Insert asset transaction.
6. Insert attachment apabila ada.
7. Commit.

Jika salah satu langkah gagal, rollback seluruh transaksi.

Gunakan row locking untuk operasi yang berpengaruh pada kuantitas kepemilikan.

Gunakan idempotency key untuk mencegah duplikasi transaksi akibat request retry.

---

# 14. SECURITY REQUIREMENTS

## 14.1 Application Security

- Password menggunakan Argon2id.
- Session token disimpan sebagai hash.
- Financial data menggunakan AES-256-GCM.
- Key disimpan terpisah dari database.
- Semua request menggunakan HTTPS.
- Validasi seluruh input.
- Terapkan user-level authorization.
- Hindari SQL injection melalui SQLAlchemy.
- Terapkan rate limiting.
- Jangan log data sensitif.

## 14.2 Financial Data Protection

Data yang harus dienkripsi:

```text
asset_transactions.amount
asset_transactions.unit_price
asset_transactions.fee
asset_transactions.tax

asset_prices.price

savings_goals.target_amount

savings_transactions.amount

stock_lots.cost_per_unit
stock_lots.total_cost

asset_valuations.market_price
asset_valuations.total_value
```

Setiap kolom nominal baru yang ditambahkan ke sistem wajib mengikuti standar enkripsi yang sama.

## 14.3 Backup

Backup database berisi ciphertext, tetapi tetap harus dilindungi.

Backup encryption key harus dilakukan terpisah dan dengan kontrol akses yang ketat.

Jika database backup tersedia tetapi key hilang, data keuangan terenkripsi tidak dapat dipulihkan.

Karena itu, pemulihan key merupakan bagian penting dari disaster recovery.

---

# 15. TESTING REQUIREMENTS

## 15.1 Unit Tests

- Decimal conversion.
- Encryption.
- Decryption.
- Invalid ciphertext.
- Invalid authentication tag.
- Key rotation.
- AAD validation.
- Profit/loss calculation.
- FIFO calculation.
- Attachment validation.

## 15.2 Integration Tests

- Database migration.
- User registration.
- Login.
- Session validation.
- Asset CRUD.
- Transaction CRUD.
- Financial encryption.
- Financial decryption.
- Attachment upload.
- Attachment preview.
- User ownership isolation.

## 15.3 Critical Encryption Tests

Wajib memastikan:

1. Nilai plaintext tidak tersimpan di kolom uang.
2. Dua enkripsi nilai sama menghasilkan ciphertext berbeda karena nonce acak.
3. Ciphertext dapat didekripsi menjadi nilai awal.
4. Ciphertext yang dimodifikasi gagal didekripsi.
5. Key yang salah menyebabkan dekripsi gagal.
6. Key lama masih dapat membaca data selama masa rotasi.
7. Semua nominal API sesuai dengan data yang didekripsi.
8. Tidak ada nominal plaintext yang tersimpan di kolom alternatif.

## 15.4 Attachment Tests

- Upload file valid.
- Upload file terlalu besar.
- Upload Base64 tidak valid.
- Upload MIME palsu.
- User tidak bisa mengakses file user lain.
- Preview berhasil.
- File terenkripsi sebelum disimpan.
- Base64 tidak muncul pada response list.
- File rusak ditolak.

---

# 16. DEVELOPMENT ROADMAP

Implementasi dilakukan secara berurutan. Jangan langsung membuat semua fitur sekaligus.

## PHASE 0 — Repository Inspection

Tujuan:

Memeriksa kondisi repository dan environment.

Task:

- Inspect existing project.
- Inspect Python version.
- Inspect database.
- Inspect existing configuration.
- Inspect existing dependencies.
- Identify existing files.
- Jangan menghapus implementasi lama tanpa alasan.

Deliverable:

- Repository inspection report.
- Implementation plan.

## PHASE 1 — Backend Foundation

Task:

- Setup FastAPI.
- Setup uv.
- Setup SQLAlchemy.
- Setup MySQL connection.
- Setup configuration.
- Setup logging.
- Setup exception handling.
- Setup test environment.

Deliverable:

- Backend dapat dijalankan.
- Database connection berhasil.

## PHASE 2 — Database Schema and Migration

**Prioritas utama: seluruh struktur database dibuat terlebih dahulu.**

Urutan pembuatan tabel:

1. users.
2. user_sessions.
3. asset_categories.
4. asset_types.
5. asset_units.
6. price_sources.
7. stock_instruments.
8. assets.
9. asset_transactions.
10. asset_prices.
11. savings_goals.
12. savings_transactions.
13. stock_lots.
14. asset_attachments.
15. asset_valuations.
16. asset_transaction_idempotency.

Task:

- Buat SQLAlchemy models.
- Definisikan foreign keys.
- Definisikan indexes.
- Definisikan unique constraints.
- Gunakan `VARBINARY` untuk seluruh nominal uang terenkripsi.
- Gunakan `LONGTEXT` untuk Base64 attachment payload.
- Buat Alembic initial migration.
- Jalankan migration.
- Verifikasi struktur tabel.

Deliverable:

- Semua tabel berhasil dibuat.
- Migration berjalan.
- Relasi database valid.
- Tidak ada kolom uang plaintext.

## PHASE 3 — Security and Encryption Foundation

Task:

- Implementasi Argon2id.
- Implementasi opaque session.
- Implementasi AES-256-GCM.
- Implementasi encryption envelope.
- Implementasi key ID.
- Implementasi AAD.
- Implementasi Decimal serialization.
- Implementasi key rotation strategy.
- Implementasi encryption tests.

Deliverable:

- Semua fungsi enkripsi dan dekripsi teruji.
- Key tidak disimpan di database.
- Nominal dapat dienkripsi dan didekripsi dengan benar.

## PHASE 4 — Authentication

Task:

- Register.
- Login.
- Logout.
- Session validation.
- User authorization.
- Cookie security.
- CSRF protection.

Deliverable:

- Authentication berfungsi.
- Data antar-user terisolasi.

## PHASE 5 — Asset Management

Task:

- Asset categories.
- Asset types.
- Asset units.
- Asset CRUD.
- Asset transaction CRUD.
- Encrypt financial fields before persistence.
- Decrypt financial fields before response.

Deliverable:

- Pengguna dapat mengelola aset.
- Seluruh nominal aset dan transaksi terenkripsi.

## PHASE 6 — Asset Attachments

Task:

- Upload foto aset.
- Upload foto nota.
- Validasi Base64.
- Validasi file.
- Proses ulang gambar.
- Enkripsi file payload.
- Simpan Base64 encrypted payload.
- List attachment metadata.
- Preview attachment.
- Delete attachment.
- User ownership validation.

Deliverable:

- Foto emas dan nota pembelian tersimpan dengan aman.
- Attachment hanya bisa diakses pemiliknya.

## PHASE 7 — Gold and Market Price

Task:

- Gold asset management.
- Gold price provider.
- Buy price.
- Sell price.
- Buyback price.
- Price history.
- Price synchronization.
- Encrypt all market prices.

Deliverable:

- Data harga emas terenkripsi.
- Valuasi emas berfungsi.

## PHASE 8 — Savings Management

Task:

- Savings goals.
- Deposits.
- Withdrawals.
- Savings balance.
- Goal progress.
- Encrypt all financial values.

Deliverable:

- Tabungan dan target keuangan berfungsi.

## PHASE 9 — Stock Management

Task:

- Stock instruments.
- Stock lots.
- Buy transactions.
- Sell transactions.
- FIFO cost basis.
- Average cost.
- Profit/loss.
- Market price synchronization.
- Encrypt all financial values.

Deliverable:

- Pengelolaan saham berfungsi.

## PHASE 10 — Dashboard and Reporting

Task:

- Portfolio summary.
- Asset valuation.
- Profit/loss.
- Historical performance.
- Asset allocation.
- Transaction history.
- Financial reports.

Seluruh perhitungan dilakukan setelah dekripsi di backend.

Deliverable:

- Dashboard keuangan berfungsi.

## PHASE 11 — Frontend Development

Task:

- Setup React.
- Setup Vite.
- Setup TypeScript.
- Setup Tailwind.
- Setup Router.
- Setup TanStack Query.
- Setup API client.
- Authentication UI.
- Dashboard UI.
- Asset UI.
- Gold UI.
- Stock UI.
- Savings UI.
- Attachment upload and preview UI.

Deliverable:

- Frontend terhubung dengan backend.

## PHASE 12 — PWA and Production

Task:

- PWA setup.
- Service worker.
- Responsive layout.
- Production configuration.
- HTTPS.
- Secret management.
- Database backup.
- Encryption key backup.
- Logging.
- Monitoring.
- Production testing.

Deliverable:

- Sistem siap deployment production.

---

# 17. CODING AGENT INSTRUCTIONS

Instruksi wajib untuk coding agent:

1. Inspect repository sebelum mengubah file.
2. Ikuti arsitektur yang telah ditentukan.
3. Implementasikan hanya phase yang sedang dikerjakan.
4. Jangan mengimplementasikan seluruh roadmap sekaligus.
5. Jangan membuat tabel di luar desain tanpa alasan teknis.
6. Jangan menyimpan nominal uang plaintext di database.
7. Jangan menggunakan float untuk kalkulasi keuangan.
8. Gunakan Decimal.
9. Semua proses enkripsi dan dekripsi harus melalui centralized encryption service.
10. Jangan pernah mengekspos encryption key ke frontend.
11. Jangan pernah mencatat plaintext nominal atau Base64 file ke log.
12. Jangan mengembalikan attachment Base64 dalam list endpoint.
13. Semua query harus memperhatikan user ownership.
14. Semua schema perubahan harus melalui Alembic.
15. Semua fitur harus memiliki test.
16. Jangan menghapus file existing tanpa alasan.
17. Jangan membuat dummy implementation untuk menggantikan logic penting.
18. Jika ada asumsi teknis, dokumentasikan.
19. Pastikan setiap phase dapat diverifikasi sebelum lanjut.
20. Jangan melanjutkan ke phase berikutnya sebelum phase saat ini selesai.

## Financial Encryption Rule

Setiap kali membuat field baru yang menyimpan nominal uang, coding agent wajib:

1. Menentukan apakah field tersebut termasuk data finansial.
2. Menggunakan encrypted binary column.
3. Menggunakan centralized encryption service.
4. Menentukan AAD berdasarkan konteks record.
5. Melakukan dekripsi hanya di backend.
6. Menggunakan Decimal untuk kalkulasi.
7. Menambahkan encryption/decryption tests.
8. Memastikan tidak ada plaintext financial value di database.

Jika ada fitur yang memerlukan pencarian nominal berdasarkan rentang, jangan langsung membuat kolom plaintext. Evaluasi kebutuhan dan dokumentasikan trade-off keamanan terlebih dahulu.

---

# 18. MVP SCOPE

Versi MVP harus mencakup:

- Authentication.
- User sessions.
- Asset categories.
- Asset types.
- Asset CRUD.
- Asset transactions.
- Financial encryption.
- Gold management.
- Gold price history.
- Asset photo upload.
- Purchase receipt upload.
- Savings goals.
- Savings transactions.
- Basic dashboard.
- User data isolation.

Stock management, advanced reporting, dan integrasi provider tambahan dapat dikembangkan setelah MVP stabil.

---

# 19. SUCCESS CRITERIA

Project dinyatakan berhasil apabila:

- Backend berjalan dengan FastAPI.
- Database menggunakan MySQL.
- Seluruh tabel dibuat menggunakan Alembic.
- Authentication berjalan.
- Session aman.
- Semua nominal uang terenkripsi di database.
- Nominal dapat didekripsi secara akurat.
- Tidak ada nominal plaintext yang disimpan sebagai kolom alternatif.
- Enkripsi menggunakan AES-256-GCM.
- Nonce bersifat random dan unik untuk setiap enkripsi.
- Encryption key tidak berada di database.
- Key rotation dapat dilakukan.
- Semua kalkulasi menggunakan Decimal.
- User hanya dapat mengakses data miliknya.
- Foto emas dapat diunggah.
- Nota pembelian dapat diunggah.
- Attachment disimpan dalam bentuk Base64 dari encrypted payload.
- Attachment hanya dapat diakses pemilik.
- Dashboard menampilkan nilai finansial dengan benar.
- Seluruh test kritis berhasil.

---

# 20. FINAL ARCHITECTURE PRINCIPLES

Prinsip yang tidak boleh dilanggar:

1. Database-first development.
2. Modular backend architecture.
3. Strict user data isolation.
4. Centralized financial encryption.
5. AES-256-GCM for financial values.
6. No plaintext money columns.
7. Decimal-only financial calculations.
8. Encryption keys stored outside database.
9. Encrypted attachment payloads.
10. No public access to private attachments.
11. API response contains decrypted values only when authorized.
12. All database schema changes use Alembic.
13. Every critical feature has automated tests.
14. Implement the roadmap sequentially.

**Target akhir:** sistem manajemen aset dan keuangan pribadi yang modular, aman, dapat dikembangkan, dan melindungi kerahasiaan seluruh nominal finansial serta dokumentasi kepemilikan aset pengguna.