from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel,
    QLineEdit, QComboBox, QSpinBox, QPushButton, QDialogButtonBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView, QMessageBox
)

from functions.ruangan import (
    ambil_semua_ruangan, ambil_satu_ruangan, tambah_ruangan, ubah_ruangan,
    hapus_ruangan, DAFTAR_JENIS, DAFTAR_STATUS_RUANGAN
)


class RuanganDialog(QDialog):
    """Form tambah / ubah ruangan. Kalau id_ruangan diisi, berarti mode ubah."""

    def __init__(self, parent=None, id_ruangan=None):
        super().__init__(parent)
        self.id_ruangan = id_ruangan
        self.setWindowTitle("Ubah Ruangan" if id_ruangan else "Tambah Ruangan")
        self.setMinimumWidth(420)
        self.buat_tampilan()
        if id_ruangan is not None:
            self.isi_form()

    def buat_tampilan(self):
        self.input_kode = QLineEdit()
        self.input_kode.setPlaceholderText("Contoh: F-203 (boleh kosong)")
        self.input_nama = QLineEdit()
        self.input_nama.setPlaceholderText("Contoh: RKBF 203")
        self.input_gedung = QLineEdit()
        self.input_gedung.setPlaceholderText("Contoh: RKBF")

        self.combo_jenis = QComboBox()
        self.combo_jenis.addItems(DAFTAR_JENIS)

        self.input_kapasitas = QSpinBox()
        self.input_kapasitas.setRange(1, 10000)
        self.input_kapasitas.setValue(30)

        self.input_fasilitas = QLineEdit()
        self.input_fasilitas.setPlaceholderText("Contoh: Proyektor, AC")

        self.combo_status = QComboBox()
        self.combo_status.addItems(DAFTAR_STATUS_RUANGAN)

        form = QFormLayout()
        form.addRow("Kode ruangan", self.input_kode)
        form.addRow("Nama ruangan *", self.input_nama)
        form.addRow("Gedung", self.input_gedung)
        form.addRow("Jenis *", self.combo_jenis)
        form.addRow("Kapasitas *", self.input_kapasitas)
        form.addRow("Fasilitas", self.input_fasilitas)
        form.addRow("Status", self.combo_status)

        tombol = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        tombol.button(QDialogButtonBox.StandardButton.Save).setText("Simpan")
        tombol.button(QDialogButtonBox.StandardButton.Cancel).setText("Batal")
        tombol.accepted.connect(self.simpan)
        tombol.rejected.connect(self.reject)

        layout = QVBoxLayout()
        layout.addLayout(form)
        layout.addWidget(QLabel("* wajib diisi"))
        layout.addWidget(tombol)
        self.setLayout(layout)

    def isi_form(self):
        """Mengisi form dengan data lama (mode ubah)."""
        data = ambil_satu_ruangan(self.id_ruangan)
        self.input_kode.setText(data["kode_ruangan"] or "")
        self.input_nama.setText(data["nama_ruangan"])
        self.input_gedung.setText(data["gedung"] or "")
        if self.combo_jenis.findText(data["jenis"]) == -1:   # jenis lama yang tidak ada di daftar
            self.combo_jenis.addItem(data["jenis"])
        self.combo_jenis.setCurrentText(data["jenis"])
        self.input_kapasitas.setValue(data["kapasitas"] or 1)
        self.input_fasilitas.setText(data["fasilitas"] or "")
        self.combo_status.setCurrentText(data["status"])

    def simpan(self):
        isian = (
            self.input_kode.text(),
            self.input_nama.text(),
            self.input_gedung.text(),
            self.combo_jenis.currentText(),
            self.input_kapasitas.value(),
            self.input_fasilitas.text(),
            self.combo_status.currentText(),
        )
        if self.id_ruangan is None:
            berhasil, pesan = tambah_ruangan(*isian)
        else:
            berhasil, pesan = ubah_ruangan(self.id_ruangan, *isian)

        if berhasil:
            self.accept()
        else:
            QMessageBox.warning(self, "Data belum benar", pesan)


