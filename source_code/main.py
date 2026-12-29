import sys

from PySide6.QtWidgets import QApplication, QDialog

from functions.db import inisialisasi_database
from functions.auth import isi_akun_awal
from forms.login import LoginDialog
from forms.main_window import MainWindow


def main():
    # 1. Siapkan database dan akun awal (aman dipanggil berulang)
    inisialisasi_database()
    isi_akun_awal()

    app = QApplication(sys.argv)

    # 2. Ulangi: login -> jendela utama -> (kalau Keluar) kembali ke login
    while True:
        login = LoginDialog()
        if login.exec() != QDialog.DialogCode.Accepted:
            break  # login ditutup tanpa masuk, aplikasi selesai

        jendela = MainWindow(login.user)
        jendela.show()
        app.exec()  # berhenti di sini sampai jendela utama ditutup

        if not jendela.logout:
            break  # ditutup lewat tombol X, aplikasi selesai

    sys.exit(0)


if __name__ == "__main__":
    main()