from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel, QLineEdit,
    QComboBox, QPushButton, QDialogButtonBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QAbstractItemView, QMessageBox
)

from functions.pengguna import (
    ambil_semua_pengguna, ambil_satu_pengguna, tambah_pengguna, ubah_pengguna,
    hapus_pengguna, DAFTAR_ROLE
)


class PenggunaDialog(QDialog):
    """Form tambah / ubah pengguna. Kalau id_user diisi, berarti mode ubah."""

    def __init__(self, parent, user, id_user=None):
        super().__init__(parent)
        self.user = user          # pengguna yang sedang login (pelaku)
        self.id_user = id_user
        self.setWindowTitle("Ubah Pengguna" if id_user else "Tambah Pengguna")
        self.setMinimumWidth(420)
        self.buat_tampilan()
        if id_user is not None:
            self.isi_form()

    def buat_tampilan(self):
        self.input_username = QLineEdit()
        self.input_username.setPlaceholderText("Tanpa spasi, contoh: petugas1")
        self.input_nama = QLineEdit()
        self.input_nama.setPlaceholderText("Nama lengkap petugas")

        self.combo_role = QComboBox()
        self.combo_role.addItems(DAFTAR_ROLE)

        self.input_password = QLineEdit()
        self.input_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.input_password2 = QLineEdit()
        self.input_password2.setEchoMode(QLineEdit.EchoMode.Password)

        if self.id_user is None:
            self.input_password.setPlaceholderText("Minimal 6 karakter")
        else:
            self.input_password.setPlaceholderText("Kosongkan jika tidak diganti")

        form = QFormLayout()
        form.addRow("Username *", self.input_username)
        form.addRow("Nama lengkap *", self.input_nama)
        form.addRow("Role *", self.combo_role)
        form.addRow("Password" + (" *" if self.id_user is None else ""), self.input_password)
        form.addRow("Ulangi password", self.input_password2)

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
        d = ambil_satu_pengguna(self.id_user)
        self.input_username.setText(d["username"])
        self.input_nama.setText(d["nama_lengkap"])
        self.combo_role.setCurrentText(d["role"])
        # Admin tidak boleh mengubah role akunnya sendiri
        if self.id_user == self.user["id_user"]:
            self.combo_role.setEnabled(False)

    def simpan(self):
        password = self.input_password.text()
        if password != self.input_password2.text():
            QMessageBox.warning(self, "Data belum benar", "Password dan ulangi password tidak sama.")
            return

        if self.id_user is None:
            berhasil, pesan = tambah_pengguna(
                self.user["role"], self.input_username.text(), password,
                self.input_nama.text(), self.combo_role.currentText(),
            )
        else:
            berhasil, pesan = ubah_pengguna(
                self.user["role"], self.user["id_user"], self.id_user,
                self.input_username.text(), self.input_nama.text(),
                self.combo_role.currentText(), password,
            )

        if berhasil:
            self.accept()
        else:
            QMessageBox.warning(self, "Data belum benar", pesan)


class PenggunaPage(QWidget):
    """Halaman kelola pengguna (khusus Admin)."""

    def __init__(self, user):
        super().__init__()
        self.user = user

        judul = QLabel("Kelola Pengguna")
        judul.setStyleSheet("font-size: 22px; font-weight: bold;")

        self.input_cari = QLineEdit()
        self.input_cari.setPlaceholderText("Cari username atau nama...")
        self.combo_role = QComboBox()
        self.combo_role.addItem("Semua")
        self.combo_role.addItems(DAFTAR_ROLE)
        tombol_reset = QPushButton("Reset")

        baris_cari = QHBoxLayout()
        baris_cari.addWidget(self.input_cari, 1)
        baris_cari.addWidget(QLabel("Role:"))
        baris_cari.addWidget(self.combo_role)
        baris_cari.addWidget(tombol_reset)

        self.tabel = QTableWidget(0, 4)
        self.tabel.setHorizontalHeaderLabels(["No", "Username", "Nama Lengkap", "Role"])
        self.tabel.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabel.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabel.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tabel.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)

        self.label_jumlah = QLabel("")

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

        self.input_cari.textChanged.connect(self.muat_data)
        self.combo_role.currentTextChanged.connect(self.muat_data)
        tombol_reset.clicked.connect(self.reset_filter)
        tombol_tambah.clicked.connect(self.tambah)
        tombol_ubah.clicked.connect(self.ubah)
        tombol_hapus.clicked.connect(self.hapus)
        self.tabel.doubleClicked.connect(self.ubah)

    def muat_data(self):
        baris = ambil_semua_pengguna(self.input_cari.text(), self.combo_role.currentText())
        self.tabel.setRowCount(len(baris))
        for i, r in enumerate(baris):
            nilai = [str(i + 1), r["username"], r["nama_lengkap"], r["role"]]
            for kolom, isi in enumerate(nilai):
                self.tabel.setItem(i, kolom, QTableWidgetItem(isi))
            self.tabel.item(i, 0).setData(Qt.ItemDataRole.UserRole, r["id_user"])
        self.label_jumlah.setText(f"Menampilkan {len(baris)} pengguna")

    def reset_filter(self):
        self.input_cari.clear()
        self.combo_role.setCurrentIndex(0)

    def id_terpilih(self):
        baris = self.tabel.currentRow()
        if baris < 0:
            QMessageBox.information(self, "Pilih data", "Klik salah satu pengguna di tabel dulu.")
            return None
        return self.tabel.item(baris, 0).data(Qt.ItemDataRole.UserRole)

    def tambah(self):
        dialog = PenggunaDialog(self, self.user)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.muat_data()

    def ubah(self):
        id_user = self.id_terpilih()
        if id_user is None:
            return
        dialog = PenggunaDialog(self, self.user, id_user)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.muat_data()

    def hapus(self):
        id_user = self.id_terpilih()
        if id_user is None:
            return
        nama = self.tabel.item(self.tabel.currentRow(), 1).text()
        jawab = QMessageBox.question(self, "Hapus pengguna", f"Yakin ingin menghapus {nama}?")
        if jawab != QMessageBox.StandardButton.Yes:
            return

        berhasil, pesan = hapus_pengguna(self.user["role"], self.user["id_user"], id_user)
        if berhasil:
            QMessageBox.information(self, "Berhasil", pesan)
            self.muat_data()
        else:
            QMessageBox.warning(self, "Tidak dapat dihapus", pesan)