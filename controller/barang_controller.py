from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QHeaderView, QMessageBox, QTableWidgetItem
from model.barang import Barang
from model.kategori import Kategori


class BarangController:
    """Controller CRUD untuk data Barang (berelasi dengan Kategori)."""

    def __init__(self, ui, db, on_data_changed=None):
        self.__ui = ui
        self.__model = Barang(db=db)
        self.__kategori_model = Kategori(db=db)
        self.__selected_id = None
        self.__on_data_changed = on_data_changed

        self._setup_table()
        self._connect_signals()
        self.load_kategori_options()
        self.load_data()

    def _setup_table(self):
        header = self.__ui.tbl_barang.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(6, QHeaderView.ResizeToContents)

    def _connect_signals(self):
        self.__ui.btn_barang_tambah.clicked.connect(self.tambah_data)
        self.__ui.btn_barang_ubah.clicked.connect(self.ubah_data)
        self.__ui.btn_barang_hapus.clicked.connect(self.hapus_data)
        self.__ui.btn_barang_reset.clicked.connect(self.reset_form)
        self.__ui.input_barang_cari.textChanged.connect(self.load_data)
        self.__ui.combo_barang_filter_kategori.currentIndexChanged.connect(self.load_data)
        self.__ui.tbl_barang.cellClicked.connect(self.pilih_baris)

    def load_kategori_options(self):
        """Memuat pilihan kategori ke ComboBox form dan filter."""
        current_form_cat = self.__ui.combo_barang_kategori.currentData()
        current_filter_cat = self.__ui.combo_barang_filter_kategori.currentData()

        self.__ui.combo_barang_kategori.blockSignals(True)
        self.__ui.combo_barang_filter_kategori.blockSignals(True)

        self.__ui.combo_barang_kategori.clear()
        self.__ui.combo_barang_filter_kategori.clear()
        self.__ui.combo_barang_filter_kategori.addItem("Semua Kategori", None)

        try:
            kategoris = self.__kategori_model.tampil_kategori()
            for kat in kategoris:
                self.__ui.combo_barang_kategori.addItem(kat["nama_kategori"], kat["id_kategori"])
                self.__ui.combo_barang_filter_kategori.addItem(kat["nama_kategori"], kat["id_kategori"])
        except Exception as err:
            QMessageBox.critical(self.__ui, "Kesalahan", f"Gagal memuat kategori: {err}")

        if current_form_cat is not None:
            idx = self.__ui.combo_barang_kategori.findData(current_form_cat)
            if idx >= 0:
                self.__ui.combo_barang_kategori.setCurrentIndex(idx)

        if current_filter_cat is not None:
            idx = self.__ui.combo_barang_filter_kategori.findData(current_filter_cat)
            if idx >= 0:
                self.__ui.combo_barang_filter_kategori.setCurrentIndex(idx)

        self.__ui.combo_barang_kategori.blockSignals(False)
        self.__ui.combo_barang_filter_kategori.blockSignals(False)

    def load_data(self):
        keyword = self.__ui.input_barang_cari.text()
        id_kategori_filter = self.__ui.combo_barang_filter_kategori.currentData()

        try:
            rows = self.__model.tampil_barang(keyword=keyword, id_kategori=id_kategori_filter)
        except Exception as err:
            QMessageBox.critical(self.__ui, "Kesalahan", f"Gagal memuat data barang: {err}")
            return

        table = self.__ui.tbl_barang
        table.setRowCount(len(rows))
        for r_idx, row in enumerate(rows):
            id_item = QTableWidgetItem(str(row["id_barang"]))
            id_item.setTextAlignment(Qt.AlignCenter)
            id_item.setData(Qt.UserRole, row["id_kategori"])
            id_item.setData(Qt.UserRole + 1, float(row["harga"]))

            stok_item = QTableWidgetItem(str(row["stok"]))
            stok_item.setTextAlignment(Qt.AlignCenter)

            harga_item = QTableWidgetItem(f"Rp {float(row['harga']):,.0f}".replace(",", "."))
            harga_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)

            status_item = QTableWidgetItem(row["status"])
            status_item.setTextAlignment(Qt.AlignCenter)

            table.setItem(r_idx, 0, id_item)
            table.setItem(r_idx, 1, QTableWidgetItem(row["nama_barang"]))
            table.setItem(r_idx, 2, QTableWidgetItem(row["nama_kategori"]))
            table.setItem(r_idx, 3, QTableWidgetItem(row["satuan"]))
            table.setItem(r_idx, 4, stok_item)
            table.setItem(r_idx, 5, harga_item)
            table.setItem(r_idx, 6, status_item)

    def pilih_baris(self, row, _col):
        table = self.__ui.tbl_barang
        id_item = table.item(row, 0)
        self.__selected_id = int(id_item.text())
        id_kategori = id_item.data(Qt.UserRole)
        harga_raw = id_item.data(Qt.UserRole + 1)

        self.__ui.input_barang_nama.setText(table.item(row, 1).text())
        idx_kat = self.__ui.combo_barang_kategori.findData(id_kategori)
        if idx_kat >= 0:
            self.__ui.combo_barang_kategori.setCurrentIndex(idx_kat)

        self.__ui.input_barang_satuan.setText(table.item(row, 3).text())
        self.__ui.spin_barang_stok.setValue(int(table.item(row, 4).text()))
        self.__ui.spin_barang_harga.setValue(float(harga_raw))

        status_text = table.item(row, 6).text()
        idx_status = self.__ui.combo_barang_status.findText(status_text)
        self.__ui.combo_barang_status.setCurrentIndex(idx_status if idx_status >= 0 else 0)

    def _ambil_status(self, stok):
        pilihan = self.__ui.combo_barang_status.currentText()
        if pilihan == "Otomatis":
            return Barang.tentukan_status_otomatis(stok)
        return pilihan

    def tambah_data(self):
        try:
            stok = self.__ui.spin_barang_stok.value()
            self.__model.set_nama_barang(self.__ui.input_barang_nama.text())
            self.__model.set_id_kategori(self.__ui.combo_barang_kategori.currentData())
            self.__model.set_satuan(self.__ui.input_barang_satuan.text())
            self.__model.set_stok(stok)
            self.__model.set_harga(self.__ui.spin_barang_harga.value())
            self.__model.set_status(self._ambil_status(stok))

            self.__model.tambah_barang()
            QMessageBox.information(self.__ui, "Berhasil", "Data barang berhasil ditambahkan.")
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
            QMessageBox.warning(self.__ui, "Peringatan", "Pilih barang pada tabel terlebih dahulu.")
            return
        try:
            stok = self.__ui.spin_barang_stok.value()
            self.__model.set_id_barang(self.__selected_id)
            self.__model.set_nama_barang(self.__ui.input_barang_nama.text())
            self.__model.set_id_kategori(self.__ui.combo_barang_kategori.currentData())
            self.__model.set_satuan(self.__ui.input_barang_satuan.text())
            self.__model.set_stok(stok)
            self.__model.set_harga(self.__ui.spin_barang_harga.value())
            self.__model.set_status(self._ambil_status(stok))

            self.__model.ubah_barang()
            QMessageBox.information(self.__ui, "Berhasil", "Data barang berhasil diperbarui.")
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
            QMessageBox.warning(self.__ui, "Peringatan", "Pilih barang yang akan dihapus.")
            return
        konfirmasi = QMessageBox.question(
            self.__ui,
            "Konfirmasi Hapus",
            "Yakin ingin menghapus data barang terpilih?",
            QMessageBox.Yes | QMessageBox.No,
        )
        if konfirmasi != QMessageBox.Yes:
            return
        try:
            self.__model.hapus_barang(self.__selected_id)
            QMessageBox.information(self.__ui, "Berhasil", "Data barang berhasil dihapus.")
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
        self.__ui.input_barang_nama.clear()
        self.__ui.input_barang_satuan.clear()
        self.__ui.spin_barang_stok.setValue(0)
        self.__ui.spin_barang_harga.setValue(0)
        self.__ui.combo_barang_status.setCurrentIndex(0)
        if self.__ui.combo_barang_kategori.count() > 0:
            self.__ui.combo_barang_kategori.setCurrentIndex(0)
        self.__ui.tbl_barang.clearSelection()
