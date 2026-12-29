from PySide6.QtCore import Qt, QDate, QTime
from PySide6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel, QLineEdit,
    QComboBox, QDateEdit, QTimeEdit, QPushButton, QDialogButtonBox, QCheckBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView,
    QMessageBox, QInputDialog
)

from functions.peminjaman import (
    ambil_semua_pengajuan, ambil_satu_pengajuan, tambah_pengajuan, ubah_pengajuan,
    setujui, tolak, batalkan, selesaikan
)
from functions.ruangan import ambil_semua_ruangan, ambil_satu_ruangan
from config.settings import DAFTAR_STATUS, ROLE_ADMIN, STATUS_DIAJUKAN


class PengajuanDialog(QDialog):
    """Form tambah / ubah pengajuan. Kalau id_peminjaman diisi, berarti mode ubah."""

    def __init__(self, parent, user, id_peminjaman=None):
        super().__init__(parent)
        self.user = user
        self.id_peminjaman = id_peminjaman
        self.setWindowTitle("Ubah Pengajuan" if id_peminjaman else "Tambah Pengajuan")
        self.setMinimumWidth(460)
        self.buat_tampilan()
        if id_peminjaman is not None:
            self.isi_form()

    def buat_tampilan(self):
        self.input_nama = QLineEdit()
        self.input_nama.setPlaceholderText("Nama peminjam / penanggung jawab")
        self.input_asal = QLineEdit()
        self.input_asal.setPlaceholderText("Contoh: UKM-FT..., Jurusan TIF")
        self.input_kontak = QLineEdit()
        self.input_kontak.setPlaceholderText("Nomor HP / WhatsApp")
        self.input_surat = QLineEdit()
        self.input_surat.setPlaceholderText("Nomor surat permohonan")
        self.input_kegiatan = QLineEdit()
        self.input_kegiatan.setPlaceholderText("Contoh: Study Club")

        # Pilihan ruangan: hanya yang aktif. Teks tampil = nama, data tersembunyi = id
        self.combo_ruangan = QComboBox()
        for r in ambil_semua_ruangan():
            if r["status"] == "aktif":
                self.combo_ruangan.addItem(r["nama_ruangan"], r["id_ruangan"])

        self.input_tanggal = QDateEdit(QDate.currentDate())
        self.input_tanggal.setCalendarPopup(True)
        self.input_tanggal.setDisplayFormat("yyyy-MM-dd")
        if self.id_peminjaman is None:
            self.input_tanggal.setMinimumDate(QDate.currentDate())

        self.input_mulai = QTimeEdit(QTime(8, 0))
        self.input_mulai.setDisplayFormat("HH:mm")
        self.input_selesai = QTimeEdit(QTime(10, 0))
        self.input_selesai.setDisplayFormat("HH:mm")

        baris_jam = QHBoxLayout()
        baris_jam.addWidget(self.input_mulai)
        baris_jam.addWidget(QLabel("sampai"))
        baris_jam.addWidget(self.input_selesai)

        form = QFormLayout()
        form.addRow("Nama peminjam *", self.input_nama)
        form.addRow("Asal (UKM/unit)", self.input_asal)
        form.addRow("Kontak", self.input_kontak)
        form.addRow("No. surat", self.input_surat)
        form.addRow("Nama kegiatan *", self.input_kegiatan)
        form.addRow("Ruangan *", self.combo_ruangan)
        form.addRow("Tanggal *", self.input_tanggal)
        form.addRow("Jam *", baris_jam)

        tombol = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        tombol.button(QDialogButtonBox.StandardButton.Save).setText("Simpan")
        tombol.button(QDialogButtonBox.StandardButton.Cancel).setText("Batal")
        tombol.accepted.connect(self.simpan)
        tombol.rejected.connect(self.reject)

        layout = QVBoxLayout()
        layout.addLayout(form)
        layout.addWidget(QLabel("* wajib diisi. Sistem otomatis mengecek bentrok jadwal saat disimpan."))
        layout.addWidget(tombol)
        self.setLayout(layout)

    def isi_form(self):
        """Mengisi form dengan data lama (mode ubah)."""
        d = ambil_satu_pengajuan(self.id_peminjaman)
        self.input_nama.setText(d["nama_peminjam"])
        self.input_asal.setText(d["asal_peminjam"] or "")
        self.input_kontak.setText(d["kontak"] or "")
        self.input_surat.setText(d["no_surat"] or "")
        self.input_kegiatan.setText(d["nama_kegiatan"])
        self.input_tanggal.setDate(QDate.fromString(d["tanggal"], "yyyy-MM-dd"))
        self.input_mulai.setTime(QTime.fromString(d["jam_mulai"], "HH:mm"))
        self.input_selesai.setTime(QTime.fromString(d["jam_selesai"], "HH:mm"))

        # Kalau ruangan lamanya sudah nonaktif, tetap ditampilkan (validasi akan menolaknya)
        idx = self.combo_ruangan.findData(d["id_ruangan"])
        if idx == -1:
            r = ambil_satu_ruangan(d["id_ruangan"])
            self.combo_ruangan.addItem(f"{r['nama_ruangan']} (nonaktif)", r["id_ruangan"])
            idx = self.combo_ruangan.count() - 1
        self.combo_ruangan.setCurrentIndex(idx)

    def simpan(self):
        id_ruangan = self.combo_ruangan.currentData()
        tanggal = self.input_tanggal.date().toString("yyyy-MM-dd")
        mulai = self.input_mulai.time().toString("HH:mm")
        selesai = self.input_selesai.time().toString("HH:mm")

        isian = (
            id_ruangan,
            self.input_nama.text(), self.input_asal.text(), self.input_kontak.text(),
            self.input_surat.text(), self.input_kegiatan.text(),
            tanggal, mulai, selesai,
        )

        if self.id_peminjaman is None:
            berhasil, pesan, _ = tambah_pengajuan(id_ruangan, self.user["id_user"], *isian[1:])
        else:
            berhasil, pesan = ubah_pengajuan(self.id_peminjaman, *isian)

        if berhasil:
            QMessageBox.information(self, "Berhasil", pesan)
            self.accept()
        else:
            QMessageBox.warning(self, "Data belum benar", pesan)


