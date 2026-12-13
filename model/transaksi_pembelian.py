from model.transaksi_base import TransaksiStok
from model.detail_pembelian import DetailPembelian
from model.barang import Barang


class TransaksiPembelian(TransaksiStok):
    """Subclass TransaksiPembelian yang mewarisi TransaksiStok untuk pembelian/kulaan barang."""

    def __init__(
        self,
        id_pembelian=None,
        tanggal_pembelian=None,
        id_admin=None,
        total_pembelian=0.0,
        keterangan="",
        db=None,
    ):
        super().__init__(
            table_name="transaksi_pembelian",
            id_transaksi=id_pembelian,
            tanggal=tanggal_pembelian,
            id_admin=id_admin,
            keterangan=keterangan,
            db=db,
        )
        self.__total_pembelian = float(total_pembelian)
        self.__daftar_detail = []

    def get_id_pembelian(self):
        return self.get_id_transaksi()

    def set_id_pembelian(self, id_pembelian):
        self.set_id_transaksi(id_pembelian)

    def get_tanggal_pembelian(self):
        return self.get_tanggal()

    def set_tanggal_pembelian(self, tanggal_pembelian):
        self.set_tanggal(tanggal_pembelian)

    def get_total_pembelian(self):
        return self.__total_pembelian

    def set_total_pembelian(self, total_pembelian):
        self.__total_pembelian = float(total_pembelian)

    def get_daftar_detail(self):
        return list(self.__daftar_detail)

    def reset_daftar_detail(self):
        self.__daftar_detail.clear()
        self.__total_pembelian = 0.0

    def tambah_pembelian(self, detail_item):
        """Menambahkan item DetailPembelian ke daftar keranjang transaksi."""
        if not isinstance(detail_item, DetailPembelian):
            raise TypeError("Item harus berupa objek DetailPembelian.")

        # Gabungkan jika barang yang sama dan harga beli sama sudah ada di keranjang
        for existing in self.__daftar_detail:
            if (
                existing.get_id_barang() == detail_item.get_id_barang()
                and existing.get_harga_beli() == detail_item.get_harga_beli()
            ):
                existing.set_jumlah(existing.get_jumlah() + detail_item.get_jumlah())
                self.hitung_total()
                return

        self.__daftar_detail.append(detail_item)
        self.hitung_total()

    def hapus_item_keranjang(self, index):
        """Menghapus item dari keranjang sebelum disimpan."""
        if 0 <= index < len(self.__daftar_detail):
            self.__daftar_detail.pop(index)
            self.hitung_total()

    def hitung_total(self):
        """Menghitung total pembelian dari seluruh detail item."""
        self.__total_pembelian = sum(item.hitung_subtotal() for item in self.__daftar_detail)
        return self.__total_pembelian

    def proses_stok(self, cursor, id_barang, jumlah_tambah):
        """Override method superclass untuk menambah stok barang saat pembelian disimpan."""
        cursor.execute("SELECT stok FROM barang WHERE id_barang = %s", (int(id_barang),))
        row = cursor.fetchone()
        if not row:
            raise ValueError(f"Barang dengan ID {id_barang} tidak ditemukan.")

        stok_baru = int(row["stok"]) + int(jumlah_tambah)
        status_baru = Barang.tentukan_status_otomatis(stok_baru)
        cursor.execute(
            "UPDATE barang SET stok = %s, status = %s WHERE id_barang = %s",
            (stok_baru, status_baru, int(id_barang)),
        )

    def simpan_transaksi(self):
        """Menyimpan header transaksi, detail item, dan menambah stok barang secara atomik."""
        if not self.get_id_admin():
            raise ValueError("Admin transaksi belum ditentukan.")
        if not self.__daftar_detail:
            raise ValueError("Daftar barang pembelian masih kosong.")

        self.hitung_total()
        conn = self._get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                """
                INSERT INTO transaksi_pembelian (id_admin, tanggal_pembelian, total_pembelian, keterangan)
                VALUES (%s, %s, %s, %s)
                """,
                (
                    self.get_id_admin(),
                    self.get_tanggal_pembelian(),
                    self.__total_pembelian,
                    self.get_keterangan(),
                ),
            )
            id_pembelian_baru = cursor.lastrowid
            self.set_id_pembelian(id_pembelian_baru)

            for detail in self.__daftar_detail:
                detail.set_id_pembelian(id_pembelian_baru)
                detail.tambah_detail(cursor=cursor)
                self.proses_stok(cursor, detail.get_id_barang(), detail.get_jumlah())

            conn.commit()
            return id_pembelian_baru
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()

    def tampil_pembelian(self, keyword=""):
        """Menampilkan riwayat transaksi pembelian beserta nama admin."""
        if keyword and keyword.strip():
            like_kw = f"%{keyword.strip()}%"
            return self.fetch_all(
                """
                SELECT tp.id_pembelian, tp.tanggal_pembelian, tp.id_admin,
                       a.nama AS nama_admin, tp.total_pembelian,
                       COALESCE(tp.keterangan, '') AS keterangan,
                       COUNT(dp.id_detail) AS jumlah_item
                FROM transaksi_pembelian tp
                INNER JOIN admin a ON tp.id_admin = a.id_admin
                LEFT JOIN detail_pembelian dp ON tp.id_pembelian = dp.id_pembelian
                WHERE a.nama LIKE %s OR tp.keterangan LIKE %s OR CAST(tp.id_pembelian AS CHAR) LIKE %s
                GROUP BY tp.id_pembelian, tp.tanggal_pembelian, tp.id_admin,
                         a.nama, tp.total_pembelian, tp.keterangan
                ORDER BY tp.id_pembelian DESC
                """,
                (like_kw, like_kw, like_kw),
            )
        return self.fetch_all(
            """
            SELECT tp.id_pembelian, tp.tanggal_pembelian, tp.id_admin,
                   a.nama AS nama_admin, tp.total_pembelian,
                   COALESCE(tp.keterangan, '') AS keterangan,
                   COUNT(dp.id_detail) AS jumlah_item
            FROM transaksi_pembelian tp
            INNER JOIN admin a ON tp.id_admin = a.id_admin
            LEFT JOIN detail_pembelian dp ON tp.id_pembelian = dp.id_pembelian
            GROUP BY tp.id_pembelian, tp.tanggal_pembelian, tp.id_admin,
                     a.nama, tp.total_pembelian, tp.keterangan
            ORDER BY tp.id_pembelian DESC
            """
        )

    def ubah_pembelian(self, id_pembelian, tanggal_pembelian, keterangan):
        """Memperbarui tanggal dan keterangan pada transaksi pembelian."""
        if not id_pembelian:
            raise ValueError("Pilih transaksi pembelian yang akan diubah.")
        tgl = self.validasi_tidak_kosong(tanggal_pembelian, "Tanggal pembelian")
        return self.execute_query(
            """
            UPDATE transaksi_pembelian
            SET tanggal_pembelian = %s, keterangan = %s
            WHERE id_pembelian = %s
            """,
            (tgl, (keterangan or "").strip(), int(id_pembelian)),
        )

    def hapus_pembelian(self, id_pembelian):
        """Menghapus transaksi pembelian dan menarik kembali stok barang yang masuk."""
        if not id_pembelian:
            raise ValueError("Pilih transaksi pembelian yang akan dihapus.")

        conn = self._get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                """
                SELECT dp.id_barang, SUM(dp.jumlah) AS total_jumlah, b.nama_barang, b.stok
                FROM detail_pembelian dp
                INNER JOIN barang b ON dp.id_barang = b.id_barang
                WHERE dp.id_pembelian = %s
                GROUP BY dp.id_barang, b.nama_barang, b.stok
                """,
                (int(id_pembelian),),
            )
            details = cursor.fetchall()

            for item in details:
                stok_baru = int(item["stok"]) - int(item["total_jumlah"])
                if stok_baru < 0:
                    raise ValueError(
                        f"Transaksi tidak dapat dihapus karena stok '{item['nama_barang']}' saat ini tidak mencukupi untuk rollback."
                    )

            for item in details:
                stok_baru = int(item["stok"]) - int(item["total_jumlah"])
                status_baru = Barang.tentukan_status_otomatis(stok_baru)
                cursor.execute(
                    "UPDATE barang SET stok = %s, status = %s WHERE id_barang = %s",
                    (stok_baru, status_baru, item["id_barang"]),
                )

            cursor.execute(
                "DELETE FROM transaksi_pembelian WHERE id_pembelian = %s",
                (int(id_pembelian),),
            )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()
