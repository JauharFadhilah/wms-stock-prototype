from model.base_model import BaseModel


class User(BaseModel):
    """Superclass User dengan enkapsulasi data pengguna dan verifikasi kredensial."""

    def __init__(self, id_user=None, nama="", username="", password="", db=None):
        super().__init__(table_name="admin", db=db)
        self.__id_user = id_user
        self.__nama = nama
        self.__username = username
        self.__password = password

    def get_id_user(self):
        return self.__id_user

    def set_id_user(self, id_user):
        self.__id_user = id_user

    def get_nama(self):
        return self.__nama

    def set_nama(self, nama):
        self.__nama = self.validasi_tidak_kosong(nama, "Nama")

    def get_username(self):
        return self.__username

    def set_username(self, username):
        self.__username = self.validasi_tidak_kosong(username, "Username")

    def get_password(self):
        return self.__password

    def set_password(self, password):
        self.__password = self.validasi_tidak_kosong(password, "Password")

    def verifikasi_password(self, input_password):
        """Membandingkan password input dengan password yang tersimpan."""
        return self.__password == input_password

    def login(self, username, password):
        """Method dasar login yang akan dioverride oleh subclass."""
        raise NotImplementedError("Subclass harus mengimplementasikan method login().")

    def logout(self):
        """Mengosongkan data sesi pengguna."""
        self.__id_user = None
        self.__nama = ""
        self.__username = ""
        self.__password = ""
