import os

# Lokasi folder utama project (SIPERKA/)
# settings.py ada di SIPERKA/source_code/config/, jadi naik 3 tingkat
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Lokasi file database SQLite
DB_PATH = os.path.join(BASE_DIR, "database", "siperka.db")

APP_NAME = "SIPERKA"
APP_FULL_NAME = "Sistem Peminjaman Ruangan Kampus"

# Role pengguna
ROLE_ADMIN = "admin"
ROLE_OPERATOR = "operator"

# Status pengajuan
STATUS_DIAJUKAN = "Diajukan"
STATUS_DISETUJUI = "Disetujui"
STATUS_DITOLAK = "Ditolak"
STATUS_SELESAI = "Selesai"
STATUS_DIBATALKAN = "Dibatalkan"
DAFTAR_STATUS = [STATUS_DIAJUKAN, STATUS_DISETUJUI, STATUS_DITOLAK,
                 STATUS_SELESAI, STATUS_DIBATALKAN]