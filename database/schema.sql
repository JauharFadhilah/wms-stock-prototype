CREATE DATABASE IF NOT EXISTS db_manajemen_stok
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE db_manajemen_stok;

-- 1. Tabel ADMIN
CREATE TABLE IF NOT EXISTS admin (
    id_admin INT AUTO_INCREMENT PRIMARY KEY,
    nama VARCHAR(100) NOT NULL,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL
) ENGINE=InnoDB;

-- 2. Tabel KATEGORI
CREATE TABLE IF NOT EXISTS kategori (
    id_kategori INT AUTO_INCREMENT PRIMARY KEY,
    nama_kategori VARCHAR(100) NOT NULL UNIQUE,
    keterangan TEXT
) ENGINE=InnoDB;

-- 3. Tabel BARANG (berelasi dengan KATEGORI)
CREATE TABLE IF NOT EXISTS barang (
    id_barang INT AUTO_INCREMENT PRIMARY KEY,
    id_kategori INT NOT NULL,
    nama_barang VARCHAR(150) NOT NULL,
    satuan VARCHAR(30) NOT NULL,
    stok INT NOT NULL DEFAULT 0,
    harga DECIMAL(12, 2) NOT NULL DEFAULT 0.00,
    status VARCHAR(30) NOT NULL DEFAULT 'Tersedia',
    CONSTRAINT fk_barang_kategori
        FOREIGN KEY (id_kategori) REFERENCES kategori(id_kategori)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
) ENGINE=InnoDB;

-- 4. Tabel TRANSAKSI_PEMBELIAN (berelasi dengan ADMIN)
CREATE TABLE IF NOT EXISTS transaksi_pembelian (
    id_pembelian INT AUTO_INCREMENT PRIMARY KEY,
    id_admin INT NOT NULL,
    tanggal_pembelian DATE NOT NULL,
    total_pembelian DECIMAL(14, 2) NOT NULL DEFAULT 0.00,
    keterangan VARCHAR(255),
    CONSTRAINT fk_pembelian_admin
        FOREIGN KEY (id_admin) REFERENCES admin(id_admin)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
) ENGINE=InnoDB;

-- 5. Tabel DETAIL_PEMBELIAN (berelasi dengan TRANSAKSI_PEMBELIAN dan BARANG)
CREATE TABLE IF NOT EXISTS detail_pembelian (
    id_detail INT AUTO_INCREMENT PRIMARY KEY,
    id_pembelian INT NOT NULL,
    id_barang INT NOT NULL,
    jumlah INT NOT NULL,
    harga_beli DECIMAL(12, 2) NOT NULL,
    subtotal DECIMAL(14, 2) NOT NULL,
    CONSTRAINT fk_detail_pembelian
        FOREIGN KEY (id_pembelian) REFERENCES transaksi_pembelian(id_pembelian)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    CONSTRAINT fk_detail_barang
        FOREIGN KEY (id_barang) REFERENCES barang(id_barang)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
) ENGINE=InnoDB;

-- 6. Tabel STOK_OPNAME (berelasi dengan ADMIN dan BARANG)
CREATE TABLE IF NOT EXISTS stok_opname (
    id_opname INT AUTO_INCREMENT PRIMARY KEY,
    id_admin INT NOT NULL,
    id_barang INT NOT NULL,
    tanggal_opname DATE NOT NULL,
    stok_sistem INT NOT NULL,
    stok_fisik INT NOT NULL,
    selisih INT NOT NULL,
    catatan VARCHAR(255),
    CONSTRAINT fk_opname_admin
        FOREIGN KEY (id_admin) REFERENCES admin(id_admin)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    CONSTRAINT fk_opname_barang
        FOREIGN KEY (id_barang) REFERENCES barang(id_barang)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
) ENGINE=InnoDB;

INSERT INTO admin (nama, username, password)
VALUES ('Administrator', 'admin', 'admin123')
ON DUPLICATE KEY UPDATE nama = VALUES(nama);

INSERT INTO kategori (nama_kategori, keterangan) VALUES
('Makanan Ringan', 'Produk snack dan makanan kemasan'),
('Minuman', 'Minuman botol, kaleng, dan kemasan'),
('Kebutuhan Pokok', 'Beras, minyak goreng, gula, dan sembako')
ON DUPLICATE KEY UPDATE keterangan = VALUES(keterangan);

INSERT INTO barang (id_kategori, nama_barang, satuan, stok, harga, status)
SELECT k.id_kategori, 'Indomie Goreng', 'Dus', 25, 112000.00, 'Tersedia'
FROM kategori k WHERE k.nama_kategori = 'Makanan Ringan'
AND NOT EXISTS (SELECT 1 FROM barang WHERE nama_barang = 'Indomie Goreng');

INSERT INTO barang (id_kategori, nama_barang, satuan, stok, harga, status)
SELECT k.id_kategori, 'Aqua Botol 600ml', 'Dus', 18, 48000.00, 'Tersedia'
FROM kategori k WHERE k.nama_kategori = 'Minuman'
AND NOT EXISTS (SELECT 1 FROM barang WHERE nama_barang = 'Aqua Botol 600ml');

INSERT INTO barang (id_kategori, nama_barang, satuan, stok, harga, status)
SELECT k.id_kategori, 'Minyak Goreng 1L', 'Pouch', 8, 17500.00, 'Stok Menipis'
FROM kategori k WHERE k.nama_kategori = 'Kebutuhan Pokok'
AND NOT EXISTS (SELECT 1 FROM barang WHERE nama_barang = 'Minyak Goreng 1L');
