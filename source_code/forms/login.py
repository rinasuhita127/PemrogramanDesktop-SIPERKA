from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QLabel, QLineEdit, QPushButton
)

from functions.auth import verifikasi_login
from config.settings import APP_NAME, APP_FULL_NAME


class LoginDialog(QDialog):
    """Form login. Kalau berhasil, data user disimpan di self.user."""

    def __init__(self):
        super().__init__()
        self.user = None  # akan diisi dictionary user kalau login berhasil
        self.setWindowTitle(f"Login - {APP_NAME}")
        self.setFixedSize(380, 300)
        self.buat_tampilan()

    def buat_tampilan(self):
        # Judul
        judul = QLabel(APP_NAME)
        judul.setAlignment(Qt.AlignmentFlag.AlignCenter)
        judul.setStyleSheet("font-size: 28px; font-weight: bold;")

        subjudul = QLabel(APP_FULL_NAME)
        subjudul.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Kolom isian
        self.input_username = QLineEdit()
        self.input_username.setPlaceholderText("Masukkan username")

        self.input_password = QLineEdit()
        self.input_password.setPlaceholderText("Masukkan password")
        self.input_password.setEchoMode(QLineEdit.EchoMode.Password)  # tampil titik-titik

        form = QFormLayout()
        form.addRow("Username", self.input_username)
        form.addRow("Password", self.input_password)

        # Pesan kesalahan (kosong dulu)
        self.label_pesan = QLabel("")
        self.label_pesan.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label_pesan.setStyleSheet("color: red;")

        # Tombol
        self.tombol_login = QPushButton("Login")

        # Menyambungkan aksi: klik tombol atau tekan Enter -> proses_login
        self.tombol_login.clicked.connect(self.proses_login)
        self.input_password.returnPressed.connect(self.proses_login)

        # Menyusun semua ke satu kolom vertikal
        layout = QVBoxLayout()
        layout.addWidget(judul)
        layout.addWidget(subjudul)
        layout.addSpacing(15)
        layout.addLayout(form)
        layout.addWidget(self.label_pesan)
        layout.addWidget(self.tombol_login)
        self.setLayout(layout)

    def proses_login(self):
        username = self.input_username.text()
        password = self.input_password.text()

        # Validasi input kosong
        if username.strip() == "" or password == "":
            self.label_pesan.setText("Username dan password wajib diisi.")
            return

        # Cek ke database lewat function di auth.py
        user = verifikasi_login(username, password)
        if user is None:
            self.label_pesan.setText("Username atau password salah.")
            self.input_password.clear()
            self.input_password.setFocus()
            return

        # Berhasil: simpan data user lalu tutup dialog dengan status "diterima"
        self.user = user
        self.accept()