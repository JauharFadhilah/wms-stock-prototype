import os
from PyQt5 import uic
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtWidgets import QButtonGroup, QHeaderView, QMainWindow, QMessageBox, QTableWidgetItem

from controller.barang_controller import BarangController
from controller.kategori_controller import KategoriController
from controller.pembelian_controller import PembelianController
from controller.stok_opname_controller import StokOpnameController
from model.barang import Barang
from model.kategori import Kategori
from model.stok_opname import StokOpname
from model.transaksi_pembelian import TransaksiPembelian


class MainController(QMainWindow):
    """Controller utama aplikasi yang menghubungkan navigasi dan seluruh modul CRUD."""

    logout_requested = pyqtSignal()

    def __init__(self, admin, db, parent=None):
        super().__init__(parent)
        ui_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "ui", "main_window.ui")
        uic.loadUi(ui_path, self)

        self.__admin = admin
        self.__db = db

        self.lbl_admin_info.setText(
            f"Admin Aktif:\n{self.__admin.get_nama()} ({self.__admin.get_username()})"
        )

        self._setup_navigation()
        self._setup_dashboard_table()

        self.__kategori_ctrl = KategoriController(
            self, db, on_data_changed=self._on_kategori_changed
        )
        self.__barang_ctrl = BarangController(
            self, db, on_data_changed=self._on_barang_changed
        )
        self.__pembelian_ctrl = PembelianController(
            self, db, admin, on_data_changed=self._on_transaksi_changed
        )
        self.__opname_ctrl = StokOpnameController(
            self, db, admin, on_data_changed=self._on_transaksi_changed
        )

        self.btn_refresh_dashboard.clicked.connect(self.load_dashboard)
        self.btn_logout.clicked.connect(self.handle_logout)

        self.load_dashboard()
        self._switch_page(0)

    def _setup_navigation(self):
        self.__nav_group = QButtonGroup(self)
        self.__nav_group.setExclusive(True)
        nav_buttons = [
            (self.btn_nav_dashboard, 0),
            (self.btn_nav_kategori, 1),
            (self.btn_nav_barang, 2),
            (self.btn_nav_pembelian, 3),
            (self.btn_nav_opname, 4),
        ]
        for btn, idx in nav_buttons:
            self.__nav_group.addButton(btn, idx)
            btn.clicked.connect(lambda _checked, page_idx=idx: self._switch_page(page_idx))

    def _switch_page(self, index):
        self.stacked_widget.setCurrentIndex(index)
        btn = self.__nav_group.button(index)
        if btn:
            btn.setChecked(True)
        if index == 0:
            self.load_dashboard()

    def _setup_dashboard_table(self):
        header = self.tbl_stok_menipis.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)

    def load_dashboard(self):
        try:
            kategori_list = Kategori(db=self.__db).tampil_kategori()
            barang_list = Barang(db=self.__db).tampil_barang()
            pembelian_list = TransaksiPembelian(db=self.__db).tampil_pembelian()
            opname_list = StokOpname(db=self.__db).tampil_opname()

            self.lbl_total_kategori.setText(str(len(kategori_list)))
            self.lbl_total_barang.setText(str(len(barang_list)))
            self.lbl_total_pembelian_count.setText(str(len(pembelian_list)))
            self.lbl_total_opname.setText(str(len(opname_list)))

            menipis = [b for b in barang_list if int(b["stok"]) <= 10]
            self.tbl_stok_menipis.setRowCount(len(menipis))
            for r_idx, row in enumerate(menipis):
                id_item = QTableWidgetItem(str(row["id_barang"]))
                id_item.setTextAlignment(Qt.AlignCenter)
                stok_item = QTableWidgetItem(str(row["stok"]))
                stok_item.setTextAlignment(Qt.AlignCenter)
                status_item = QTableWidgetItem(row["status"])
                status_item.setTextAlignment(Qt.AlignCenter)

                self.tbl_stok_menipis.setItem(r_idx, 0, id_item)
                self.tbl_stok_menipis.setItem(r_idx, 1, QTableWidgetItem(row["nama_barang"]))
                self.tbl_stok_menipis.setItem(r_idx, 2, QTableWidgetItem(row["nama_kategori"]))
                self.tbl_stok_menipis.setItem(r_idx, 3, QTableWidgetItem(row["satuan"]))
                self.tbl_stok_menipis.setItem(r_idx, 4, stok_item)
                self.tbl_stok_menipis.setItem(r_idx, 5, status_item)
        except Exception as err:
            QMessageBox.critical(self, "Kesalahan", f"Gagal memuat dashboard: {err}")

    def _on_kategori_changed(self):
        self.__barang_ctrl.load_kategori_options()
        self.__barang_ctrl.load_data()
        self.load_dashboard()

    def _on_barang_changed(self):
        self.__pembelian_ctrl.load_barang_options()
        self.__opname_ctrl.load_barang_options()
        self.load_dashboard()

    def _on_transaksi_changed(self):
        self.__barang_ctrl.load_data()
        self.__pembelian_ctrl.load_barang_options()
        self.__opname_ctrl.load_barang_options()
        self.load_dashboard()

    def handle_logout(self):
        konfirmasi = QMessageBox.question(
            self,
            "Konfirmasi Logout",
            "Apakah Anda yakin ingin keluar dari sesi Admin ini?",
            QMessageBox.Yes | QMessageBox.No,
        )
        if konfirmasi == QMessageBox.Yes:
            self.__admin.logout()
            self.logout_requested.emit()
            self.close()
