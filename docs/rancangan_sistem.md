# Rancangan Sistem & Panduan Demo UAS Praktikum PBO

**Judul Aplikasi:** Sistem Manajemen Stok (Gudang, Pembelian/Kulaan, dan Stok Opname)  
**Teknologi:** Python 3.11, PyQt5 (Qt Designer `.ui`), MySQL (`db_manajemen_stok`)  
**Struktur Proyek:**
- `ui/` — Antarmuka Qt Designer (`login.ui`, `main_window.ui`)
- `model/` — Koneksi database dan kelas data OOP (Enkapsulasi & Pewarisan)
- `controller/` — Pengendali aksi widget GUI (`login_controller.py`, `main_controller.py`, `kategori_controller.py`, `barang_controller.py`, `pembelian_controller.py`, `stok_opname_controller.py`)
- `main.py` — Pemanggil utama aplikasi (`ManajemenStokApp`)

---

## 1. Diagram Kelas (Class Diagram) — Sesuai Kode Program

> [!IMPORTANT]
> Diagram kelas ini merupakan penyempurnaan dari rancangan awal agar **100% sesuai dengan kode program** dan memenuhi komponen **Enkapsulasi** (atribut private `-` / protected `#` diakses via method getter/setter) serta **Pewarisan** (Superclass `BaseModel`, `User`, `TransaksiStok` dan Subclass `Admin`, `TransaksiPembelian`, `StokOpname`).

