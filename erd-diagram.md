# Entity Relationship Diagram (ERD) - Aplikasi Manajemen Stok Gudang

Dokumen ini berisi rancangan **Entity Relationship Diagram (ERD)** dan **Skema Database Relasional** untuk **Aplikasi Desktop Manajemen Stok Gudang** berbasis **Python (PyQt6 / PySide6)** dan **SQLite / MySQL**.

Diagram ini dirancang untuk mendukung seluruh alur kerja 3 Aktor (**Admin, Staf Gudang, Manajer Gudang**), mulai dari pengelolaan pengguna, data master barang/supplier, transaksi barang masuk (pembelian/kulaan), barang keluar, penyesuaian stok opname (dengan catatan selisih *Hilang/Rusak/Expired*), mutasi stok, hingga pencatatan *Audit Trail (Activity Log)* untuk pengawasan Manajer.

---

## 1. Visualisasi ERD (Mermaid Format)

Kode Mermaid di bawah ini dapat dirender secara otomatis di **GitHub Markdown**, **Notion**, **Draw.io**, atau editor Markdown pilihan Anda:

```mermaid
erDiagram
    USERS ||--o{ INBOUND_TRANSACTIONS : "menginput (Staf)"
    USERS ||--o{ OUTBOUND_TRANSACTIONS : "menginput (Staf)"
    USERS ||--o{ STOCK_OPNAMES : "melakukan (Staf)"
    USERS ||--o{ STOCK_MOVEMENTS : "memicu mutasi"
    USERS ||--o{ ACTIVITY_LOGS : "menghasilkan audit"

    SUPPLIERS ||--o{ INBOUND_TRANSACTIONS : "menyuplai"
    CATEGORIES ||--o{ PRODUCTS : "mengkategorikan"

    INBOUND_TRANSACTIONS ||--|{ INBOUND_DETAILS : "memiliki"
    OUTBOUND_TRANSACTIONS ||--|{ OUTBOUND_DETAILS : "memiliki"

    PRODUCTS ||--o{ INBOUND_DETAILS : "tercantum_di"
    PRODUCTS ||--o{ OUTBOUND_DETAILS : "tercantum_di"
    PRODUCTS ||--o{ STOCK_OPNAMES : "diopname"
    PRODUCTS ||--o{ STOCK_MOVEMENTS : "dicatat_mutasi"

    USERS {
        int user_id PK
        string username UK
        string password_hash
        string full_name
        string role "Admin | Staf Gudang | Manajer Gudang"
        datetime created_at
    }

    CATEGORIES {
        int category_id PK
        string category_name
        string description
    }

    SUPPLIERS {
        int supplier_id PK
        string supplier_name
        string contact_name
        string phone
        string email
        string address
    }

    PRODUCTS {
        int product_id PK
        string sku UK
        string product_name
        int category_id FK
        string unit "Pcs | Box | Kg | Liter"
        decimal purchase_price
        decimal selling_price
        int min_stock
        int current_stock
        datetime created_at
    }

    INBOUND_TRANSACTIONS {
        int inbound_id PK
        string inbound_number UK "Contoh: PO-20261206-001"
        int supplier_id FK
        int user_id FK
        datetime transaction_date
        decimal total_amount
        string notes
    }

    INBOUND_DETAILS {
        int detail_id PK
        int inbound_id FK
        int product_id FK
        int quantity
        decimal unit_price
        decimal subtotal
    }

    OUTBOUND_TRANSACTIONS {
        int outbound_id PK
        string outbound_number UK "Contoh: DO-20261206-001"
        string recipient_name
        int user_id FK
        datetime transaction_date
        string notes
    }

    OUTBOUND_DETAILS {
        int detail_id PK
        int outbound_id FK
        int product_id FK
        int quantity
    }

    STOCK_OPNAMES {
        int opname_id PK
        string opname_number UK "Contoh: SO-20261206-001"
        int user_id FK
        int product_id FK
        int system_stock
        int physical_stock
        int difference "physical_stock - system_stock"
        string difference_reason "Tidak Ada | Hilang | Rusak | Expired"
        string notes
        datetime opname_date
    }

    STOCK_MOVEMENTS {
        int movement_id PK
        int product_id FK
        int user_id FK
        string movement_type "INBOUND | OUTBOUND | OPNAME_ADJUSTMENT"
        string reference_number "Nomor PO / DO / SO"
        int qty_change
        int stock_after
        datetime created_at
    }

    ACTIVITY_LOGS {
        int log_id PK
        int user_id FK
        string action "LOGIN | CREATE_USER | INBOUND_SUBMIT | OPNAME_SUBMIT"
        string description
        datetime created_at
    }
```

