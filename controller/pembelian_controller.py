from PyQt5.QtCore import QDate, Qt
from PyQt5.QtWidgets import (
    QDateEdit,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFormLayout,
    QHeaderView,
    QLineEdit,
    QMessageBox,
    QSpinBox,
    QTableWidgetItem,
)
from model.barang import Barang
from model.detail_pembelian import DetailPembelian
from model.transaksi_pembelian import TransaksiPembelian


class PembelianController:
    """Controller untuk transaksi pembelian (kulaan), riwayat, dan detail item."""

    def __init__(self, ui, db, admin, on_data_changed=None):
        self.__ui = ui
        self.__db = db
        self.__admin = admin
        self.__on_data_changed = on_data_changed

        self.__barang_model = Barang(db=db)
        self.__detail_model = DetailPembelian(db=db)
        self.__transaksi = TransaksiPembelian(id_admin=admin.get_id_admin(), db=db)

        self.__selected_pembelian_id = None
        self.__selected_detail_id = None
        self.__barang_cache = {}

        self._setup_tables()
        self._init_defaults()
        self._connect_signals()
        self.load_barang_options()
        self.load_riwayat()

    def _setup_tables(self):
        h_keranjang = self.__ui.tbl_keranjang_beli.horizontalHeader()
        h_keranjang.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        h_keranjang.setSectionResizeMode(1, QHeaderView.Stretch)
        h_keranjang.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        h_keranjang.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        h_keranjang.setSectionResizeMode(4, QHeaderView.ResizeToContents)

        h_riwayat = self.__ui.tbl_riwayat_pembelian.horizontalHeader()
        h_riwayat.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        h_riwayat.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        h_riwayat.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        h_riwayat.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        h_riwayat.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        h_riwayat.setSectionResizeMode(5, QHeaderView.Stretch)

        h_detail = self.__ui.tbl_detail_pembelian.horizontalHeader()
        h_detail.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        h_detail.setSectionResizeMode(1, QHeaderView.Stretch)
        h_detail.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        h_detail.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        h_detail.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        h_detail.setSectionResizeMode(5, QHeaderView.ResizeToContents)

    def _init_defaults(self):
        self.__ui.date_pembelian.setDate(QDate.currentDate())

    def _connect_signals(self):
        self.__ui.combo_beli_barang.currentIndexChanged.connect(self._on_barang_selected)
        self.__ui.btn_beli_tambah_item.clicked.connect(self.tambah_ke_keranjang)
        self.__ui.btn_beli_hapus_item.clicked.connect(self.hapus_dari_keranjang)
        self.__ui.btn_beli_simpan.clicked.connect(self.simpan_transaksi)
        self.__ui.btn_beli_reset.clicked.connect(self.reset_keranjang)

        self.__ui.input_pembelian_cari.textChanged.connect(self.load_riwayat)
        self.__ui.tbl_riwayat_pembelian.cellClicked.connect(self.pilih_riwayat)
        self.__ui.btn_pembelian_ubah.clicked.connect(self.ubah_header_pembelian)
        self.__ui.btn_pembelian_hapus.clicked.connect(self.hapus_transaksi)

        self.__ui.tbl_detail_pembelian.cellClicked.connect(self.pilih_detail)
        self.__ui.btn_detail_ubah.clicked.connect(self.ubah_detail_item)
        self.__ui.btn_detail_hapus.clicked.connect(self.hapus_detail_item)

    def load_barang_options(self):
        current_id = self.__ui.combo_beli_barang.currentData()
        self.__ui.combo_beli_barang.blockSignals(True)
        self.__ui.combo_beli_barang.clear()
        self.__barang_cache.clear()

        try:
            items = self.__barang_model.tampil_barang()
            for item in items:
                id_b = item["id_barang"]
                self.__barang_cache[id_b] = item
                label = f"{item['nama_barang']} (Stok: {item['stok']} {item['satuan']})"
                self.__ui.combo_beli_barang.addItem(label, id_b)
        except Exception as err:
            QMessageBox.critical(self.__ui, "Kesalahan", f"Gagal memuat daftar barang: {err}")

        if current_id is not None:
            idx = self.__ui.combo_beli_barang.findData(current_id)
            if idx >= 0:
                self.__ui.combo_beli_barang.setCurrentIndex(idx)

        self.__ui.combo_beli_barang.blockSignals(False)
        self._on_barang_selected()

    def _on_barang_selected(self):
        id_barang = self.__ui.combo_beli_barang.currentData()
        if id_barang and id_barang in self.__barang_cache:
            harga = float(self.__barang_cache[id_barang]["harga"])
            self.__ui.spin_beli_harga.setValue(harga)

    def tambah_ke_keranjang(self):
        id_barang = self.__ui.combo_beli_barang.currentData()
        if not id_barang:
            QMessageBox.warning(self.__ui, "Peringatan", "Tambahkan data barang terlebih dahulu.")
            return

        jumlah = self.__ui.spin_beli_jumlah.value()
        harga_beli = self.__ui.spin_beli_harga.value()
        nama_barang = self.__barang_cache[id_barang]["nama_barang"]

        try:
            detail = DetailPembelian(
                id_barang=id_barang,
                nama_barang=nama_barang,
                jumlah=jumlah,
                harga_beli=harga_beli,
                db=self.__db,
            )
            self.__transaksi.tambah_pembelian(detail)
            self._render_keranjang()
        except ValueError as err:
            QMessageBox.warning(self.__ui, "Validasi", str(err))

    def hapus_dari_keranjang(self):
        row = self.__ui.tbl_keranjang_beli.currentRow()
        if row < 0:
            QMessageBox.warning(self.__ui, "Peringatan", "Pilih item di keranjang yang akan dihapus.")
            return
        self.__transaksi.hapus_item_keranjang(row)
        self._render_keranjang()

    def _render_keranjang(self):
        details = self.__transaksi.get_daftar_detail()
        table = self.__ui.tbl_keranjang_beli
        table.setRowCount(len(details))

        for r_idx, item in enumerate(details):
            id_cell = QTableWidgetItem(str(item.get_id_barang()))
            id_cell.setTextAlignment(Qt.AlignCenter)

            jml_cell = QTableWidgetItem(str(item.get_jumlah()))
            jml_cell.setTextAlignment(Qt.AlignCenter)

            hrg_cell = QTableWidgetItem(f"Rp {item.get_harga_beli():,.0f}".replace(",", "."))
            hrg_cell.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)

            sub_cell = QTableWidgetItem(f"Rp {item.get_subtotal():,.0f}".replace(",", "."))
            sub_cell.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)

            table.setItem(r_idx, 0, id_cell)
            table.setItem(r_idx, 1, QTableWidgetItem(item.get_nama_barang()))
            table.setItem(r_idx, 2, jml_cell)
            table.setItem(r_idx, 3, hrg_cell)
            table.setItem(r_idx, 4, sub_cell)

        total = self.__transaksi.hitung_total()
        self.__ui.lbl_total_pembelian.setText(
            f"Total Pembelian: Rp {total:,.0f}".replace(",", ".")
        )

    def simpan_transaksi(self):
        try:
            self.__transaksi.set_id_admin(self.__admin.get_id_admin())
            self.__transaksi.set_tanggal_pembelian(
                self.__ui.date_pembelian.date().toString("yyyy-MM-dd")
            )
            self.__transaksi.set_keterangan(self.__ui.input_pembelian_keterangan.text())

            id_baru = self.__transaksi.simpan_transaksi()
            QMessageBox.information(
                self.__ui,
                "Berhasil",
                f"Transaksi pembelian #{id_baru} berhasil disimpan dan stok barang telah ditambah.",
            )
            self.reset_keranjang()
            self.load_riwayat()
            if self.__on_data_changed:
                self.__on_data_changed()
        except ValueError as err:
            QMessageBox.warning(self.__ui, "Validasi", str(err))
        except Exception as err:
            QMessageBox.critical(self.__ui, "Kesalahan", str(err))

    def reset_keranjang(self):
        self.__transaksi.reset_daftar_detail()
        self.__ui.input_pembelian_keterangan.clear()
        self.__ui.date_pembelian.setDate(QDate.currentDate())
        self.__ui.spin_beli_jumlah.setValue(1)
        self._render_keranjang()

    def load_riwayat(self):
        keyword = self.__ui.input_pembelian_cari.text()
        try:
            rows = self.__transaksi.tampil_pembelian(keyword=keyword)
        except Exception as err:
            QMessageBox.critical(self.__ui, "Kesalahan", f"Gagal memuat riwayat pembelian: {err}")
            return

        table = self.__ui.tbl_riwayat_pembelian
        table.setRowCount(len(rows))
        for r_idx, row in enumerate(rows):
            id_item = QTableWidgetItem(str(row["id_pembelian"]))
            id_item.setTextAlignment(Qt.AlignCenter)

            tgl_item = QTableWidgetItem(str(row["tanggal_pembelian"]))
            tgl_item.setTextAlignment(Qt.AlignCenter)

            jml_item = QTableWidgetItem(str(row["jumlah_item"]))
            jml_item.setTextAlignment(Qt.AlignCenter)

            total_item = QTableWidgetItem(
                f"Rp {float(row['total_pembelian']):,.0f}".replace(",", ".")
            )
            total_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)

            table.setItem(r_idx, 0, id_item)
            table.setItem(r_idx, 1, tgl_item)
            table.setItem(r_idx, 2, QTableWidgetItem(row["nama_admin"]))
            table.setItem(r_idx, 3, jml_item)
            table.setItem(r_idx, 4, total_item)
            table.setItem(r_idx, 5, QTableWidgetItem(row["keterangan"]))

        self.__selected_pembelian_id = None
        self.__selected_detail_id = None
        self.__ui.tbl_detail_pembelian.setRowCount(0)
        self.__ui.lbl_detail_info.setText("Pilih baris transaksi untuk melihat detail")

    def pilih_riwayat(self, row, _col):
        table = self.__ui.tbl_riwayat_pembelian
        self.__selected_pembelian_id = int(table.item(row, 0).text())
        self.__selected_detail_id = None
        self.__ui.lbl_detail_info.setText(f"Detail Transaksi #{self.__selected_pembelian_id}")
        self.load_detail(self.__selected_pembelian_id)

    def load_detail(self, id_pembelian):
        try:
            rows = self.__detail_model.tampil_detail_by_pembelian(id_pembelian)
        except Exception as err:
            QMessageBox.critical(self.__ui, "Kesalahan", f"Gagal memuat detail pembelian: {err}")
            return

        table = self.__ui.tbl_detail_pembelian
        table.setRowCount(len(rows))
        for r_idx, row in enumerate(rows):
            id_item = QTableWidgetItem(str(row["id_detail"]))
            id_item.setTextAlignment(Qt.AlignCenter)
            id_item.setData(Qt.UserRole, float(row["harga_beli"]))

            jml_item = QTableWidgetItem(str(row["jumlah"]))
            jml_item.setTextAlignment(Qt.AlignCenter)

            hrg_item = QTableWidgetItem(f"Rp {float(row['harga_beli']):,.0f}".replace(",", "."))
            hrg_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)

            sub_item = QTableWidgetItem(f"Rp {float(row['subtotal']):,.0f}".replace(",", "."))
            sub_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)

            table.setItem(r_idx, 0, id_item)
            table.setItem(r_idx, 1, QTableWidgetItem(row["nama_barang"]))
            table.setItem(r_idx, 2, QTableWidgetItem(row["satuan"]))
            table.setItem(r_idx, 3, jml_item)
            table.setItem(r_idx, 4, hrg_item)
            table.setItem(r_idx, 5, sub_item)

    def pilih_detail(self, row, _col):
        table = self.__ui.tbl_detail_pembelian
        self.__selected_detail_id = int(table.item(row, 0).text())

    def ubah_header_pembelian(self):
        row = self.__ui.tbl_riwayat_pembelian.currentRow()
        if not self.__selected_pembelian_id or row < 0:
            QMessageBox.warning(self.__ui, "Peringatan", "Pilih transaksi pada tabel riwayat terlebih dahulu.")
            return

        tgl_lama = self.__ui.tbl_riwayat_pembelian.item(row, 1).text()
        ket_lama = self.__ui.tbl_riwayat_pembelian.item(row, 5).text()

        dialog = QDialog(self.__ui)
        dialog.setWindowTitle(f"Ubah Transaksi #{self.__selected_pembelian_id}")
        layout = QFormLayout(dialog)

        date_edit = QDateEdit(QDate.fromString(tgl_lama, "yyyy-MM-dd"))
        date_edit.setCalendarPopup(True)
        date_edit.setDisplayFormat("yyyy-MM-dd")
        ket_edit = QLineEdit(ket_lama)

        layout.addRow("Tanggal Pembelian:", date_edit)
        layout.addRow("Keterangan:", ket_edit)

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addRow(buttons)

        if dialog.exec_() == QDialog.Accepted:
            try:
                self.__transaksi.ubah_pembelian(
                    self.__selected_pembelian_id,
                    date_edit.date().toString("yyyy-MM-dd"),
                    ket_edit.text(),
                )
                QMessageBox.information(self.__ui, "Berhasil", "Header transaksi berhasil diperbarui.")
                self.load_riwayat()
            except Exception as err:
                QMessageBox.critical(self.__ui, "Kesalahan", str(err))

    def hapus_transaksi(self):
        if not self.__selected_pembelian_id:
            QMessageBox.warning(self.__ui, "Peringatan", "Pilih transaksi pembelian yang akan dihapus.")
            return

        konfirmasi = QMessageBox.question(
            self.__ui,
            "Konfirmasi Hapus",
            "Menghapus transaksi pembelian juga akan mengurangi kembali stok barang terkait. Lanjutkan?",
            QMessageBox.Yes | QMessageBox.No,
        )
        if konfirmasi != QMessageBox.Yes:
            return

        try:
            self.__transaksi.hapus_pembelian(self.__selected_pembelian_id)
            QMessageBox.information(
                self.__ui,
                "Berhasil",
                "Transaksi pembelian berhasil dihapus dan stok barang telah disesuaikan.",
            )
            self.load_riwayat()
            if self.__on_data_changed:
                self.__on_data_changed()
        except ValueError as err:
            QMessageBox.warning(self.__ui, "Tidak Dapat Dihapus", str(err))
        except Exception as err:
            QMessageBox.critical(self.__ui, "Kesalahan", str(err))

    def ubah_detail_item(self):
        row = self.__ui.tbl_detail_pembelian.currentRow()
        if not self.__selected_detail_id or row < 0:
            QMessageBox.warning(self.__ui, "Peringatan", "Pilih item detail pembelian terlebih dahulu.")
            return

        table = self.__ui.tbl_detail_pembelian
        nama_barang = table.item(row, 1).text()
        jml_lama = int(table.item(row, 3).text())
        harga_lama = float(table.item(row, 0).data(Qt.UserRole))

        dialog = QDialog(self.__ui)
        dialog.setWindowTitle(f"Ubah Detail: {nama_barang}")
        layout = QFormLayout(dialog)

        spin_jml = QSpinBox()
        spin_jml.setRange(1, 999999)
        spin_jml.setValue(jml_lama)

        spin_hrg = QDoubleSpinBox()
        spin_hrg.setDecimals(0)
        spin_hrg.setRange(0, 999999999)
        spin_hrg.setValue(harga_lama)

        layout.addRow("Jumlah:", spin_jml)
        layout.addRow("Harga Beli (Rp):", spin_hrg)

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addRow(buttons)

        if dialog.exec_() == QDialog.Accepted:
            id_beli = self.__selected_pembelian_id
            try:
                self.__detail_model.ubah_detail(
                    self.__selected_detail_id,
                    spin_jml.value(),
                    spin_hrg.value(),
                )
                QMessageBox.information(
                    self.__ui,
                    "Berhasil",
                    "Detail pembelian diperbarui, stok barang dan total transaksi disinkronkan.",
                )
                self.load_riwayat()
                if id_beli:
                    self.__selected_pembelian_id = id_beli
                    self.load_detail(id_beli)
                if self.__on_data_changed:
                    self.__on_data_changed()
            except ValueError as err:
                QMessageBox.warning(self.__ui, "Validasi", str(err))
            except Exception as err:
                QMessageBox.critical(self.__ui, "Kesalahan", str(err))

    def hapus_detail_item(self):
        if not self.__selected_detail_id:
            QMessageBox.warning(self.__ui, "Peringatan", "Pilih item detail yang akan dihapus.")
            return

        konfirmasi = QMessageBox.question(
            self.__ui,
            "Konfirmasi Hapus",
            "Menghapus item detail akan mengurangi kembali stok barang tersebut. Lanjutkan?",
            QMessageBox.Yes | QMessageBox.No,
        )
        if konfirmasi != QMessageBox.Yes:
            return

        id_beli = self.__selected_pembelian_id
        try:
            self.__detail_model.hapus_detail(self.__selected_detail_id)
            QMessageBox.information(
                self.__ui,
                "Berhasil",
                "Detail item berhasil dihapus, stok barang & total transaksi diperbarui.",
            )
            self.load_riwayat()
            if id_beli:
                self.__selected_pembelian_id = id_beli
                self.load_detail(id_beli)
            if self.__on_data_changed:
                self.__on_data_changed()
        except ValueError as err:
            QMessageBox.warning(self.__ui, "Tidak Dapat Dihapus", str(err))
        except Exception as err:
            QMessageBox.critical(self.__ui, "Kesalahan", str(err))
