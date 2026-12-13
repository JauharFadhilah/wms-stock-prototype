from datetime import date
from model.base_model import BaseModel


class TransaksiStok(BaseModel):
    """Superclass untuk aktivitas/transaksi yang memengaruhi stok barang."""

    def __init__(
        self,
        table_name="",
        id_transaksi=None,
        tanggal=None,
        id_admin=None,
        keterangan="",
        db=None,
    ):
        super().__init__(table_name=table_name, db=db)
        self.__id_transaksi = id_transaksi
        self.__tanggal = tanggal or date.today().strftime("%Y-%m-%d")
        self.__id_admin = id_admin
        self.__keterangan = keterangan or ""

    def get_id_transaksi(self):
        return self.__id_transaksi

    def set_id_transaksi(self, id_transaksi):
        self.__id_transaksi = id_transaksi

    def get_tanggal(self):
        return self.__tanggal

    def set_tanggal(self, tanggal):
        self.__tanggal = self.validasi_tidak_kosong(tanggal, "Tanggal transaksi")

    def get_id_admin(self):
        return self.__id_admin

    def set_id_admin(self, id_admin):
        if not id_admin:
            raise ValueError("ID Admin wajib diisi.")
        self.__id_admin = int(id_admin)

    def get_keterangan(self):
        return self.__keterangan

    def set_keterangan(self, keterangan):
        self.__keterangan = (keterangan or "").strip()

    def proses_stok(self, *args, **kwargs):
        """Method polimorfik untuk memperbarui stok barang pada subclass."""
        raise NotImplementedError("Subclass wajib mengimplementasikan method proses_stok().")
