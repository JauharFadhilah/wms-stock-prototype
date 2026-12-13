from PyQt5.QtCore import QDate, Qt
from PyQt5.QtWidgets import QHeaderView, QMessageBox, QTableWidgetItem
from model.barang import Barang
from model.stok_opname import StokOpname


class StokOpnameController:
    """Controller untuk halaman Stok Opname (rekonsiliasi stok catatan dan lapangan)."""

    def __init__(self, ui, db, admin, on_data_changed=None):
        self.__ui = ui
        self.__db = db
        self.__admin = admin
        self.__on_data_changed = on_data_changed

        self.__barang_model = Barang(db=db)
        self.__opname_model = StokOpname(id_admin=admin.get_id_admin(), db=db)

        self.__selected_opname_id = None
        self.__barang_cache = {}
        self.__is_editing = False

        self._setup_table()
        self._init_defaults()
        self._connect_signals()
        self.load_barang_options()
        self.load_data()

    def _setup_table(self):
        header = self.__ui.tbl_stok_opname.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(6, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(7, QHeaderView.Stretch)

    def _init_defaults(self):
        self.__ui.date_opname.setDate(QDate.currentDate())

    def _connect_signals(self):
        self.__ui.combo_opname_barang.currentIndexChanged.connect(self._on_barang_selected)
        self.__ui.spin_opname_stok_fisik.valueChanged.connect(self._update_selisih_label)
        self.__ui.btn_opname_simpan.clicked.connect(self.simpan_opname)
        self.__ui.btn_opname_ubah.clicked.connect(self.ubah_opname)
        self.__ui.btn_opname_hapus.clicked.connect(self.hapus_opname)
        self.__ui.btn_opname_reset.clicked.connect(self.reset_form)
        self.__ui.input_opname_cari.textChanged.connect(self.load_data)
        self.__ui.tbl_stok_opname.cellClicked.connect(self.pilih_baris)

    def load_barang_options(self):
        current_id = self.__ui.combo_opname_barang.currentData()
        self.__ui.combo_opname_barang.blockSignals(True)
        self.__ui.combo_opname_barang.clear()
        self.__barang_cache.clear()

        try:
            items = self.__barang_model.tampil_barang()
            for item in items:
                id_b = item["id_barang"]
                self.__barang_cache[id_b] = item
                label = f"{item['nama_barang']} (Stok Catatan: {item['stok']} {item['satuan']})"
                self.__ui.combo_opname_barang.addItem(label, id_b)
        except Exception as err:
            QMessageBox.critical(self.__ui, "Kesalahan", f"Gagal memuat data barang: {err}")

        if current_id is not None:
            idx = self.__ui.combo_opname_barang.findData(current_id)
            if idx >= 0:
                self.__ui.combo_opname_barang.setCurrentIndex(idx)

        self.__ui.combo_opname_barang.blockSignals(False)
        if not self.__is_editing:
            self._on_barang_selected()

    def _on_barang_selected(self):
        if self.__is_editing:
            return
        id_barang = self.__ui.combo_opname_barang.currentData()
        if id_barang and id_barang in self.__barang_cache:
            stok_sistem = int(self.__barang_cache[id_barang]["stok"])
            self.__ui.spin_opname_stok_sistem.setValue(stok_sistem)
            self.__ui.spin_opname_stok_fisik.setValue(stok_sistem)
            self._update_selisih_label()

    def _update_selisih_label(self):
        stok_sistem = self.__ui.spin_opname_stok_sistem.value()
        stok_fisik = self.__ui.spin_opname_stok_fisik.value()
        selisih = stok_fisik - stok_sistem

        lbl = self.__ui.lbl_opname_selisih
        if selisih < 0:
            lbl.setStyleSheet("font-size: 14px; font-weight: bold; color: #dc2626;")
            lbl.setText(f"{selisih} (Berkurang {abs(selisih)} - stok akan dikurangi)")
        elif selisih > 0:
            lbl.setStyleSheet("font-size: 14px; font-weight: bold; color: #d97706;")
            lbl.setText(f"+{selisih} (Lebih {selisih} dari catatan)")
        else:
            lbl.setStyleSheet("font-size: 14px; font-weight: bold; color: #059669;")
            lbl.setText("0 (Sesuai)")

    def _susun_catatan(self, selisih):
        alasan = self.__ui.combo_opname_alasan.currentText()
        detail = self.__ui.input_opname_catatan.text().strip()

        if selisih == 0:
            if detail:
                return detail
            return "Sesuai (tidak ada selisih)"

        if alasan == "Sesuai" and not detail:
            raise ValueError(
                "Terdapat selisih stok! Pilih Kategori Alasan (Hilang/Rusak/Expired/dll) atau isi Catatan Detail."
            )

        if alasan != "Sesuai" and detail:
            return f"[{alasan}] {detail}"
        if alasan != "Sesuai":
            return alasan
        return detail

    def simpan_opname(self):
        id_barang = self.__ui.combo_opname_barang.currentData()
        if not id_barang:
            QMessageBox.warning(self.__ui, "Peringatan", "Pilih barang terlebih dahulu.")
            return

        stok_sistem = self.__ui.spin_opname_stok_sistem.value()
        stok_fisik = self.__ui.spin_opname_stok_fisik.value()
        selisih = stok_fisik - stok_sistem
        tanggal = self.__ui.date_opname.date().toString("yyyy-MM-dd")

        try:
            catatan = self._susun_catatan(selisih)
            opname = StokOpname(id_admin=self.__admin.get_id_admin(), db=self.__db)
            opname.buat_opname(
                id_admin=self.__admin.get_id_admin(),
                id_barang=id_barang,
                tanggal_opname=tanggal,
                stok_sistem=stok_sistem,
                stok_fisik=stok_fisik,
                catatan=catatan,
            )
            opname.simpan_opname()

            pesan = "Data stok opname berhasil disimpan."
            if selisih < 0:
                pesan += f" Stok barang dikurangi menjadi {stok_fisik} sesuai kondisi lapangan."
            elif selisih > 0:
                pesan += f" Stok barang disesuaikan menjadi {stok_fisik}."

            QMessageBox.information(self.__ui, "Berhasil", pesan)
            self.reset_form()
            self.load_data()
            if self.__on_data_changed:
                self.__on_data_changed()
        except ValueError as err:
            QMessageBox.warning(self.__ui, "Validasi", str(err))
        except Exception as err:
            QMessageBox.critical(self.__ui, "Kesalahan", str(err))

    def load_data(self):
        keyword = self.__ui.input_opname_cari.text()
        try:
            rows = self.__opname_model.tampil_opname(keyword=keyword)
        except Exception as err:
            QMessageBox.critical(self.__ui, "Kesalahan", f"Gagal memuat riwayat opname: {err}")
            return

        table = self.__ui.tbl_stok_opname
        table.setRowCount(len(rows))
        for r_idx, row in enumerate(rows):
            id_item = QTableWidgetItem(str(row["id_opname"]))
            id_item.setTextAlignment(Qt.AlignCenter)
            id_item.setData(Qt.UserRole, row["id_barang"])

            tgl_item = QTableWidgetItem(str(row["tanggal_opname"]))
            tgl_item.setTextAlignment(Qt.AlignCenter)

            sys_item = QTableWidgetItem(str(row["stok_sistem"]))
            sys_item.setTextAlignment(Qt.AlignCenter)

            fisik_item = QTableWidgetItem(str(row["stok_fisik"]))
            fisik_item.setTextAlignment(Qt.AlignCenter)

            selisih_val = int(row["selisih"])
            selisih_txt = f"+{selisih_val}" if selisih_val > 0 else str(selisih_val)
            sel_item = QTableWidgetItem(selisih_txt)
            sel_item.setTextAlignment(Qt.AlignCenter)

            table.setItem(r_idx, 0, id_item)
            table.setItem(r_idx, 1, tgl_item)
            table.setItem(r_idx, 2, QTableWidgetItem(row["nama_barang"]))
            table.setItem(r_idx, 3, QTableWidgetItem(row["nama_admin"]))
            table.setItem(r_idx, 4, sys_item)
            table.setItem(r_idx, 5, fisik_item)
            table.setItem(r_idx, 6, sel_item)
            table.setItem(r_idx, 7, QTableWidgetItem(row["catatan"]))

    def pilih_baris(self, row, _col):
        table = self.__ui.tbl_stok_opname
        id_item = table.item(row, 0)
        self.__selected_opname_id = int(id_item.text())
        id_barang = id_item.data(Qt.UserRole)

        self.__is_editing = True
        idx_brg = self.__ui.combo_opname_barang.findData(id_barang)
        if idx_brg >= 0:
            self.__ui.combo_opname_barang.setCurrentIndex(idx_brg)
        self.__ui.combo_opname_barang.setEnabled(False)

        tgl_str = table.item(row, 1).text()
        self.__ui.date_opname.setDate(QDate.fromString(tgl_str, "yyyy-MM-dd"))
        self.__ui.spin_opname_stok_sistem.setValue(int(table.item(row, 4).text()))
        self.__ui.spin_opname_stok_fisik.setValue(int(table.item(row, 5).text()))

        catatan_full = table.item(row, 7).text()
        alasan_cocok = "Sesuai"
        detail_bersih = catatan_full
        for opsi in ["Hilang", "Rusak", "Expired", "Salah Catat", "Lainnya"]:
            prefix = f"[{opsi}] "
            if catatan_full.startswith(prefix):
                alasan_cocok = opsi
                detail_bersih = catatan_full[len(prefix):]
                break
            if catatan_full == opsi:
                alasan_cocok = opsi
                detail_bersih = ""
                break

        idx_alasan = self.__ui.combo_opname_alasan.findText(alasan_cocok)
        self.__ui.combo_opname_alasan.setCurrentIndex(idx_alasan if idx_alasan >= 0 else 0)
        self.__ui.input_opname_catatan.setText(detail_bersih)
        self._update_selisih_label()

    def ubah_opname(self):
        if not self.__selected_opname_id:
            QMessageBox.warning(self.__ui, "Peringatan", "Pilih data stok opname pada tabel terlebih dahulu.")
            return

        stok_sistem = self.__ui.spin_opname_stok_sistem.value()
        stok_fisik = self.__ui.spin_opname_stok_fisik.value()
        selisih = stok_fisik - stok_sistem
        tanggal = self.__ui.date_opname.date().toString("yyyy-MM-dd")

        try:
            catatan = self._susun_catatan(selisih)
            self.__opname_model.ubah_opname(
                self.__selected_opname_id,
                stok_fisik,
                catatan,
                tanggal_opname=tanggal,
            )
            QMessageBox.information(
                self.__ui,
                "Berhasil",
                "Data stok opname berhasil diperbarui dan stok barang telah disesuaikan.",
            )
            self.reset_form()
            self.load_data()
            if self.__on_data_changed:
                self.__on_data_changed()
        except ValueError as err:
            QMessageBox.warning(self.__ui, "Validasi", str(err))
        except Exception as err:
            QMessageBox.critical(self.__ui, "Kesalahan", str(err))

    def hapus_opname(self):
        if not self.__selected_opname_id:
            QMessageBox.warning(self.__ui, "Peringatan", "Pilih riwayat stok opname yang akan dihapus.")
            return

        konfirmasi = QMessageBox.question(
            self.__ui,
            "Konfirmasi Hapus",
            "Menghapus riwayat opname akan mengembalikan penyesuaian stok barang terkait. Lanjutkan?",
            QMessageBox.Yes | QMessageBox.No,
        )
        if konfirmasi != QMessageBox.Yes:
            return

        try:
            self.__opname_model.hapus_opname(self.__selected_opname_id, rollback_stok=True)
            QMessageBox.information(
                self.__ui,
                "Berhasil",
                "Riwayat stok opname berhasil dihapus dan stok barang dikembalikan.",
            )
            self.reset_form()
            self.load_data()
            if self.__on_data_changed:
                self.__on_data_changed()
        except ValueError as err:
            QMessageBox.warning(self.__ui, "Tidak Dapat Dihapus", str(err))
        except Exception as err:
            QMessageBox.critical(self.__ui, "Kesalahan", str(err))

    def reset_form(self):
        self.__selected_opname_id = None
        self.__is_editing = False
        self.__ui.combo_opname_barang.setEnabled(True)
        self.__ui.date_opname.setDate(QDate.currentDate())
        self.__ui.combo_opname_alasan.setCurrentIndex(0)
        self.__ui.input_opname_catatan.clear()
        self.__ui.tbl_stok_opname.clearSelection()
        self._on_barang_selected()
