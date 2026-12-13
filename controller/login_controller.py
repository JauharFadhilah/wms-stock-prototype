import os
from PyQt5 import uic
from PyQt5.QtWidgets import QDialog, QMessageBox
from model.admin import Admin


class LoginController(QDialog):
    """Controller untuk halaman login Admin (ui/login.ui)."""

    def __init__(self, db=None, parent=None):
        super().__init__(parent)
        ui_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "ui", "login.ui")
        uic.loadUi(ui_path, self)

        self.__admin = Admin(db=db)
        self.btn_login.clicked.connect(self.handle_login)
        self.btn_keluar.clicked.connect(self.reject)
        self.input_password.returnPressed.connect(self.handle_login)
        self.input_username.returnPressed.connect(self.input_password.setFocus)

    def get_admin(self):
        return self.__admin

    def handle_login(self):
        username = self.input_username.text().strip()
        password = self.input_password.text()

        try:
            berhasil = self.__admin.login(username, password)
            if not berhasil:
                QMessageBox.warning(
                    self,
                    "Login Gagal",
                    "Username atau password salah. Silakan coba lagi.",
                )
                self.input_password.clear()
                self.input_password.setFocus()
                return

            self.accept()
        except ValueError as err:
            QMessageBox.warning(self, "Validasi", str(err))
        except Exception as err:
            QMessageBox.critical(self, "Kesalahan Database", str(err))
