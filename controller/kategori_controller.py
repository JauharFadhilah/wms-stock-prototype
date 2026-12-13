from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QHeaderView, QMessageBox, QTableWidgetItem
from model.kategori import Kategori


class KategoriController:
    """Controller CRUD untuk data Kategori pada halaman Kategori."""

    def __init__(self, ui, db, on_data_changed=None):
        self.__ui = ui
        self.__model = Kategori(db=db)
        self.__selected_id = None
        self.__on_data_changed = on_data_changed

        self._setup_table()
        self._connect_signals()
        self.load_data()

    def _setup_table(self):
        header = self.__ui.tbl_kategori.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.Stretch)

    def _connect_signals(self):
        self.__ui.btn_kategori_tambah.clicked.connect(self.tambah_data)
        self.__ui.btn_kategori_ubah.clicked.connect(self.ubah_data)
        self.__ui.btn_kategori_hapus.clicked.connect(self.hapus_data)
        self.__ui.btn_kategori_reset.clicked.connect(self.reset_form)
        self.__ui.input_kategori_cari.textChanged.connect(self.load_data)
        self.__ui.tbl_kategori.cellClicked.connect(self.pilih_baris)

    def load_data(self):
        keyword = self.__ui.input_kategori_cari.text()
        try:
            rows = self.__model.tampil_kategori(keyword=keyword)
        except Exception as err:
            QMessageBox.critical(self.__ui, "Kesalahan", f"Gagal memuat data kategori: {err}")
            return

        table = self.__ui.tbl_kategori
        table.setRowCount(len(rows))
        for r_idx, row in enumerate(rows):
            id_item = QTableWidgetItem(str(row["id_kategori"]))
            id_item.setTextAlignment(Qt.AlignCenter)
            table.setItem(r_idx, 0, id_item)
            table.setItem(r_idx, 1, QTableWidgetItem(row["nama_kategori"]))
            table.setItem(r_idx, 2, QTableWidgetItem(row["keterangan"]))

    def pilih_baris(self, row, _col):
        table = self.__ui.tbl_kategori
        self.__selected_id = int(table.item(row, 0).text())
        self.__ui.input_kategori_nama.setText(table.item(row, 1).text())
        self.__ui.input_kategori_keterangan.setText(table.item(row, 2).text())

    def tambah_data(self):
        try:
            self.__model.set_nama_kategori(self.__ui.input_kategori_nama.text())
            self.__model.set_keterangan(self.__ui.input_kategori_keterangan.text())
            self.__model.tambah_kategori()
            QMessageBox.information(self.__ui, "Berhasil", "Kategori baru berhasil ditambahkan.")
            self.reset_form()
            self.load_data()
            if self.__on_data_changed:
                self.__on_data_changed()
        except ValueError as err:
            QMessageBox.warning(self.__ui, "Validasi", str(err))
        except Exception as err:
            QMessageBox.critical(self.__ui, "Kesalahan", str(err))

    def ubah_data(self):
        if not self.__selected_id:
            QMessageBox.warning(self.__ui, "Peringatan", "Pilih kategori pada tabel terlebih dahulu.")
            return
        try:
            self.__model.set_id_kategori(self.__selected_id)
            self.__model.set_nama_kategori(self.__ui.input_kategori_nama.text())
            self.__model.set_keterangan(self.__ui.input_kategori_keterangan.text())
            self.__model.ubah_kategori()
            QMessageBox.information(self.__ui, "Berhasil", "Data kategori berhasil diperbarui.")
            self.reset_form()
            self.load_data()
            if self.__on_data_changed:
                self.__on_data_changed()
        except ValueError as err:
            QMessageBox.warning(self.__ui, "Validasi", str(err))
        except Exception as err:
            QMessageBox.critical(self.__ui, "Kesalahan", str(err))

    def hapus_data(self):
        if not self.__selected_id:
            QMessageBox.warning(self.__ui, "Peringatan", "Pilih kategori yang akan dihapus.")
            return
        konfirmasi = QMessageBox.question(
            self.__ui,
            "Konfirmasi Hapus",
            "Yakin ingin menghapus kategori terpilih?",
            QMessageBox.Yes | QMessageBox.No,
        )
        if konfirmasi != QMessageBox.Yes:
            return
        try:
            self.__model.hapus_kategori(self.__selected_id)
            QMessageBox.information(self.__ui, "Berhasil", "Kategori berhasil dihapus.")
            self.reset_form()
            self.load_data()
            if self.__on_data_changed:
                self.__on_data_changed()
        except ValueError as err:
            QMessageBox.warning(self.__ui, "Tidak Dapat Dihapus", str(err))
        except Exception as err:
            QMessageBox.critical(self.__ui, "Kesalahan", str(err))

    def reset_form(self):
        self.__selected_id = None
        self.__ui.input_kategori_nama.clear()
        self.__ui.input_kategori_keterangan.clear()
        self.__ui.tbl_kategori.clearSelection()
