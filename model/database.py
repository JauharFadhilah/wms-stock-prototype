import mysql.connector
from mysql.connector import Error


class Database:
    """Mengelola koneksi ke database MySQL dengan enkapsulasi atribut koneksi."""

    def __init__(
        self,
        host="localhost",
        port=3306,
        user="root",
        password="",
        database="db_manajemen_stok",
    ):
        self.__host = host
        self.__port = port
        self.__user = user
        self.__password = password
        self.__database = database
        self.__connection = None

    def get_host(self):
        return self.__host

    def set_host(self, host):
        self.__host = host

    def get_database_name(self):
        return self.__database

    def set_database_name(self, database):
        self.__database = database

    def connect(self):
        """Membuka atau mengembalikan koneksi MySQL yang aktif."""
        try:
            if self.__connection is not None and self.__connection.is_connected():
                return self.__connection

            self.__connection = mysql.connector.connect(
                host=self.__host,
                port=self.__port,
                user=self.__user,
                password=self.__password,
                database=self.__database,
                autocommit=False,
                use_pure=True,
            )
            return self.__connection
        except Error as err:
            raise ConnectionError(f"Gagal terhubung ke MySQL ({self.__database}): {err}") from err

    def get_connection(self):
        """Mengakses objek koneksi melalui method kelas."""
        return self.connect()

    def close(self):
        """Menutup koneksi MySQL jika masih terbuka."""
        if self.__connection is not None and self.__connection.is_connected():
            self.__connection.close()
            self.__connection = None