class PengajuanPage(QWidget):
    """Halaman daftar pengajuan. Tombol persetujuan hanya tampil untuk Admin."""

    def __init__(self, user):
        super().__init__()
        self.user = user
        self.is_admin = user["role"] == ROLE_ADMIN

        judul = QLabel("Pengajuan Peminjaman")
        judul.setStyleSheet("font-size: 22px; font-weight: bold;")

        # Baris pencarian dan filter
        self.input_cari = QLineEdit()
        self.input_cari.setPlaceholderText("Cari peminjam, kegiatan, no. surat, atau ruangan...")
        self.combo_status = QComboBox()
        self.combo_status.addItem("Semua")
        self.combo_status.addItems(DAFTAR_STATUS)
        self.cek_tanggal = QCheckBox("Tanggal:")
        self.filter_tanggal = QDateEdit(QDate.currentDate())
        self.filter_tanggal.setCalendarPopup(True)
        self.filter_tanggal.setDisplayFormat("yyyy-MM-dd")
        self.filter_tanggal.setEnabled(True)
        tombol_reset = QPushButton("Reset")

        baris_cari = QHBoxLayout()
        baris_cari.addWidget(self.input_cari, 1)
        baris_cari.addWidget(QLabel("Status:"))
        baris_cari.addWidget(self.combo_status)
        baris_cari.addWidget(self.cek_tanggal)
        baris_cari.addWidget(self.filter_tanggal)
        baris_cari.addWidget(tombol_reset)

        # Tabel
        self.tabel = QTableWidget(0, 9)
        self.tabel.setHorizontalHeaderLabels(
            ["No", "Peminjam", "Asal", "Kegiatan", "Ruangan",
             "Tanggal", "Jam", "No. Surat", "Status"]
        )
        self.tabel.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabel.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabel.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tabel.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)

        # Keterangan pengajuan yang sedang dipilih (kontak dan alasan penolakan)
        self.label_detail = QLabel("Pilih satu pengajuan untuk melihat kontak dan keterangannya.")
        self.label_detail.setWordWrap(True)
        self.label_jumlah = QLabel("")

        # Tombol aksi
        tombol_tambah = QPushButton("Tambah")
        tombol_ubah = QPushButton("Ubah")
        tombol_batal = QPushButton("Batalkan")
        self.tombol_setuju = QPushButton("Setujui")
        self.tombol_tolak = QPushButton("Tolak")
        self.tombol_selesai = QPushButton("Selesai")

        baris_tombol = QHBoxLayout()
        baris_tombol.addWidget(tombol_tambah)
        baris_tombol.addWidget(tombol_ubah)
        baris_tombol.addWidget(tombol_batal)
        baris_tombol.addStretch()
        baris_tombol.addWidget(self.tombol_setuju)
        baris_tombol.addWidget(self.tombol_tolak)
        baris_tombol.addWidget(self.tombol_selesai)

        # Tombol persetujuan hanya untuk Admin
        for t in (self.tombol_setuju, self.tombol_tolak, self.tombol_selesai):
            t.setVisible(self.is_admin)

        layout = QVBoxLayout()
        layout.addWidget(judul)
        layout.addLayout(baris_cari)
        layout.addWidget(self.tabel)
        layout.addWidget(self.label_detail)
        layout.addWidget(self.label_jumlah)
        layout.addLayout(baris_tombol)
        self.setLayout(layout)

        # Menyambungkan aksi
        self.input_cari.textChanged.connect(self.muat_data)
        self.combo_status.currentTextChanged.connect(self.muat_data)
        self.cek_tanggal.toggled.connect(self.atur_filter_tanggal)
        self.filter_tanggal.dateChanged.connect(self.muat_data)
        tombol_reset.clicked.connect(self.reset_filter)
        self.tabel.itemSelectionChanged.connect(self.tampil_detail)
        self.tabel.doubleClicked.connect(self.ubah)
        tombol_tambah.clicked.connect(self.tambah)
        tombol_ubah.clicked.connect(self.ubah)
        tombol_batal.clicked.connect(self.batalkan_pengajuan)
        self.tombol_setuju.clicked.connect(self.setujui_pengajuan)
        self.tombol_tolak.clicked.connect(self.tolak_pengajuan)
        self.tombol_selesai.clicked.connect(self.selesaikan_pengajuan)

    # ---------- tampilan data ----------
    def atur_filter_tanggal(self, aktif):
        self.filter_tanggal.setEnabled(aktif)
        self.muat_data()

    def muat_data(self):
        """Mengisi tabel sesuai kata pencarian, status, dan tanggal."""
        tanggal = ""
        if self.cek_tanggal.isChecked():
            tanggal = self.filter_tanggal.date().toString("yyyy-MM-dd")

        baris = ambil_semua_pengajuan(
            self.input_cari.text(), self.combo_status.currentText(), tanggal
        )
        self.tabel.setRowCount(len(baris))
        for i, r in enumerate(baris):
            nilai = [
                str(i + 1), r["nama_peminjam"], r["asal_peminjam"] or "",
                r["nama_kegiatan"], r["nama_ruangan"], r["tanggal"],
                f"{r['jam_mulai']} - {r['jam_selesai']}", r["no_surat"] or "", r["status"],
            ]
            for kolom, isi in enumerate(nilai):
                self.tabel.setItem(i, kolom, QTableWidgetItem(isi))
            # id disimpan tersembunyi di kolom pertama
            self.tabel.item(i, 0).setData(Qt.ItemDataRole.UserRole, r["id_peminjaman"])

        self.label_jumlah.setText(f"Menampilkan {len(baris)} pengajuan")
        self.tampil_detail()

    def reset_filter(self):
        self.input_cari.clear()
        self.combo_status.setCurrentIndex(0)
        self.cek_tanggal.setChecked(False)

    def tampil_detail(self):
        """Menampilkan kontak, petugas, dan alasan penolakan untuk baris terpilih."""
        baris = self.tabel.currentRow()
        if baris < 0 or not self.tabel.item(baris, 0):
            self.label_detail.setText("Pilih satu pengajuan untuk melihat kontak dan keterangannya.")
            return
        d = ambil_satu_pengajuan(self.tabel.item(baris, 0).data(Qt.ItemDataRole.UserRole))
        if d is None:
            return
        teks = f"Kontak: {d['kontak'] or '-'}   |   Status: {d['status']}"
        if d["catatan"]:
            teks += f"   |   Alasan penolakan: {d['catatan']}"
        self.label_detail.setText(teks)

    # ---------- bantu ----------
    def terpilih(self):
        """Mengembalikan (id, status) baris yang dipilih, atau (None, None)."""
        baris = self.tabel.currentRow()
        if baris < 0:
            QMessageBox.information(self, "Pilih data", "Klik salah satu pengajuan di tabel dulu.")
            return None, None
        id_p = self.tabel.item(baris, 0).data(Qt.ItemDataRole.UserRole)
        return id_p, self.tabel.item(baris, 8).text()

    def tampilkan_hasil(self, berhasil, pesan):
        if berhasil:
            QMessageBox.information(self, "Berhasil", pesan)
            self.muat_data()
        else:
            QMessageBox.warning(self, "Tidak dapat diproses", pesan)

    # ---------- aksi ----------
    def tambah(self):
        dialog = PengajuanDialog(self, self.user)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.muat_data()

    def ubah(self):
        id_p, status = self.terpilih()
        if id_p is None:
            return
        if status != STATUS_DIAJUKAN:
            QMessageBox.warning(self, "Tidak dapat diubah",
                                f"Pengajuan berstatus {status} tidak dapat diubah.")
            return
        dialog = PengajuanDialog(self, self.user, id_p)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.muat_data()

    def batalkan_pengajuan(self):
        id_p, _ = self.terpilih()
        if id_p is None:
            return
        if QMessageBox.question(self, "Batalkan", "Yakin ingin membatalkan pengajuan ini?") \
                != QMessageBox.StandardButton.Yes:
            return
        self.tampilkan_hasil(*batalkan(id_p, self.user["role"]))

    def setujui_pengajuan(self):
        id_p, _ = self.terpilih()
        if id_p is None:
            return
        if QMessageBox.question(self, "Setujui", "Setujui pengajuan ini?") \
                != QMessageBox.StandardButton.Yes:
            return
        self.tampilkan_hasil(*setujui(id_p, self.user["id_user"], self.user["role"]))

    def tolak_pengajuan(self):
        id_p, _ = self.terpilih()
        if id_p is None:
            return
        alasan, ok = QInputDialog.getText(self, "Tolak pengajuan", "Alasan penolakan:")
        if not ok:
            return
        self.tampilkan_hasil(*tolak(id_p, self.user["id_user"], self.user["role"], alasan))

    def selesaikan_pengajuan(self):
        id_p, _ = self.terpilih()
        if id_p is None:
            return
        self.tampilkan_hasil(*selesaikan(id_p, self.user["role"]))