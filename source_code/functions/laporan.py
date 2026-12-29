import csv

from functions.db import get_connection

NAMA_BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
              "Agustus", "September", "Oktober", "November", "Desember"]

KOLOM_PER_RUANGAN = ["Ruangan", "Total Pengajuan", "Disetujui", "Selesai",
                     "Ditolak", "Jam Terpakai"]
KOLOM_PER_BULAN = ["Bulan", "Total Pengajuan", "Disetujui", "Selesai",
                   "Ditolak", "Dibatalkan", "Jam Terpakai"]

# Lama pemakaian dalam menit = (jam selesai - jam mulai), dihitung dari teks 'HH:MM'
MENIT_SQL = """(CAST(substr(p.jam_selesai, 1, 2) AS INTEGER) * 60
              + CAST(substr(p.jam_selesai, 4, 2) AS INTEGER))
             - (CAST(substr(p.jam_mulai, 1, 2) AS INTEGER) * 60
              + CAST(substr(p.jam_mulai, 4, 2) AS INTEGER))"""


def rekap_per_ruangan(bulan, tahun):
    """Rekap tiap ruangan. bulan = 1..12, atau 0 untuk satu tahun penuh.
    Jam terpakai hanya menghitung pengajuan Disetujui dan Selesai."""
    awalan = f"{tahun:04d}-{bulan:02d}" if bulan else f"{tahun:04d}"

    sql = f"""
        SELECT r.nama_ruangan,
               COUNT(p.id_peminjaman) AS total,
               COALESCE(SUM(p.status = 'Disetujui'), 0) AS disetujui,
               COALESCE(SUM(p.status = 'Selesai'), 0) AS selesai,
               COALESCE(SUM(p.status = 'Ditolak'), 0) AS ditolak,
               COALESCE(SUM(CASE WHEN p.status IN ('Disetujui', 'Selesai')
                                 THEN {MENIT_SQL} END), 0) AS menit
        FROM ruangan r
        LEFT JOIN peminjaman p
               ON p.id_ruangan = r.id_ruangan AND p.tanggal LIKE ?
        GROUP BY r.id_ruangan
        ORDER BY r.gedung, r.nama_ruangan
    """
    conn = get_connection()
    hasil = conn.execute(sql, (awalan + "%",)).fetchall()
    conn.close()

    return [
        [h["nama_ruangan"], h["total"], h["disetujui"], h["selesai"],
         h["ditolak"], round(h["menit"] / 60, 1)]
        for h in hasil
    ]


def rekap_per_bulan(tahun):
    """Rekap 12 bulan dalam satu tahun (bulan tanpa pengajuan tetap tampil dengan angka 0)."""
    sql = f"""
        SELECT CAST(substr(p.tanggal, 6, 2) AS INTEGER) AS bulan,
               COUNT(*) AS total,
               SUM(p.status = 'Disetujui') AS disetujui,
               SUM(p.status = 'Selesai') AS selesai,
               SUM(p.status = 'Ditolak') AS ditolak,
               SUM(p.status = 'Dibatalkan') AS dibatalkan,
               COALESCE(SUM(CASE WHEN p.status IN ('Disetujui', 'Selesai')
                                 THEN {MENIT_SQL} END), 0) AS menit
        FROM peminjaman p
        WHERE substr(p.tanggal, 1, 4) = ?
        GROUP BY bulan
    """
    conn = get_connection()
    hasil = {h["bulan"]: h for h in conn.execute(sql, (f"{tahun:04d}",)).fetchall()}
    conn.close()

    baris = []
    for nomor, nama in enumerate(NAMA_BULAN, start=1):
        h = hasil.get(nomor)
        if h is None:
            baris.append([nama, 0, 0, 0, 0, 0, 0.0])
        else:
            baris.append([nama, h["total"], h["disetujui"], h["selesai"],
                          h["ditolak"], h["dibatalkan"], round(h["menit"] / 60, 1)])
    return baris


def ekspor_csv(path, kolom, baris):
    """Menyimpan rekap ke file CSV (utf-8-sig supaya rapi saat dibuka di Excel)."""
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        penulis = csv.writer(f)
        penulis.writerow(kolom)
        penulis.writerows(baris)