```mermaid
classDiagram
    class Database {
        -string __host
        -int __port
        -string __user
        -string __password
        -string __database
        -object __connection
        +get_host() string
        +set_host(host)
        +get_database_name() string
        +set_database_name(database)
        +connect()
        +get_connection()
        +close()
    }

    class BaseModel {
        #Database _db
        #string _table_name
        +get_db() Database
        +set_db(db)
        +get_table_name() string
        +set_table_name(table_name)
        +fetch_all(query, params) list
        +fetch_one(query, params) dict
        +execute_query(query, params) int
        +validasi_tidak_kosong(nilai, nama_field) string
    }

    class User {
        -int __id_user
        -string __nama
        -string __username
        -string __password
        +get_id_user() int
        +set_id_user(id_user)
        +get_nama() string
        +set_nama(nama)
        +get_username() string
        +set_username(username)
        +get_password() string
        +set_password(password)
        +verifikasi_password(input_password) bool
        +login(username, password) bool
        +logout()
    }

    class Admin {
        -int __id_admin
        +get_id_admin() int
        +set_id_admin(id_admin)
        +login(username, password) bool
        +logout()
        +kelola_barang() Barang
        +kelola_pembelian() TransaksiPembelian
        +kelola_stok_opname() StokOpname
    }

    class Kategori {
        -int __id_kategori
        -string __nama_kategori
        -string __keterangan
        +get_id_kategori() int
        +set_id_kategori(id_kategori)
        +get_nama_kategori() string
        +set_nama_kategori(nama_kategori)
        +get_keterangan() string
        +set_keterangan(keterangan)
        +tambah_kategori() int
        +ubah_kategori() int
        +hapus_kategori(id_kategori) int
        +tampil_kategori(keyword) list
    }

    class Barang {
        -int __id_barang
        -string __nama_barang
        -int __id_kategori
        -string __satuan
        -int __stok
        -decimal __harga
        -string __status
        +get_id_barang() int
        +set_id_barang(id_barang)
        +get_nama_barang() string
        +set_nama_barang(nama_barang)
        +get_id_kategori() int
        +set_id_kategori(id_kategori)
        +get_satuan() string
        +set_satuan(satuan)
        +get_stok() int
        +set_stok(stok)
        +get_harga() float
        +set_harga(harga)
        +get_status() string
        +set_status(status)
        +tentukan_status_otomatis(stok) string
        +tambah_barang() int
        +tampil_barang(keyword, id_kategori) list
        +get_barang_by_id(id_barang) dict
        +ubah_barang() int
        +hapus_barang(id_barang) int
        +update_stok(id_barang, stok_baru, status) int
    }

    class TransaksiStok {
        -int __id_transaksi
        -date __tanggal
        -int __id_admin
        -string __keterangan
        +get_id_transaksi() int
        +set_id_transaksi(id_transaksi)
        +get_tanggal() string
        +set_tanggal(tanggal)
        +get_id_admin() int
        +set_id_admin(id_admin)
        +get_keterangan() string
        +set_keterangan(keterangan)
        +proses_stok()
    }

    class TransaksiPembelian {
        -decimal __total_pembelian
        -list __daftar_detail
        +get_id_pembelian() int
        +set_id_pembelian(id_pembelian)
        +get_tanggal_pembelian() string
        +set_tanggal_pembelian(tanggal_pembelian)
        +get_total_pembelian() float
        +set_total_pembelian(total_pembelian)
        +get_daftar_detail() list
        +tambah_pembelian(detail_item)
        +hapus_item_keranjang(index)
        +hitung_total() float
        +proses_stok(cursor, id_barang, jumlah_tambah)
        +simpan_transaksi() int
        +tampil_pembelian(keyword) list
        +ubah_pembelian(id_pembelian, tanggal, keterangan) int
        +hapus_pembelian(id_pembelian)
    }

    class DetailPembelian {
        -int __id_detail
        -int __id_pembelian
        -int __id_barang
        -string __nama_barang
        -int __jumlah
        -decimal __harga_beli
        -decimal __subtotal
        +get_id_detail() int
        +set_id_detail(id_detail)
        +get_id_pembelian() int
        +set_id_pembelian(id_pembelian)
        +get_id_barang() int
        +set_id_barang(id_barang)
        +get_jumlah() int
        +set_jumlah(jumlah)
        +get_harga_beli() float
        +set_harga_beli(harga_beli)
        +get_subtotal() float
        +hitung_subtotal() float
        +tambah_detail(cursor) int
        +tampil_detail_by_pembelian(id_pembelian) list
        +ubah_detail(id_detail, jumlah_baru, harga_beli_baru)
        +hapus_detail(id_detail)
    }

    class StokOpname {
        -int __id_barang
        -int __stok_sistem
        -int __stok_fisik
        -int __selisih
        -string __catatan
        +get_id_opname() int
        +set_id_opname(id_opname)
        +get_tanggal_opname() string
        +set_tanggal_opname(tanggal_opname)
        +get_id_barang() int
        +set_id_barang(id_barang)
        +get_stok_sistem() int
        +set_stok_sistem(stok_sistem)
        +get_stok_fisik() int
        +set_stok_fisik(stok_fisik)
        +get_selisih() int
        +get_catatan() string
        +set_catatan(catatan)
        +hitung_selisih() int
        +buat_opname(...) int
        +proses_stok(cursor, id_barang, stok_fisik_baru)
        +sesuaikan_stok(cursor)
        +simpan_opname() int
        +tampil_opname(keyword) list
        +ubah_opname(id_opname, stok_fisik_baru, catatan_baru, tanggal_opname)
        +hapus_opname(id_opname, rollback_stok)
    }

    BaseModel --> Database : menggunakan
    BaseModel <|-- User
    BaseModel <|-- Kategori
    BaseModel <|-- Barang
    BaseModel <|-- DetailPembelian
    BaseModel <|-- TransaksiStok

    User <|-- Admin : mewarisi (inheritance)
    TransaksiStok <|-- TransaksiPembelian : mewarisi (inheritance)
    TransaksiStok <|-- StokOpname : mewarisi (inheritance)

    Kategori "1" --> "0..*" Barang : mengelompokkan
    Admin "1" --> "0..*" Barang : mengelola
    Admin "1" --> "0..*" TransaksiPembelian : membuat
    Admin "1" --> "0..*" StokOpname : melakukan
    TransaksiPembelian "1" *-- "1..*" DetailPembelian : memiliki
    Barang "1" --> "0..*" DetailPembelian : tercatat
    Barang "1" --> "0..*" StokOpname : diperiksa
```