---

## 2. Rincian Kamus Data (Data Dictionary)

### A. Kelompok Master Data & Akses

#### 1. Tabel `users`
Menyimpan data pengguna aplikasi dan menentukan hak akses berbasis peran (*Role-Based Access Control*).

| Nama Kolom | Tipe Data | Kunci | Keterangan |
| :--- | :--- | :---: | :--- |
| `user_id` | INTEGER | **PK** | Identifier unik pengguna (Auto Increment). |
| `username` | VARCHAR(50) | **UK** | Username unik untuk login. |
| `password_hash` | VARCHAR(255) | - | Hash kata sandi (SHA-256 / bcrypt). |
| `full_name` | VARCHAR(100) | - | Nama lengkap staf/admin/manajer. |
| `role` | VARCHAR(20) | - | Peran user: `'Admin'`, `'Staf Gudang'`, `'Manajer Gudang'`. |
| `created_at` | DATETIME | - | Waktu pendaftaran akun. |

#### 2. Tabel `categories`
Kategori pengelompokan barang gudang.

| Nama Kolom | Tipe Data | Kunci | Keterangan |
| :--- | :--- | :---: | :--- |
| `category_id` | INTEGER | **PK** | ID Unik Kategori. |
| `category_name` | VARCHAR(100) | - | Nama Kategori (misal: Elektronik, Makanan, Material). |
| `description` | TEXT | - | Deskripsi tambahan kategori. |

#### 3. Tabel `suppliers`
Data pemasok barang untuk transaksi pembelian (kulaan).

| Nama Kolom | Tipe Data | Kunci | Keterangan |
| :--- | :--- | :---: | :--- |
| `supplier_id` | INTEGER | **PK** | ID Unik Supplier. |
| `supplier_name` | VARCHAR(150) | - | Nama Perusahaan / Toko Supplier. |
| `contact_name` | VARCHAR(100) | - | Nama Sales / Kontak Person. |
| `phone` | VARCHAR(20) | - | Nomor Telepon/WhatsApp. |
| `email` | VARCHAR(100) | - | Email Supplier. |
| `address` | TEXT | - | Alamat Supplier. |

#### 4. Tabel `products`
Katalog master barang yang dikelola oleh Staf Gudang.

| Nama Kolom | Tipe Data | Kunci | Keterangan |
| :--- | :--- | :---: | :--- |
| `product_id` | INTEGER | **PK** | ID Unik Produk. |
| `sku` | VARCHAR(50) | **UK** | Stock Keeping Unit / Kode Barcode Barang. |
| `product_name` | VARCHAR(150) | - | Nama Barang. |
| `category_id` | INTEGER | **FK** | Referensi ke `categories.category_id`. |
| `unit` | VARCHAR(20) | - | Satuan barang (Pcs, Box, Pack, Kg, Liter). |
| `purchase_price` | DECIMAL(12,2) | - | Harga Beli / Kulaan per unit. |
| `selling_price` | DECIMAL(12,2) | - | Harga Jual per unit. |
| `min_stock` | INTEGER | - | Batas minimum stok (pemicu Alert Stok Minimum di Dashboard). |
| `current_stock` | INTEGER | - | Jumlah stok fisik terkini di gudang. |
| `created_at` | DATETIME | - | Tanggal barang didaftarkan. |

---

### B. Kelompok Transaksi Operasional Gudang

