import os
import sqlite3

from config.settings import DB_PATH

def get_connection():
    """Membuka koneksi ke database SQLite."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row            # hasil query bisa dibaca per nama kolom
    conn.execute("PRAGMA foreign_keys = ON")  # aktifkan foreign key di setiap koneksi
    return conn


def buat_tabel():
    """Membuat 3 tabel kalau belum ada."""
    conn = get_connection()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id_user INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            nama_lengkap TEXT NOT NULL,
            role TEXT NOT NULL CHECK (role IN ('admin','operator'))
        );

        CREATE TABLE IF NOT EXISTS ruangan (
            id_ruangan INTEGER PRIMARY KEY AUTOINCREMENT,
            kode_ruangan TEXT UNIQUE,
            nama_ruangan TEXT NOT NULL,
            gedung TEXT,
            jenis TEXT NOT NULL,
            kapasitas INTEGER CHECK (kapasitas > 0),
            fasilitas TEXT,
            status TEXT NOT NULL DEFAULT 'aktif' CHECK (status IN ('aktif','nonaktif'))
        );

        CREATE TABLE IF NOT EXISTS peminjaman (
            id_peminjaman INTEGER PRIMARY KEY AUTOINCREMENT,
            id_ruangan INTEGER NOT NULL,
            id_user INTEGER NOT NULL,
            id_admin INTEGER,
            nama_peminjam TEXT NOT NULL,
            asal_peminjam TEXT,
            kontak TEXT,
            no_surat TEXT,
            nama_kegiatan TEXT NOT NULL,
            tanggal TEXT NOT NULL,
            jam_mulai TEXT NOT NULL,
            jam_selesai TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Diajukan'
                   CHECK (status IN ('Diajukan','Disetujui','Ditolak','Selesai','Dibatalkan')),
            catatan TEXT,
            CHECK (jam_selesai > jam_mulai),
            FOREIGN KEY (id_ruangan) REFERENCES ruangan(id_ruangan),
            FOREIGN KEY (id_user) REFERENCES users(id_user),
            FOREIGN KEY (id_admin) REFERENCES users(id_user)
        );
    """)
    conn.commit()
    conn.close()


def isi_data_awal():
    """Mengisi beberapa ruangan contoh kalau tabel ruangan masih kosong."""
    conn = get_connection()
    jumlah = conn.execute("SELECT COUNT(*) FROM ruangan").fetchone()[0]
    if jumlah == 0:
        data = [
            ("F-203", "RKBF 203", "RKBF", "Ruang Kelas", 40, "Smart Board, AC", "aktif"),
            ("F-206", "RKBF 206", "RKBF", "Ruang Kelas", 40, "Smart Board, AC", "aktif"),
            ("EKSAK-JAI", "LAB Jaringan dan Inovasi", "LAB EKSAK", "Laboratorium", 40, "Proyektor, AC", "aktif"),
            ("CAKRA-L1", "Gedung Cakra Lantai 1", "Gedung Cakra", "Lantai Gedung", 300, "Panggung, Sound system", "aktif"),
            ("REKT-L10", "Gedung Rektorat Lantai 10", "Gedung Rektorat", "Lantai Gedung", 100, "Videotron, Sound system, AC", "aktif"),
            ("G-PERT", "Gedung Pertemuan R.P. Mohammad Noer", "Gedung Pertemuan", "Aula/Gedung Pertemuan", 1000, "Videotron, Sound system, AC", "aktif"),
            ("GSC", "Gedung Student Center", "Gedung Student Center", "Aula/Gedung Pertemuan", 400, "Panggung, Sound system, AC", "aktif")
        ]
        conn.executemany(
            """INSERT INTO ruangan
               (kode_ruangan, nama_ruangan, gedung, jenis, kapasitas, fasilitas, status)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            data,
        )
        conn.commit()
    conn.close()


def inisialisasi_database():
    """Dipanggil sekali saat aplikasi dijalankan."""
    buat_tabel()
    isi_data_awal()