---

## 2. Entity Relationship Diagram (ERD) — Sesuai Database MySQL

Database: `db_manajemen_stok` (file skema: [schema.sql](file:///e:/Data/Documents/MI%20Semester%203/PBO/UAS%20PBO/database/schema.sql))

```mermaid
erDiagram
    ADMIN ||--o{ TRANSAKSI_PEMBELIAN : "membuat"
    ADMIN ||--o{ STOK_OPNAME : "melakukan"
    KATEGORI ||--o{ BARANG : "mengelompokkan"
    TRANSAKSI_PEMBELIAN ||--|{ DETAIL_PEMBELIAN : "memiliki"
    BARANG ||--o{ DETAIL_PEMBELIAN : "tercatat"
    BARANG ||--o{ STOK_OPNAME : "diperiksa"

    ADMIN {
        int id_admin PK
        varchar nama
        varchar username
        varchar password
    }

    KATEGORI {
        int id_kategori PK
        varchar nama_kategori
        text keterangan
    }

    BARANG {
        int id_barang PK
        int id_kategori FK
        varchar nama_barang
        varchar satuan
        int stok
        decimal harga
        varchar status
    }

    TRANSAKSI_PEMBELIAN {
        int id_pembelian PK
        int id_admin FK
        date tanggal_pembelian
        decimal total_pembelian
        varchar keterangan
    }

    DETAIL_PEMBELIAN {
        int id_detail PK
        int id_pembelian FK
        int id_barang FK
        int jumlah
        decimal harga_beli
        decimal subtotal
    }

    STOK_OPNAME {
        int id_opname PK
        int id_admin FK
        int id_barang FK
        date tanggal_opname
        int stok_sistem
        int stok_fisik
        int selisih
        varchar catatan
    }
```

---

## 3. Diagram Use Case — Sesuai Fitur Aplikasi

```mermaid
flowchart LR
    Admin(["Admin"])

    subgraph Sistem["Sistem Manajemen Stok"]
        UC1(["Login"])
        UC1_1(["Validasi Login"])
        UC2(["Logout"])
        UC3(["Mengelola Kategori\n(Tambah, Lihat, Edit, Hapus)"])
        UC4(["Mengelola Data Barang\n(Tambah, Lihat, Edit, Hapus)"])
        UC5(["Transaksi Pembelian / Kulaan\n(Keranjang, Hitung Total, Simpan, Update Stok)"])
        UC6(["Kelola Riwayat & Detail Pembelian\n(Lihat, Ubah Header/Detail, Hapus)"])
        UC7(["Stok Opname\n(Cek Stok Catatan vs Lapangan, Hitung Selisih, Update Stok)"])
        UC7_1(["Input Catatan Selisih\n(Hilang / Rusak / Expired)"])
        UC8(["Kelola Riwayat Stok Opname\n(Lihat, Ubah, Hapus)"])
    end

    Admin --> UC1
    Admin --> UC2
    Admin --> UC3
    Admin --> UC4
    Admin --> UC5
    Admin --> UC6
    Admin --> UC7
    Admin --> UC8

    UC1 -. "<<include>>" .-> UC1_1
    UC7_1 -. "<<extend>>" .-> UC7
```

---

## 4. Pemetaan Rubrik Penilaian UAS (Total 100 Poin)

| No | Komponen Penilaian | Nilai | Bukti Implementasi di Aplikasi |
|---:|---|---:|---|
| 1 | Enkapsulasi: atribut & method terkait dibungkus dalam kelas (model), data diakses melalui method kelas | 10 | Seluruh model memakai atribut private (`__nama_barang`, `__stok`, `__password`, dll.) dan diakses melalui getter/setter (`get_*`, `set_*`) serta method bisnis |
| 2 | Terdapat Super Class dan Sub Class (pewarisan) | 10 | `User` -> `Admin`; `TransaksiStok` -> `TransaksiPembelian` & `StokOpname`; serta `BaseModel` sebagai superclass dasar model |
| 3 | Terdapat Class lain yang berelasi | 5 | `Kategori` <-> `Barang`; `Admin` <-> `TransaksiPembelian` <-> `DetailPembelian` <-> `Barang`; `Admin` <-> `StokOpname` <-> `Barang` |
| 4 | Dapat insert data melalui GUI | 8 | Halaman **Kelola Kategori** (`Tambah`) |
| 5 | Dapat update data melalui GUI | 8 | Halaman **Kelola Kategori** (`Ubah`) |
| 6 | Dapat delete data melalui GUI | 8 | Halaman **Kelola Kategori** (`Hapus`) |
| 7 | Dapat menampilkan data melalui tabel GUI | 8 | Halaman **Kelola Kategori** (`tbl_kategori`) |
| 8 | Dapat insert data yang berelasi melalui GUI | 8 | Halaman **Kelola Data Barang** (relasi `Kategori`), **Pembelian** (relasi `Admin` & `Barang`), dan **Stok Opname** (relasi `Admin` & `Barang`) |
| 9 | Dapat update data yang berelasi melalui GUI | 8 | Halaman **Kelola Data Barang** (`Ubah Barang`), **Pembelian** (`Ubah Header` & `Ubah Item`), **Stok Opname** (`Ubah Opname`) |
| 10 | Dapat delete data yang berelasi melalui GUI | 8 | Halaman **Kelola Data Barang** (`Hapus Barang`), **Pembelian** (`Hapus Transaksi` & `Hapus Item`), **Stok Opname** (`Hapus Opname`) |
| 11 | Dapat menampilkan data yang berelasi melalui tabel GUI | 8 | `tbl_barang` (JOIN kategori), `tbl_riwayat_pembelian` & `tbl_detail_pembelian` (JOIN admin & barang), `tbl_stok_opname` (JOIN barang & admin) |
| 12 | Rancangan: class diagram sesuai dengan kode program | 4 | Bagian 1 dokumen ini |
| 13 | Rancangan: diagram use case sesuai dengan fitur aplikasi | 3 | Bagian 3 dokumen ini |
| 14 | Rancangan: ERD sesuai dengan database | 4 | Bagian 2 dokumen ini + `database/schema.sql` |
| | **Total** | **100** | |

---

## 5. Panduan Demo Singkat (5 Menit)

1. **Login**: Masuk dengan `admin` / `admin123` (menunjukkan subclass `Admin` memanggil `login()` yang mewarisi `User`).
2. **Tunjukkan Struktur & OOP**: Jelaskan folder `ui/`, `model/`, `controller/`, `main.py`, lalu tunjukkan Enkapsulasi (`__atribut` + getter/setter) dan Pewarisan (`User` -> `Admin`, `TransaksiStok` -> `TransaksiPembelian` & `StokOpname`).
3. **Demo CRUD Tunggal (Kategori)**: Tambah, Ubah, Tampil tabel, Hapus 1 kategori uji coba.
4. **Demo CRUD Berelasi (Data Barang)**: Tambah barang dengan memilih `Kategori` dari ComboBox -> tampil di tabel (JOIN nama kategori) -> Ubah -> Hapus barang uji coba.
5. **Demo Pembelian / Kulaan**: Pilih barang, masukkan jumlah & harga beli -> `+ Tambah Item` -> `Simpan Transaksi` -> tunjukkan stok barang otomatis bertambah -> tunjukkan riwayat & detail transaksi (serta bisa ubah/hapus).
6. **Demo Stok Opname**: Pilih barang -> lihat `Stok Catatan (Sistem)` -> masukkan `Stok Lapangan (Fisik)` lebih kecil -> lihat selisih negatif -> pilih alasan (`Hilang` / `Rusak` / `Expired`) + isi catatan -> `Simpan & Sesuaikan Stok` -> tunjukkan stok barang berkurang otomatis sesuai catatan opname.
