# Diagram Use Case - Aplikasi Manajemen Stok Gudang

Dokumen ini berisi kode Mermaid untuk **Use Case Diagram** Aplikasi Manajemen Stok Gudang berbasis 3 aktor (Admin, Staf Gudang, Manajer Gudang). Kode ini dapat langsung di-render di file Markdown GitHub (`README.md`), Draw.io, atau Notion.

---

## 🎭 Pembagian Peran & Hak Akses

1. **👤 Admin (System Administrator)**
   - Login Sistem
   - Kelola Data User (CRUD User)

2. **📦 Staf Gudang (Operasional & Master Data)**
   - Login Sistem
   - Kelola Master Data (Barang, Kategori, Supplier)
   - Transaksi Pembelian / Kulaan (Inbound)
   - Transaksi Barang Keluar (Outbound)
   - Transaksi Stok Opname & Input Alasan Selisih (*Hilang, Rusak, Expired*)

3. **📊 Manajer Gudang (Pengawasan & Analytics)**
   - Login Sistem
   - Monitoring Dashboard Analytics
   - Cek Log Aktivitas (Audit Trail)
   - Lihat & Ekspor Laporan (Pembelian, Opname, Stok)

---

## 📊 Kode Mermaid Diagram Use Case

```mermaid
graph LR
    classDef actorStyle fill:#1E3A8A,stroke:#1E3A8A,color:#ffffff,font-weight:bold;
    classDef ucStyle fill:#F0F9FF,stroke:#0284C7,color:#0F172A,stroke-width:1.5px;
    classDef extStyle fill:#FEF2F2,stroke:#EF4444,color:#0F172A,stroke-width:1.5px;

    subgraph System["Aplikasi Manajemen Stok Gudang"]
        UC1(["UC-01: Login Sistem"]):::ucStyle
        UC2(["UC-02: Kelola Data User (CRUD User)"]):::ucStyle
        
        UC3(["UC-03: Kelola Master Data (Barang, Kategori, Supplier)"]):::ucStyle
        UC4(["UC-04: Transaksi Pembelian (Kulaan)"]):::ucStyle
        UC5(["UC-05: Transaksi Barang Keluar"]):::ucStyle
        UC6(["UC-06: Transaksi Stok Opname"]):::ucStyle
        UC7(["UC-07: Input Alasan Selisih Stok (Hilang/Rusak/Expired)"]):::extStyle
        
        UC8(["UC-08: Monitoring Dashboard Analytics"]):::ucStyle
        UC9(["UC-09: Cek Log Aktivitas (Audit Trail)"]):::ucStyle
        UC10(["UC-10: Lihat & Ekspor Laporan"]):::ucStyle
    end

    Admin["👤 Admin"]:::actorStyle
    Staff["📦 Staf Gudang"]:::actorStyle
    Manager["📊 Manajer Gudang"]:::actorStyle

    %% Relasi Admin
    Admin --- UC1
    Admin --- UC2

    %% Relasi Staf Gudang
    Staff --- UC1
    Staff --- UC3
    Staff --- UC4
    Staff --- UC5
    Staff --- UC6

    %% Relasi Manajer Gudang
    Manager --- UC1
    Manager --- UC8
    Manager --- UC9
    Manager --- UC10

    %% Extend Relationship
    UC7 -. "<<extend>> (jika ada selisih)" .-> UC6
```

---

## 🛠️ Cara Penggunaan di GitHub

1. Copy seluruh blok kode di atas (termasuk tag ` ```mermaid ` dan ` ``` `).
2. Paste ke dalam file Markdown Anda (misalnya `README.md`).
3. Simpan/Commit file. GitHub akan otomatis menampilkan diagram ini secara visual.