class RuanganPage(QWidget):
    """Halaman daftar ruangan (khusus Admin)."""

    def __init__(self):
        super().__init__()

        judul = QLabel("Data Ruangan")
        judul.setStyleSheet("font-size: 22px; font-weight: bold;")

        # Baris pencarian dan filter
        self.input_cari = QLineEdit()
        self.input_cari.setPlaceholderText("Cari nama, kode, atau gedung...")
        self.combo_jenis = QComboBox()
        self.combo_jenis.addItem("Semua")
        self.combo_jenis.addItems(DAFTAR_JENIS)
        tombol_reset = QPushButton("Reset")

        baris_cari = QHBoxLayout()
        baris_cari.addWidget(self.input_cari, 1)
        baris_cari.addWidget(QLabel("Jenis:"))
        baris_cari.addWidget(self.combo_jenis)
        baris_cari.addWidget(tombol_reset)

        # Tabel
        self.tabel = QTableWidget(0, 7)
        self.tabel.setHorizontalHeaderLabels(
            ["No", "Kode", "Nama Ruangan", "Gedung", "Jenis", "Kapasitas", "Status"]
        )
        self.tabel.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabel.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabel.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tabel.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)

        self.label_jumlah = QLabel("")

        # Tombol aksi
        tombol_tambah = QPushButton("Tambah")
        tombol_ubah = QPushButton("Ubah")
        tombol_hapus = QPushButton("Hapus")

        baris_tombol = QHBoxLayout()
        baris_tombol.addWidget(tombol_tambah)
        baris_tombol.addWidget(tombol_ubah)
        baris_tombol.addWidget(tombol_hapus)
        baris_tombol.addStretch()
        baris_tombol.addWidget(self.label_jumlah)

        layout = QVBoxLayout()
        layout.addWidget(judul)
        layout.addLayout(baris_cari)
        layout.addWidget(self.tabel)
        layout.addLayout(baris_tombol)
        self.setLayout(layout)

        # Menyambungkan aksi
        self.input_cari.textChanged.connect(self.muat_data)
        self.combo_jenis.currentTextChanged.connect(self.muat_data)
        tombol_reset.clicked.connect(self.reset_filter)
        tombol_tambah.clicked.connect(self.tambah)
        tombol_ubah.clicked.connect(self.ubah)
        tombol_hapus.clicked.connect(self.hapus)
        self.tabel.doubleClicked.connect(self.ubah)

    def muat_data(self):
        """Mengisi tabel sesuai kata pencarian dan filter jenis."""
        baris = ambil_semua_ruangan(self.input_cari.text(), self.combo_jenis.currentText())
        self.tabel.setRowCount(len(baris))
        for i, r in enumerate(baris):
            nilai = [
                str(i + 1),
                r["kode_ruangan"] or "",
                r["nama_ruangan"],
                r["gedung"] or "",
                r["jenis"],
                str(r["kapasitas"] or ""),
                r["status"],
            ]
            for kolom, isi in enumerate(nilai):
                self.tabel.setItem(i, kolom, QTableWidgetItem(isi))
            # id disimpan tersembunyi di kolom pertama, dipakai saat ubah / hapus
            self.tabel.item(i, 0).setData(Qt.ItemDataRole.UserRole, r["id_ruangan"])
        self.label_jumlah.setText(f"Menampilkan {len(baris)} ruangan")

    def reset_filter(self):
        self.input_cari.clear()
        self.combo_jenis.setCurrentIndex(0)

    def id_terpilih(self):
        """Mengembalikan id ruangan pada baris yang dipilih, atau None."""
        baris = self.tabel.currentRow()
        if baris < 0:
            QMessageBox.information(self, "Pilih data", "Klik salah satu ruangan di tabel dulu.")
            return None
        return self.tabel.item(baris, 0).data(Qt.ItemDataRole.UserRole)

    def tambah(self):
        dialog = RuanganDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.muat_data()

    def ubah(self):
        id_ruangan = self.id_terpilih()
        if id_ruangan is None:
            return
        dialog = RuanganDialog(self, id_ruangan)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.muat_data()

    def hapus(self):
        id_ruangan = self.id_terpilih()
        if id_ruangan is None:
            return
        nama = self.tabel.item(self.tabel.currentRow(), 2).text()
        jawab = QMessageBox.question(self, "Hapus ruangan", f"Yakin ingin menghapus {nama}?")
        if jawab != QMessageBox.StandardButton.Yes:
            return

        berhasil, pesan = hapus_ruangan(id_ruangan)
        if berhasil:
            QMessageBox.information(self, "Berhasil", pesan)
            self.muat_data()
        else:
            QMessageBox.warning(self, "Tidak bisa dihapus", pesan)