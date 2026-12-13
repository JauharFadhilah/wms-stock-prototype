from model.base_model import BaseModel
from model.barang import Barang


class DetailPembelian(BaseModel):
    """Model DetailPembelian yang berelasi dengan TransaksiPembelian dan Barang."""

    def __init__(
        self,
        id_detail=None,
        id_pembelian=None,
        id_barang=None,
        nama_barang="",
        jumlah=0,
        harga_beli=0.0,
        subtotal=0.0,
        db=None,
    ):
        super().__init__(table_name="detail_pembelian", db=db)
        self.__id_detail = id_detail
        self.__id_pembelian = id_pembelian
        self.__id_barang = id_barang
        self.__nama_barang = nama_barang
        self.__jumlah = int(jumlah)
        self.__harga_beli = float(harga_beli)
        self.__subtotal = float(subtotal) if subtotal else self.hitung_subtotal()

    def get_id_detail(self):
        return self.__id_detail

    def set_id_detail(self, id_detail):
        self.__id_detail = id_detail

    def get_id_pembelian(self):
        return self.__id_pembelian

    def set_id_pembelian(self, id_pembelian):
        self.__id_pembelian = int(id_pembelian)

    def get_id_barang(self):
        return self.__id_barang

    def set_id_barang(self, id_barang):
        if not id_barang:
            raise ValueError("Barang wajib dipilih.")
        self.__id_barang = int(id_barang)

    def get_nama_barang(self):
        return self.__nama_barang

    def set_nama_barang(self, nama_barang):
        self.__nama_barang = nama_barang

    def get_jumlah(self):
        return self.__jumlah

    def set_jumlah(self, jumlah):
        nilai = int(jumlah)
        if nilai <= 0:
            raise ValueError("Jumlah pembelian harus lebih dari 0.")
        self.__jumlah = nilai
        self.hitung_subtotal()

    def get_harga_beli(self):
        return self.__harga_beli

    def set_harga_beli(self, harga_beli):
        nilai = float(harga_beli)
        if nilai < 0:
            raise ValueError("Harga beli tidak boleh negatif.")
        self.__harga_beli = nilai
        self.hitung_subtotal()

    def get_subtotal(self):
        return self.__subtotal

    def hitung_subtotal(self):
        """Menghitung subtotal item (jumlah x harga_beli)."""
        self.__subtotal = float(self.__jumlah) * float(self.__harga_beli)
        return self.__subtotal

    def tambah_detail(self, cursor=None):
        """Menyimpan detail pembelian ke database."""
        if not self.__id_pembelian:
            raise ValueError("ID pembelian wajib diisi.")
        if not self.__id_barang:
            raise ValueError("Barang wajib dipilih.")
        if self.__jumlah <= 0:
            raise ValueError("Jumlah pembelian harus lebih dari 0.")

        self.hitung_subtotal()
        query = """
            INSERT INTO detail_pembelian (id_pembelian, id_barang, jumlah, harga_beli, subtotal)
            VALUES (%s, %s, %s, %s, %s)
        """
        params = (
            self.__id_pembelian,
            self.__id_barang,
            self.__jumlah,
            self.__harga_beli,
            self.__subtotal,
        )
        if cursor is not None:
            cursor.execute(query, params)
            self.__id_detail = cursor.lastrowid
            return self.__id_detail

        self.__id_detail = self.execute_query(query, params)
        return self.__id_detail

    def tampil_detail_by_pembelian(self, id_pembelian):
        """Menampilkan seluruh detail item untuk suatu transaksi pembelian."""
        return self.fetch_all(
            """
            SELECT dp.id_detail, dp.id_pembelian, dp.id_barang,
                   b.nama_barang, b.satuan, dp.jumlah, dp.harga_beli, dp.subtotal
            FROM detail_pembelian dp
            INNER JOIN barang b ON dp.id_barang = b.id_barang
            WHERE dp.id_pembelian = %s
            ORDER BY dp.id_detail ASC
            """,
            (int(id_pembelian),),
        )

    def ubah_detail(self, id_detail, jumlah_baru, harga_beli_baru):
        """Mengubah jumlah/harga item detail dan menyinkronkan stok barang serta total transaksi."""
        jumlah_baru = int(jumlah_baru)
        harga_beli_baru = float(harga_beli_baru)
        if jumlah_baru <= 0:
            raise ValueError("Jumlah pembelian harus lebih dari 0.")
        if harga_beli_baru < 0:
            raise ValueError("Harga beli tidak boleh negatif.")

        conn = self._get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                """
                SELECT dp.id_detail, dp.id_pembelian, dp.id_barang, dp.jumlah, b.stok
                FROM detail_pembelian dp
                INNER JOIN barang b ON dp.id_barang = b.id_barang
                WHERE dp.id_detail = %s
                """,
                (int(id_detail),),
            )
            row = cursor.fetchone()
            if not row:
                raise ValueError("Data detail pembelian tidak ditemukan.")

            selisih_jumlah = jumlah_baru - int(row["jumlah"])
            stok_baru = int(row["stok"]) + selisih_jumlah
            if stok_baru < 0:
                raise ValueError(
                    "Perubahan jumlah gagal karena stok barang saat ini tidak mencukupi untuk pengurangan."
                )

            subtotal_baru = jumlah_baru * harga_beli_baru
            cursor.execute(
                """
                UPDATE detail_pembelian
                SET jumlah = %s, harga_beli = %s, subtotal = %s
                WHERE id_detail = %s
                """,
                (jumlah_baru, harga_beli_baru, subtotal_baru, int(id_detail)),
            )

            status_baru = Barang.tentukan_status_otomatis(stok_baru)
            cursor.execute(
                "UPDATE barang SET stok = %s, status = %s WHERE id_barang = %s",
                (stok_baru, status_baru, row["id_barang"]),
            )

            cursor.execute(
                """
                UPDATE transaksi_pembelian
                SET total_pembelian = (
                    SELECT COALESCE(SUM(subtotal), 0)
                    FROM detail_pembelian
                    WHERE id_pembelian = %s
                )
                WHERE id_pembelian = %s
                """,
                (row["id_pembelian"], row["id_pembelian"]),
            )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()

    def hapus_detail(self, id_detail):
        """Menghapus satu baris detail pembelian, menarik kembali stok, dan memperbarui total."""
        conn = self._get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                """
                SELECT dp.id_detail, dp.id_pembelian, dp.id_barang, dp.jumlah, b.stok
                FROM detail_pembelian dp
                INNER JOIN barang b ON dp.id_barang = b.id_barang
                WHERE dp.id_detail = %s
                """,
                (int(id_detail),),
            )
            row = cursor.fetchone()
            if not row:
                raise ValueError("Data detail pembelian tidak ditemukan.")

            stok_baru = int(row["stok"]) - int(row["jumlah"])
            if stok_baru < 0:
                raise ValueError(
                    "Detail pembelian tidak dapat dihapus karena stok barang saat ini sudah terpakai."
                )

            cursor.execute("DELETE FROM detail_pembelian WHERE id_detail = %s", (int(id_detail),))

            status_baru = Barang.tentukan_status_otomatis(stok_baru)
            cursor.execute(
                "UPDATE barang SET stok = %s, status = %s WHERE id_barang = %s",
                (stok_baru, status_baru, row["id_barang"]),
            )

            cursor.execute(
                """
                UPDATE transaksi_pembelian
                SET total_pembelian = (
                    SELECT COALESCE(SUM(subtotal), 0)
                    FROM detail_pembelian
                    WHERE id_pembelian = %s
                )
                WHERE id_pembelian = %s
                """,
                (row["id_pembelian"], row["id_pembelian"]),
            )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()
