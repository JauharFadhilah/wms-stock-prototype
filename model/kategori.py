from mysql.connector import IntegrityError
from model.base_model import BaseModel


class Kategori(BaseModel):
    """Model Kategori barang dengan enkapsulasi atribut dan operasi CRUD."""

    def __init__(self, id_kategori=None, nama_kategori="", keterangan="", db=None):
        super().__init__(table_name="kategori", db=db)
        self.__id_kategori = id_kategori
        self.__nama_kategori = nama_kategori
        self.__keterangan = keterangan

    def get_id_kategori(self):
        return self.__id_kategori

    def set_id_kategori(self, id_kategori):
        self.__id_kategori = id_kategori

    def get_nama_kategori(self):
        return self.__nama_kategori

    def set_nama_kategori(self, nama_kategori):
        self.__nama_kategori = self.validasi_tidak_kosong(nama_kategori, "Nama kategori")

    def get_keterangan(self):
        return self.__keterangan

    def set_keterangan(self, keterangan):
        self.__keterangan = (keterangan or "").strip()

    def tambah_kategori(self):
        """Menyimpan kategori baru ke database."""
        nama = self.validasi_tidak_kosong(self.__nama_kategori, "Nama kategori")
        query = "INSERT INTO kategori (nama_kategori, keterangan) VALUES (%s, %s)"
        try:
            new_id = self.execute_query(query, (nama, self.__keterangan))
            self.__id_kategori = new_id
            return new_id
        except IntegrityError as err:
            raise ValueError(f"Kategori '{nama}' sudah terdaftar.") from err

    def ubah_kategori(self):
        """Memperbarui data kategori yang dipilih."""
        if not self.__id_kategori:
            raise ValueError("Pilih kategori yang akan diubah.")
        nama = self.validasi_tidak_kosong(self.__nama_kategori, "Nama kategori")
        query = "UPDATE kategori SET nama_kategori = %s, keterangan = %s WHERE id_kategori = %s"
        try:
            return self.execute_query(query, (nama, self.__keterangan, self.__id_kategori))
        except IntegrityError as err:
            raise ValueError(f"Nama kategori '{nama}' sudah digunakan.") from err

    def hapus_kategori(self, id_kategori=None):
        """Menghapus kategori berdasarkan ID jika tidak sedang dipakai oleh barang."""
        target_id = id_kategori or self.__id_kategori
        if not target_id:
            raise ValueError("Pilih kategori yang akan dihapus.")
        query = "DELETE FROM kategori WHERE id_kategori = %s"
        try:
            return self.execute_query(query, (target_id,))
        except IntegrityError as err:
            raise ValueError(
                "Kategori tidak dapat dihapus karena masih digunakan oleh data barang."
            ) from err

    def tampil_kategori(self, keyword=""):
        """Mengambil daftar kategori dari database, mendukung pencarian."""
        if keyword and keyword.strip():
            like_kw = f"%{keyword.strip()}%"
            return self.fetch_all(
                """
                SELECT id_kategori, nama_kategori, COALESCE(keterangan, '') AS keterangan
                FROM kategori
                WHERE nama_kategori LIKE %s OR keterangan LIKE %s
                ORDER BY id_kategori DESC
                """,
                (like_kw, like_kw),
            )
        return self.fetch_all(
            """
            SELECT id_kategori, nama_kategori, COALESCE(keterangan, '') AS keterangan
            FROM kategori
            ORDER BY id_kategori DESC
            """
        )
