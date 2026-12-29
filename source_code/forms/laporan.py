from datetime import date

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QRadioButton, QComboBox,
    QSpinBox, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QAbstractItemView, QMessageBox, QFileDialog
)

from functions.laporan import (
    rekap_per_ruangan, rekap_per_bulan, ekspor_csv,
    KOLOM_PER_RUANGAN, KOLOM_PER_BULAN, NAMA_BULAN
)


class LaporanPage(QWidget):
    """Halaman laporan rekap peminjaman. Dapat dilihat Admin dan Operator."""

    def __init__(self):
        super().__init__()
        self.kolom = []   # judul kolom hasil terakhir (dipakai ekspor CSV)
        self.baris = []   # isi baris hasil terakhir

        judul = QLabel("Laporan Rekap Peminjaman")
        judul.setStyleSheet("font-size: 22px; font-weight: bold;")

        # Pilihan jenis laporan
        self.radio_ruangan = QRadioButton("Per ruangan")
        self.radio_bulan = QRadioButton("Per bulan (satu tahun)")
        self.radio_ruangan.setChecked(True)

        self.combo_bulan = QComboBox()
        self.combo_bulan.addItem("Semua bulan", 0)
        for nomor, nama in enumerate(NAMA_BULAN, start=1):
            self.combo_bulan.addItem(nama, nomor)
        self.combo_bulan.setCurrentIndex(date.today().month)  # bulan berjalan

        self.spin_tahun = QSpinBox()
        self.spin_tahun.setRange(2020, 2100)
        self.spin_tahun.setValue(date.today().year)

        tombol_tampil = QPushButton("Tampilkan")
        tombol_csv = QPushButton("Ekspor CSV")

        baris_atas = QHBoxLayout()
        baris_atas.addWidget(self.radio_ruangan)
        baris_atas.addWidget(self.radio_bulan)
        baris_atas.addSpacing(20)
        baris_atas.addWidget(QLabel("Bulan:"))
        baris_atas.addWidget(self.combo_bulan)
        baris_atas.addWidget(QLabel("Tahun:"))
        baris_atas.addWidget(self.spin_tahun)
        baris_atas.addWidget(tombol_tampil)
        baris_atas.addStretch()
        baris_atas.addWidget(tombol_csv)

        self.label_judul_hasil = QLabel("")
        self.label_judul_hasil.setStyleSheet("font-size: 16px; font-weight: bold;")

        self.tabel = QTableWidget()
        self.tabel.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabel.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)

        self.label_ringkasan = QLabel("")

        layout = QVBoxLayout()
        layout.addWidget(judul)
        layout.addLayout(baris_atas)
        layout.addWidget(self.label_judul_hasil)
        layout.addWidget(self.tabel)
        layout.addWidget(self.label_ringkasan)
        self.setLayout(layout)

        # Menyambungkan aksi
        self.radio_ruangan.toggled.connect(self.atur_pilihan)
        tombol_tampil.clicked.connect(self.tampilkan)
        tombol_csv.clicked.connect(self.ekspor)

    def atur_pilihan(self):
        """Pilihan bulan hanya dipakai untuk laporan per ruangan."""
        self.combo_bulan.setEnabled(self.radio_ruangan.isChecked())
        self.tampilkan()

    def muat_data(self):
        """Dipanggil setiap halaman dibuka (lihat ganti_halaman di main_window.py)."""
        self.tampilkan()

    def tampilkan(self):
        tahun = self.spin_tahun.value()

        if self.radio_ruangan.isChecked():
            bulan = self.combo_bulan.currentData()
            self.kolom = KOLOM_PER_RUANGAN
            self.baris = rekap_per_ruangan(bulan, tahun)
            nama_bulan = self.combo_bulan.currentText()
            periode = f"{nama_bulan} {tahun}" if bulan else f"Tahun {tahun}"
            self.label_judul_hasil.setText(f"Rekap per ruangan - {periode}")
        else:
            self.kolom = KOLOM_PER_BULAN
            self.baris = rekap_per_bulan(tahun)
            self.label_judul_hasil.setText(f"Rekap per bulan - Tahun {tahun}")

        # Mengisi tabel
        self.tabel.setColumnCount(len(self.kolom))
        self.tabel.setHorizontalHeaderLabels(self.kolom)
        self.tabel.setRowCount(len(self.baris))
        for i, data in enumerate(self.baris):
            for j, nilai in enumerate(data):
                item = QTableWidgetItem(str(nilai))
                if j > 0:  # kolom angka rata tengah
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.tabel.setItem(i, j, item)

        # Ringkasan total (kolom ke-2 = total pengajuan, kolom terakhir = jam terpakai)
        total_pengajuan = sum(r[1] for r in self.baris)
        total_jam = round(sum(r[-1] for r in self.baris), 1)
        self.label_ringkasan.setText(
            f"Total pengajuan: {total_pengajuan}   |   Total jam terpakai: {total_jam} jam"
        )

    def ekspor(self):
        if not self.baris:
            QMessageBox.information(self, "Belum ada data", "Tampilkan laporan dulu.")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Simpan laporan", "rekap_peminjaman.csv", "File CSV (*.csv)"
        )
        if path == "":
            return  # dibatalkan
        try:
            ekspor_csv(path, self.kolom, self.baris)
            QMessageBox.information(self, "Berhasil", f"Laporan disimpan di:\n{path}")
        except OSError as e:
            QMessageBox.warning(self, "Gagal menyimpan", f"File tidak dapat disimpan.\n{e}")