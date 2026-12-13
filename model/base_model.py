from model.database import Database


class BaseModel:
    """Superclass dasar untuk seluruh kelas model dengan enkapsulasi akses database."""

    def __init__(self, table_name="", db=None):
        self._db = db if db is not None else Database()
        self._table_name = table_name

    def get_db(self):
        return self._db

    def set_db(self, db):
        self._db = db

    def get_table_name(self):
        return self._table_name

    def set_table_name(self, table_name):
        self._table_name = table_name

    def _get_connection(self):
        return self._db.get_connection()

    def fetch_all(self, query, params=None):
        """Menjalankan query SELECT dan mengembalikan list dict."""
        conn = self._get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(query, params or ())
            return cursor.fetchall()
        finally:
            cursor.close()

    def fetch_one(self, query, params=None):
        """Menjalankan query SELECT dan mengembalikan satu baris dict."""
        conn = self._get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(query, params or ())
            return cursor.fetchone()
        finally:
            cursor.close()

    def execute_query(self, query, params=None):
        """Menjalankan query INSERT/UPDATE/DELETE dengan commit otomatis."""
        conn = self._get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(query, params or ())
            conn.commit()
            return cursor.lastrowid if cursor.lastrowid else cursor.rowcount
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()

    @staticmethod
    def validasi_tidak_kosong(nilai, nama_field):
        """Memastikan nilai teks tidak kosong."""
        if nilai is None or str(nilai).strip() == "":
            raise ValueError(f"{nama_field} tidak boleh kosong.")
        return str(nilai).strip()
