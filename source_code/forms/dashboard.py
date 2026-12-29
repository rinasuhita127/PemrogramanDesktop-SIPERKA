from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QGridLayout, QLabel, QFrame,
    QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView
)

from functions.peminjaman import hitung_per_status, ambil_terpakai_hari_ini
from config.settings import (
    STATUS_DIAJUKAN, STATUS_DISETUJUI, STATUS_DITOLAK, STATUS_SELESAI
)


class KartuRingkasan(QFrame):
    """Satu kotak berisi angka besar dan judul status."""

    def __init__(self, judul):
        super().__init__()
        self.setFrameShape(QFrame.Shape.StyledPanel)

        self.label_angka = QLabel("0")
        self.label_angka.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label_angka.setStyleSheet("font-size: 32px; font-weight: bold;")

        label_judul = QLabel(judul)
        label_judul.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout = QVBoxLayout()
        layout.addWidget(self.label_angka)
        layout.addWidget(label_judul)
        self.setLayout(layout)

    def set_angka(self, angka):
        self.label_angka.setText(str(angka))


class DashboardPage(QWidget):
    def __init__(self):
        super().__init__()

        judul = QLabel("Dashboard")
        judul.setStyleSheet("font-size: 22px; font-weight: bold;")

        # Baris kartu ringkasan (1 baris, 4 kolom)
        self.kartu = {}
        grid = QGridLayout()
        urutan = [STATUS_DIAJUKAN, STATUS_DISETUJUI, STATUS_DITOLAK, STATUS_SELESAI]
        for kolom, status in enumerate(urutan):
            kartu = KartuRingkasan(status)
            self.kartu[status] = kartu
            grid.addWidget(kartu, 0, kolom)

        # Tabel ruangan terpakai hari ini
        sub = QLabel("Ruangan terpakai hari ini")
        sub.setStyleSheet("font-size: 16px; font-weight: bold;")

        self.tabel = QTableWidget(0, 4)
        self.tabel.setHorizontalHeaderLabels(["Ruangan", "Jam", "Kegiatan", "Peminjam"])
        self.tabel.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabel.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)

        self.label_kosong = QLabel("Tidak ada ruangan yang terpakai hari ini.")

        layout = QVBoxLayout()
        layout.addWidget(judul)
        layout.addLayout(grid)
        layout.addSpacing(15)
        layout.addWidget(sub)
        layout.addWidget(self.tabel)
        layout.addWidget(self.label_kosong)
        self.setLayout(layout)

    def muat_data(self):
        """Mengambil data terbaru dari database lalu menampilkannya."""
        jumlah = hitung_per_status()
        for status, kartu in self.kartu.items():
            kartu.set_angka(jumlah[status])

        baris = ambil_terpakai_hari_ini()
        self.tabel.setRowCount(len(baris))
        for i, r in enumerate(baris):
            jam = f"{r['jam_mulai']} - {r['jam_selesai']}"
            self.tabel.setItem(i, 0, QTableWidgetItem(r["nama_ruangan"]))
            self.tabel.setItem(i, 1, QTableWidgetItem(jam))
            self.tabel.setItem(i, 2, QTableWidgetItem(r["nama_kegiatan"]))
            self.tabel.setItem(i, 3, QTableWidgetItem(r["nama_peminjam"]))

        self.label_kosong.setVisible(len(baris) == 0)