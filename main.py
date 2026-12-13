import sys
from PyQt5.QtWidgets import QApplication, QDialog, QMessageBox

from controller.login_controller import LoginController
from controller.main_controller import MainController
from model.database import Database


class ManajemenStokApp:

    def __init__(self):
        self.__app = QApplication(sys.argv)
        self.__db = Database()
        self.__main_window = None

    def run(self):
        try:
            self.__db.connect()
        except Exception as err:
            QMessageBox.critical(
                None,
                "Koneksi MySQL Gagal",
                f"{err}\n\nPastikan MySQL berjalan dan database 'db_manajemen_stok' sudah dibuat (lihat database/schema.sql).",
            )
            return 1

        while True:
            login_dialog = LoginController(db=self.__db)
            if login_dialog.exec_() != QDialog.Accepted:
                break

            admin_aktif = login_dialog.get_admin()
            logout_flag = {"relauch": False}

            self.__main_window = MainController(admin=admin_aktif, db=self.__db)

            def _on_logout():
                logout_flag["relauch"] = True

            self.__main_window.logout_requested.connect(_on_logout)
            self.__main_window.show()
            self.__app.exec_()

            if not logout_flag["relauch"]:
                break

        self.__db.close()
        return 0


if __name__ == "__main__":
    aplikasi = ManajemenStokApp()
    sys.exit(aplikasi.run())