#### 5. Tabel `inbound_transactions` & `inbound_details`
Pencatatan transaksi barang masuk / pembelian dari supplier yang diinput oleh Staf Gudang.

* **Header (`inbound_transactions`)**:
  * `inbound_id` (PK), `inbound_number` (UK), `supplier_id` (FK), `user_id` (FK), `transaction_date`, `total_amount`, `notes`.
* **Detail (`inbound_details`)**:
  * `detail_id` (PK), `inbound_id` (FK), `product_id` (FK), `quantity`, `unit_price`, `subtotal`.

#### 6. Tabel `outbound_transactions` & `outbound_details`
Pencatatan pengeluaran barang dari gudang.

* **Header (`outbound_transactions`)**:
  * `outbound_id` (PK), `outbound_number` (UK), `recipient_name`, `user_id` (FK), `transaction_date`, `notes`.
* **Detail (`outbound_details`)**:
  * `detail_id` (PK), `outbound_id` (FK), `product_id` (FK), `quantity`.

#### 7. Tabel `stock_opnames`
Rekonsiliasi antara catatan stok di sistem dan fisik di lapangan oleh Staf Gudang.

| Nama Kolom | Tipe Data | Kunci | Keterangan |
| :--- | :--- | :---: | :--- |
| `opname_id` | INTEGER | **PK** | ID Unik Stok Opname. |
| `opname_number` | VARCHAR(50) | **UK** | Kode referensi opname (SO-YYYYMMDD-XXX). |
| `user_id` | INTEGER | **FK** | Staf gudang yang melakukan opname. |
| `product_id` | INTEGER | **FK** | Barang yang diperiksa. |
| `system_stock` | INTEGER | - | Jumlah stok tercatat di sistem sebelum opname. |
| `physical_stock` | INTEGER | - | Jumlah stok hasil perhitungan fisik. |
| `difference` | INTEGER | - | Selisih (`physical_stock - system_stock`). |
| `difference_reason`| VARCHAR(50) | - | Kategori alasan selisih: `'Tidak Ada'`, `'Barang Hilang'`, `'Barang Rusak'`, `'Barang Expired'`. |
| `notes` | TEXT | - | Catatan rinci penyebab selisih. |
| `opname_date` | DATETIME | - | Tanggal dan waktu pemeriksaan. |

---

### C. Kelompok Audit Trail & Pengawasan Manajer

#### 8. Tabel `stock_movements` (Ledger Mutasi Stok)
Pencatatan otomatis setiap ada perubahan stok (masuk, keluar, atau opname) sebagai bukti audit pergerakan stok.

| Nama Kolom | Tipe Data | Kunci | Keterangan |
| :--- | :--- | :---: | :--- |
| `movement_id` | INTEGER | **PK** | ID Unik Mutasi. |
| `product_id` | INTEGER | **FK** | Referensi Produk. |
| `user_id` | INTEGER | **FK** | User pelaksana transaksi. |
| `movement_type` | VARCHAR(20) | - | Tipe mutasi: `'INBOUND'`, `'OUTBOUND'`, `'OPNAME_ADJUSTMENT'`. |
| `reference_number`| VARCHAR(50) | - | Nomor dokumen pemicu (PO, DO, atau SO). |
| `qty_change` | INTEGER | - | Perubahan jumlah (misal: `+50` atau `-5`). |
| `stock_after` | INTEGER | - | Sisa stok barang setelah mutasi terjadi. |
| `created_at` | DATETIME | - | Waktu pasti transaksi terjadi. |

#### 9. Tabel `activity_logs` (Audit Log Aktivitas User)
Memungkinkan Manajer Gudang untuk memantau seluruh aksi penting yang dilakukan Admin dan Staf Gudang.

| Nama Kolom | Tipe Data | Kunci | Keterangan |
| :--- | :--- | :---: | :--- |
| `log_id` | INTEGER | **PK** | ID Unik Log. |
| `user_id` | INTEGER | **FK** | User yang melakukan aksi. |
| `action` | VARCHAR(50) | - | Kode aktivitas (misal: `CREATE_USER`, `UPDATE_PRODUCT`, `STOCK_OPNAME`). |
| `description` | TEXT | - | Detail teks kegiatan. |
| `created_at` | DATETIME | - | Timestamp eksekusi. |

