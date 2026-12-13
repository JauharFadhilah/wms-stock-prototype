from model.user import User


class Admin(User):
    """Subclass Admin yang mewarisi User untuk mengelola sistem manajemen stok."""

    def __init__(self, id_admin=None, nama="", username="", password="", db=None):
        super().__init__(id_user=id_admin, nama=nama, username=username, password=password, db=db)
        self.__id_admin = id_admin

    def get_id_admin(self):
        return self.__id_admin

    def set_id_admin(self, id_admin):
        self.__id_admin = id_admin
        self.set_id_user(id_admin)

    def login(self, username, password):
        """Memvalidasi kredensial Admin terhadap tabel admin di MySQL."""
        uname = self.validasi_tidak_kosong(username, "Username")
        pwd = self.validasi_tidak_kosong(password, "Password")

        row = self.fetch_one(
            "SELECT id_admin, nama, username, password FROM admin WHERE username = %s",
            (uname,),
        )
        if not row:
            return False

        self.set_password(row["password"])
        if not self.verifikasi_password(pwd):
            self.logout()
            return False

        self.set_id_admin(row["id_admin"])
        self.set_nama(row["nama"])
        self.set_username(row["username"])
        return True

    def logout(self):
        """Mengakhiri sesi Admin."""
        super().logout()
        self.__id_admin = None

    def kelola_barang(self):
        """Mengembalikan objek model Barang untuk dikelola oleh Admin."""
        from model.barang import Barang
        return Barang(db=self.get_db())

    def kelola_pembelian(self):
        """Mengembalikan objek model TransaksiPembelian untuk dikelola oleh Admin."""
        from model.transaksi_pembelian import TransaksiPembelian
        return TransaksiPembelian(id_admin=self.__id_admin, db=self.get_db())

    def kelola_stok_opname(self):
        """Mengembalikan objek model StokOpname untuk dikelola oleh Admin."""
        from model.stok_opname import StokOpname
        return StokOpname(id_admin=self.__id_admin, db=self.get_db())
