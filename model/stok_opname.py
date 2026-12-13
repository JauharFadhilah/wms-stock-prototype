from model.transaksi_base import TransaksiStok
from model.barang import Barang


class StokOpname(TransaksiStok):
    """Subclass StokOpname yang mewarisi TransaksiStok untuk rekonsiliasi stok catatan dan fisik."""

    def __init__(
        self,
        id_opname=None,
        tanggal_opname=None,
        id_admin=None,
        id_barang=None,
        stok_sistem=0,
        stok_fisik=0,
        selisih=0,
        catatan="",
        db=None,
    ):
        super().__init__(
            table_name="stok_opname",
            id_transaksi=id_opname,
            tanggal=tanggal_opname,
            id_admin=id_admin,
            keterangan=catatan,
            db=db,
        )
        self.__id_barang = id_barang
        self.__stok_sistem = int(stok_sistem)
        self.__stok_fisik = int(stok_fisik)
        self.__selisih = int(selisih)
        self.__catatan = (catatan or "").strip()

    def get_id_opname(self):
        return self.get_id_transaksi()

    def set_id_opname(self, id_opname):
        self.set_id_transaksi(id_opname)

    def get_tanggal_opname(self):
        return self.get_tanggal()

    def set_tanggal_opname(self, tanggal_opname):
        self.set_tanggal(tanggal_opname)

    def get_id_barang(self):
        return self.__id_barang

    def set_id_barang(self, id_barang):
        if not id_barang:
            raise ValueError("Barang wajib dipilih.")
        self.__id_barang = int(id_barang)

    def get_stok_sistem(self):
        return self.__stok_sistem

    def set_stok_sistem(self, stok_sistem):
        self.__stok_sistem = int(stok_sistem)

    def get_stok_fisik(self):
        return self.__stok_fisik

    def set_stok_fisik(self, stok_fisik):
        nilai = int(stok_fisik)
        if nilai < 0:
            raise ValueError("Stok fisik di lapangan tidak boleh kurang dari 0.")
        self.__stok_fisik = nilai
        self.hitung_selisih()

    def get_selisih(self):
        return self.__selisih

    def get_catatan(self):
        return self.__catatan

    def set_catatan(self, catatan):
        self.__catatan = (catatan or "").strip()
        self.set_keterangan(self.__catatan)

    def hitung_selisih(self):
        """Menghitung selisih antara stok fisik lapangan dan stok catatan sistem."""
        self.__selisih = int(self.__stok_fisik) - int(self.__stok_sistem)
        return self.__selisih

    def buat_opname(self, id_admin, id_barang, tanggal_opname, stok_sistem, stok_fisik, catatan=""):
        """Mengisi seluruh atribut opname melalui setter dan menghitung selisih."""
        self.set_id_admin(id_admin)
        self.set_id_barang(id_barang)
        self.set_tanggal_opname(tanggal_opname)
        self.set_stok_sistem(stok_sistem)
        self.set_stok_fisik(stok_fisik)
        self.set_catatan(catatan)
        return self.hitung_selisih()

    def proses_stok(self, cursor, id_barang, stok_fisik_baru):
        """Override method superclass untuk menyesuaikan stok barang sesuai hasil opname fisik."""
        stok_int = int(stok_fisik_baru)
        if stok_int < 0:
            raise ValueError("Stok barang tidak boleh kurang dari 0.")
        status_baru = Barang.tentukan_status_otomatis(stok_int)
        cursor.execute(
            "UPDATE barang SET stok = %s, status = %s WHERE id_barang = %s",
            (stok_int, status_baru, int(id_barang)),
        )

    def sesuaikan_stok(self, cursor):
        """Menyelaraskan stok di tabel barang dengan stok fisik hasil opname."""
        self.proses_stok(cursor, self.__id_barang, self.__stok_fisik)

    def simpan_opname(self):
        """Menyimpan hasil stok opname dan menyesuaikan stok barang jika ada perbedaan."""
        if not self.get_id_admin():
            raise ValueError("Admin opname belum ditentukan.")
        if not self.__id_barang:
            raise ValueError("Barang wajib dipilih.")

        self.hitung_selisih()
        if self.__selisih != 0 and not self.__catatan:
            raise ValueError(
                "Terdapat selisih stok! Wajib mengisi catatan (misal: Hilang, Rusak, atau Expired)."
            )

        catatan_simpan = self.__catatan if self.__catatan else "Sesuai (tidak ada selisih)"
        conn = self._get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                """
                INSERT INTO stok_opname
                    (id_admin, id_barang, tanggal_opname, stok_sistem, stok_fisik, selisih, catatan)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    self.get_id_admin(),
                    self.__id_barang,
                    self.get_tanggal_opname(),
                    self.__stok_sistem,
                    self.__stok_fisik,
                    self.__selisih,
                    catatan_simpan,
                ),
            )
            self.set_id_opname(cursor.lastrowid)
            if self.__selisih != 0:
                self.sesuaikan_stok(cursor)
            conn.commit()
            return self.get_id_opname()
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()

    def tampil_opname(self, keyword=""):
        """Menampilkan riwayat stok opname beserta nama barang dan nama admin."""
        if keyword and keyword.strip():
            like_kw = f"%{keyword.strip()}%"
            return self.fetch_all(
                """
                SELECT so.id_opname, so.tanggal_opname, so.id_admin, a.nama AS nama_admin,
                       so.id_barang, b.nama_barang, b.satuan,
                       so.stok_sistem, so.stok_fisik, so.selisih,
                       COALESCE(so.catatan, '') AS catatan
                FROM stok_opname so
                INNER JOIN barang b ON so.id_barang = b.id_barang
                INNER JOIN admin a ON so.id_admin = a.id_admin
                WHERE b.nama_barang LIKE %s OR so.catatan LIKE %s OR a.nama LIKE %s
                ORDER BY so.id_opname DESC
                """,
                (like_kw, like_kw, like_kw),
            )
        return self.fetch_all(
            """
            SELECT so.id_opname, so.tanggal_opname, so.id_admin, a.nama AS nama_admin,
                   so.id_barang, b.nama_barang, b.satuan,
                   so.stok_sistem, so.stok_fisik, so.selisih,
                   COALESCE(so.catatan, '') AS catatan
            FROM stok_opname so
            INNER JOIN barang b ON so.id_barang = b.id_barang
            INNER JOIN admin a ON so.id_admin = a.id_admin
            ORDER BY so.id_opname DESC
            """
        )

    def ubah_opname(self, id_opname, stok_fisik_baru, catatan_baru, tanggal_opname=None):
        """Memperbarui data stok opname yang dipilih dan menyesuaikan stok barang."""
        if not id_opname:
            raise ValueError("Pilih data stok opname yang akan diubah.")
        stok_fisik_baru = int(stok_fisik_baru)
        if stok_fisik_baru < 0:
            raise ValueError("Stok fisik tidak boleh bernilai negatif.")

        conn = self._get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                """
                SELECT so.id_opname, so.id_barang, so.tanggal_opname, so.stok_sistem,
                       so.stok_fisik, b.stok AS stok_barang_sekarang
                FROM stok_opname so
                INNER JOIN barang b ON so.id_barang = b.id_barang
                WHERE so.id_opname = %s
                """,
                (int(id_opname),),
            )
            row = cursor.fetchone()
            if not row:
                raise ValueError("Data stok opname tidak ditemukan.")

            selisih_baru = stok_fisik_baru - int(row["stok_sistem"])
            catatan_bersih = (catatan_baru or "").strip()
            if selisih_baru != 0 and not catatan_bersih:
                raise ValueError(
                    "Terdapat selisih stok! Wajib mengisi catatan (misal: Hilang, Rusak, atau Expired)."
                )
            if not catatan_bersih:
                catatan_bersih = "Sesuai (tidak ada selisih)"

            delta_fisik = stok_fisik_baru - int(row["stok_fisik"])
            stok_barang_baru = int(row["stok_barang_sekarang"]) + delta_fisik
            if stok_barang_baru < 0:
                raise ValueError(
                    "Perubahan opname gagal karena stok barang saat ini akan menjadi negatif."
                )

            tgl_pakai = (tanggal_opname or "").strip() or row["tanggal_opname"]
            cursor.execute(
                """
                UPDATE stok_opname
                SET tanggal_opname = %s, stok_fisik = %s, selisih = %s, catatan = %s
                WHERE id_opname = %s
                """,
                (tgl_pakai, stok_fisik_baru, selisih_baru, catatan_bersih, int(id_opname)),
            )

            self.proses_stok(cursor, row["id_barang"], stok_barang_baru)
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()

    def hapus_opname(self, id_opname, rollback_stok=True):
        """Menghapus catatan stok opname dan (opsional) mengembalikan selisih stok barang."""
        if not id_opname:
            raise ValueError("Pilih data stok opname yang akan dihapus.")

        conn = self._get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                """
                SELECT so.id_opname, so.id_barang, so.selisih, b.stok AS stok_barang_sekarang
                FROM stok_opname so
                INNER JOIN barang b ON so.id_barang = b.id_barang
                WHERE so.id_opname = %s
                """,
                (int(id_opname),),
            )
            row = cursor.fetchone()
            if not row:
                raise ValueError("Data stok opname tidak ditemukan.")

            if rollback_stok and int(row["selisih"]) != 0:
                stok_kembali = int(row["stok_barang_sekarang"]) - int(row["selisih"])
                if stok_kembali < 0:
                    raise ValueError(
                        "Opname tidak dapat di-rollback karena stok barang saat ini akan menjadi negatif."
                    )
                self.proses_stok(cursor, row["id_barang"], stok_kembali)

            cursor.execute("DELETE FROM stok_opname WHERE id_opname = %s", (int(id_opname),))
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()