---

## 3. Skrip DDL SQL (SQLite / MySQL Ready)

Anda dapat langsung menggunakan perintah DDL SQL berikut untuk membuat tabel-tabel di database Anda:

```sql
-- 1. Tabel Users
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('Admin', 'Staf Gudang', 'Manajer Gudang')),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 2. Tabel Categories
CREATE TABLE IF NOT EXISTS categories (
    category_id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name VARCHAR(100) NOT NULL,
    description TEXT
);

-- 3. Tabel Suppliers
CREATE TABLE IF NOT EXISTS suppliers (
    supplier_id INTEGER PRIMARY KEY AUTOINCREMENT,
    supplier_name VARCHAR(150) NOT NULL,
    contact_name VARCHAR(100),
    phone VARCHAR(20),
    email VARCHAR(100),
    address TEXT
);

-- 4. Tabel Products
CREATE TABLE IF NOT EXISTS products (
    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
    sku VARCHAR(50) UNIQUE NOT NULL,
    product_name VARCHAR(150) NOT NULL,
    category_id INTEGER NOT NULL,
    unit VARCHAR(20) NOT NULL DEFAULT 'Pcs',
    purchase_price DECIMAL(12,2) DEFAULT 0.00,
    selling_price DECIMAL(12,2) DEFAULT 0.00,
    min_stock INTEGER DEFAULT 0,
    current_stock INTEGER DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES categories(category_id) ON DELETE RESTRICT
);

-- 5. Tabel Inbound Transactions (Barang Masuk)
CREATE TABLE IF NOT EXISTS inbound_transactions (
    inbound_id INTEGER PRIMARY KEY AUTOINCREMENT,
    inbound_number VARCHAR(50) UNIQUE NOT NULL,
    supplier_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    transaction_date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    total_amount DECIMAL(12,2) DEFAULT 0.00,
    notes TEXT,
    FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE TABLE IF NOT EXISTS inbound_details (
    detail_id INTEGER PRIMARY KEY AUTOINCREMENT,
    inbound_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price DECIMAL(12,2) NOT NULL,
    subtotal DECIMAL(12,2) NOT NULL,
    FOREIGN KEY (inbound_id) REFERENCES inbound_transactions(inbound_id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

-- 6. Tabel Outbound Transactions (Barang Keluar)
CREATE TABLE IF NOT EXISTS outbound_transactions (
    outbound_id INTEGER PRIMARY KEY AUTOINCREMENT,
    outbound_number VARCHAR(50) UNIQUE NOT NULL,
    recipient_name VARCHAR(150) NOT NULL,
    user_id INTEGER NOT NULL,
    transaction_date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    notes TEXT,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE TABLE IF NOT EXISTS outbound_details (
    detail_id INTEGER PRIMARY KEY AUTOINCREMENT,
    outbound_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    FOREIGN KEY (outbound_id) REFERENCES outbound_transactions(outbound_id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

-- 7. Tabel Stock Opnames
CREATE TABLE IF NOT EXISTS stock_opnames (
    opname_id INTEGER PRIMARY KEY AUTOINCREMENT,
    opname_number VARCHAR(50) UNIQUE NOT NULL,
    user_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    system_stock INTEGER NOT NULL,
    physical_stock INTEGER NOT NULL,
    difference INTEGER NOT NULL,
    difference_reason VARCHAR(50) DEFAULT 'Tidak Ada',
    notes TEXT,
    opname_date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

-- 8. Tabel Stock Movements (Audit Mutasi)
CREATE TABLE IF NOT EXISTS stock_movements (
    movement_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    movement_type VARCHAR(20) NOT NULL,
    reference_number VARCHAR(50),
    qty_change INTEGER NOT NULL,
    stock_after INTEGER NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

-- 9. Tabel Activity Logs
CREATE TABLE IF NOT EXISTS activity_logs (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    action VARCHAR(50) NOT NULL,
    description TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);
```
