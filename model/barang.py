from mysql.connector import IntegrityError
from model.base_model import BaseModel


class Barang(BaseModel):
    """Model Barang yang berelasi dengan Kategori dan transaksi stok."""

    def __init__(
        self,
        id_barang=None,
        nama_barang="",
        id_kategori=None,
        satuan="",
        stok=0,
        harga=0.0,
        status="Tersedia",
        db=None,
    ):
        super().__init__(table_name="barang", db=db)
        self.__id_barang = id_barang
        self.__nama_barang = nama_barang
        self.__id_kategori = id_kategori
        self.__satuan = satuan
        self.__stok = int(stok)
        self.__harga = float(harga)
        self.__status = status

    def get_id_barang(self):
        return self.__id_barang

    def set_id_barang(self, id_barang):
        self.__id_barang = id_barang

    def get_nama_barang(self):
        return self.__nama_barang

    def set_nama_barang(self, nama_barang):
        self.__nama_barang = self.validasi_tidak_kosong(nama_barang, "Nama barang")

    def get_id_kategori(self):
        return self.__id_kategori

    def set_id_kategori(self, id_kategori):
        if not id_kategori:
            raise ValueError("Kategori barang wajib dipilih.")
        self.__id_kategori = int(id_kategori)

    def get_satuan(self):
        return self.__satuan

    def set_satuan(self, satuan):
        self.__satuan = self.validasi_tidak_kosong(satuan, "Satuan")

    def get_stok(self):
        return self.__stok

    def set_stok(self, stok):
        nilai = int(stok)
        if nilai < 0:
            raise ValueError("Stok tidak boleh bernilai negatif.")
        self.__stok = nilai

    def get_harga(self):
        return self.__harga

    def set_harga(self, harga):
        nilai = float(harga)
        if nilai < 0:
            raise ValueError("Harga tidak boleh bernilai negatif.")
        self.__harga = nilai

    def get_status(self):
        return self.__status

    def set_status(self, status):
        self.__status = self.validasi_tidak_kosong(status, "Status")

    @staticmethod
    def tentukan_status_otomatis(stok):
        """Menentukan status ketersediaan barang berdasarkan jumlah stok."""
        stok_int = int(stok)
        if stok_int <= 0:
            return "Habis"
        if stok_int <= 10:
            return "Stok Menipis"
        return "Tersedia"

    def tambah_barang(self):
        """Menambahkan data barang baru (berelasi ke kategori)."""
        nama = self.validasi_tidak_kosong(self.__nama_barang, "Nama barang")
        satuan = self.validasi_tidak_kosong(self.__satuan, "Satuan")
        if not self.__id_kategori:
            raise ValueError("Kategori barang wajib dipilih.")

        status_akhir = self.__status or self.tentukan_status_otomatis(self.__stok)
        query = """
            INSERT INTO barang (id_kategori, nama_barang, satuan, stok, harga, status)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        new_id = self.execute_query(
            query,
            (self.__id_kategori, nama, satuan, self.__stok, self.__harga, status_akhir),
        )
        self.__id_barang = new_id
        return new_id

    def tampil_barang(self, keyword="", id_kategori=None):
        """Mengambil data barang beserta nama kategorinya (JOIN kategori)."""
        conditions = []
        params = []

        if keyword and keyword.strip():
            like_kw = f"%{keyword.strip()}%"
            conditions.append("(b.nama_barang LIKE %s OR k.nama_kategori LIKE %s OR b.satuan LIKE %s)")
            params.extend([like_kw, like_kw, like_kw])

        if id_kategori:
            conditions.append("b.id_kategori = %s")
            params.append(int(id_kategori))

        where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
        query = f"""
            SELECT b.id_barang, b.id_kategori, k.nama_kategori,
                   b.nama_barang, b.satuan, b.stok, b.harga, b.status
            FROM barang b
            INNER JOIN kategori k ON b.id_kategori = k.id_kategori
            {where_clause}
            ORDER BY b.id_barang DESC
        """
        return self.fetch_all(query, tuple(params))

    def get_barang_by_id(self, id_barang):
        """Mengambil satu record barang berdasarkan ID."""
        return self.fetch_one(
            """
            SELECT b.id_barang, b.id_kategori, k.nama_kategori,
                   b.nama_barang, b.satuan, b.stok, b.harga, b.status
            FROM barang b
            INNER JOIN kategori k ON b.id_kategori = k.id_kategori
            WHERE b.id_barang = %s
            """,
            (int(id_barang),),
        )

    def ubah_barang(self):
        """Memperbarui data barang yang dipilih."""
        if not self.__id_barang:
            raise ValueError("Pilih barang yang akan diubah.")
        nama = self.validasi_tidak_kosong(self.__nama_barang, "Nama barang")
        satuan = self.validasi_tidak_kosong(self.__satuan, "Satuan")
        if not self.__id_kategori:
            raise ValueError("Kategori barang wajib dipilih.")

        status_akhir = self.__status or self.tentukan_status_otomatis(self.__stok)
        query = """
            UPDATE barang
            SET id_kategori = %s, nama_barang = %s, satuan = %s,
                stok = %s, harga = %s, status = %s
            WHERE id_barang = %s
        """
        return self.execute_query(
            query,
            (
                self.__id_kategori,
                nama,
                satuan,
                self.__stok,
                self.__harga,
                status_akhir,
                self.__id_barang,
            ),
        )

    def hapus_barang(self, id_barang=None):
        """Menghapus barang jika belum memiliki riwayat transaksi atau opname."""
        target_id = id_barang or self.__id_barang
        if not target_id:
            raise ValueError("Pilih barang yang akan dihapus.")
        try:
            return self.execute_query("DELETE FROM barang WHERE id_barang = %s", (int(target_id),))
        except IntegrityError as err:
            raise ValueError(
                "Barang tidak dapat dihapus karena sudah tercatat pada transaksi pembelian atau stok opname."
            ) from err

    def update_stok(self, id_barang, stok_baru, status=None):
        """Memperbarui jumlah stok barang dan statusnya."""
        stok_int = int(stok_baru)
        if stok_int < 0:
            raise ValueError("Stok barang tidak boleh kurang dari 0.")
        status_akhir = status or self.tentukan_status_otomatis(stok_int)
        return self.execute_query(
            "UPDATE barang SET stok = %s, status = %s WHERE id_barang = %s",
            (stok_int, status_akhir, int(id_barang)),
        )
