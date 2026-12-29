from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QListWidget,
    QStackedWidget, QLabel, QPushButton, QMessageBox
)

from forms.dashboard import DashboardPage
from forms.ruangan import RuanganPage
from forms.pengajuan import PengajuanPage
from forms.laporan import LaporanPage
from forms.pengguna import PenggunaPage
from config.settings import APP_NAME, ROLE_ADMIN


def halaman_sementara(nama):
    """Halaman kosong penanda. Akan diganti halaman asli di langkah berikutnya."""
    halaman = QWidget()
    label = QLabel(f"Halaman {nama} (akan dibuat)")
    label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    layout = QVBoxLayout()
    layout.addWidget(label)
    halaman.setLayout(layout)
    return halaman


class MainWindow(QMainWindow):
    def __init__(self, user):
        super().__init__()
        self.user = user      # dictionary: id_user, username, nama_lengkap, role
        self.logout = False   # True kalau pengguna menekan tombol Keluar

        self.setWindowTitle(f"{APP_NAME} - {user['nama_lengkap']} ({user['role']})")
        self.resize(1000, 600)

        self.menu = self.susun_menu()
        self.buat_tampilan()

    def susun_menu(self):
        """Daftar menu (nama, halaman) yang berbeda untuk setiap role."""
        menu = [
            ("Dashboard", DashboardPage()),
            ("Pengajuan", PengajuanPage(self.user)),
        ]
        if self.user["role"] == ROLE_ADMIN:  # menu khusus Admin
            menu.append(("Ruangan", RuanganPage()))
            menu.append(("Pengguna", PenggunaPage(self.user)))
        menu.append(("Laporan", LaporanPage()))
        return menu

    def buat_tampilan(self):
        # Sisi kiri: judul, daftar menu, info user, tombol keluar
        judul = QLabel(APP_NAME)
        judul.setStyleSheet("font-size: 20px; font-weight: bold;")

        self.daftar_menu = QListWidget()
        self.daftar_menu.setFixedWidth(180)

        # Sisi kanan: tumpukan halaman (satu tampil, lainnya tersembunyi)
        self.halaman = QStackedWidget()

        for nama, widget in self.menu:
            self.daftar_menu.addItem(nama)
            self.halaman.addWidget(widget)

        self.daftar_menu.currentRowChanged.connect(self.ganti_halaman)

        label_user = QLabel(f"{self.user['nama_lengkap']}\n({self.user['role']})")
        tombol_keluar = QPushButton("Keluar")
        tombol_keluar.clicked.connect(self.keluar)

        kiri = QVBoxLayout()
        kiri.addWidget(judul)
        kiri.addWidget(self.daftar_menu)
        kiri.addWidget(label_user)
        kiri.addWidget(tombol_keluar)

        utama = QHBoxLayout()
        utama.addLayout(kiri)
        utama.addWidget(self.halaman, 1)  # angka 1 = bagian kanan mengisi sisa ruang

        pusat = QWidget()
        pusat.setLayout(utama)
        self.setCentralWidget(pusat)

        self.statusBar().showMessage(
            f"Login sebagai {self.user['username']} - role {self.user['role']}"
        )

        self.daftar_menu.setCurrentRow(0)  # tampilkan Dashboard saat pertama dibuka

    def ganti_halaman(self, index):
        self.halaman.setCurrentIndex(index)
        widget = self.halaman.widget(index)
        # Kalau halaman punya muat_data(), panggil supaya isinya selalu terbaru
        if hasattr(widget, "muat_data"):
            widget.muat_data()

    def keluar(self):
        jawab = QMessageBox.question(self, "Keluar", "Yakin ingin keluar dari akun ini?")
        if jawab == QMessageBox.StandardButton.Yes:
            self.logout = True
            self.close()