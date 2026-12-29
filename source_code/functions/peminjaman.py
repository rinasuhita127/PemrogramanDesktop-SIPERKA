from datetime import date, datetime

from functions.db import get_connection
from config.settings import (
    DAFTAR_STATUS, ROLE_ADMIN, STATUS_DIAJUKAN, STATUS_DISETUJUI,
    STATUS_DITOLAK, STATUS_SELESAI, STATUS_DIBATALKAN
)

# Bagian dashboard (dari P13)
def hitung_per_status():
    """Mengembalikan dictionary jumlah pengajuan per status."""
    hasil = {status: 0 for status in DAFTAR_STATUS}
    conn = get_connection()
    for baris in conn.execute(
        "SELECT status, COUNT(*) AS jumlah FROM peminjaman GROUP BY status"
    ):
        hasil[baris["status"]] = baris["jumlah"]
    conn.close()
    return hasil


def ambil_terpakai_hari_ini():
    """Daftar ruangan yang dipakai hari ini (hanya yang berstatus Disetujui)."""
    hari_ini = date.today().isoformat()
    conn = get_connection()
    baris = conn.execute(
        """SELECT r.nama_ruangan, p.jam_mulai, p.jam_selesai,
                  p.nama_kegiatan, p.nama_peminjam
           FROM peminjaman p
           JOIN ruangan r ON r.id_ruangan = p.id_ruangan
           WHERE p.tanggal = ? AND p.status = 'Disetujui'
           ORDER BY p.jam_mulai""",
        (hari_ini,),
    ).fetchall()
    conn.close()
    return baris

# Proses bisnis: validasi dan cek bentrok
def cek_bentrok(id_ruangan, tanggal, jam_mulai, jam_selesai, kecuali_id=0):
    """Mencari pengajuan Disetujui di ruangan dan tanggal yang sama dengan jam tumpang tindih.
    kecuali_id dipakai supaya pengajuan tidak dianggap bentrok dengan dirinya sendiri."""
    conn = get_connection()
    hasil = conn.execute(
        """SELECT nama_kegiatan, nama_peminjam, jam_mulai, jam_selesai
           FROM peminjaman
           WHERE id_ruangan = ?
             AND tanggal = ?
             AND status = 'Disetujui'
             AND jam_mulai < ?
             AND jam_selesai > ?
             AND id_peminjaman <> ?""",
        (id_ruangan, tanggal, jam_selesai, jam_mulai, kecuali_id),
    ).fetchall()
    conn.close()
    return hasil


def _pesan_bentrok(daftar):
    b = daftar[0]
    return (f"Bentrok dengan kegiatan '{b['nama_kegiatan']}' ({b['nama_peminjam']}) "
            f"pukul {b['jam_mulai']}-{b['jam_selesai']}.")


def _validasi(id_ruangan, nama_peminjam, nama_kegiatan, tanggal,
              jam_mulai, jam_selesai, kecuali_id=0):
    """Memeriksa semua aturan input. Mengembalikan (pesan, tanggal, mulai, selesai).
    pesan = None kalau semuanya benar; tanggal dan jam dikembalikan dalam format rapi."""
    if nama_peminjam.strip() == "":
        return "Nama peminjam wajib diisi.", None, None, None
    if nama_kegiatan.strip() == "":
        return "Nama kegiatan wajib diisi.", None, None, None

    # Format dan urutan waktu
    try:
        t = datetime.strptime(tanggal, "%Y-%m-%d").date()
        m = datetime.strptime(jam_mulai, "%H:%M").strftime("%H:%M")
        s = datetime.strptime(jam_selesai, "%H:%M").strftime("%H:%M")
    except ValueError:
        return "Format tanggal (YYYY-MM-DD) atau jam (HH:MM) tidak benar.", None, None, None
    if s <= m:
        return "Jam selesai harus lebih besar dari jam mulai.", None, None, None
    if t < date.today():
        return "Tanggal pengajuan tidak boleh sebelum hari ini.", None, None, None

    # Ruangan harus ada dan aktif
    conn = get_connection()
    ruang = conn.execute(
        "SELECT status FROM ruangan WHERE id_ruangan = ?", (id_ruangan,)
    ).fetchone()
    conn.close()
    if ruang is None:
        return "Ruangan tidak ditemukan.", None, None, None
    if ruang["status"] != "aktif":
        return "Ruangan sedang nonaktif dan tidak dapat dipinjam.", None, None, None

    # Cek bentrok terhadap pengajuan yang sudah disetujui
    bentrok = cek_bentrok(id_ruangan, t.isoformat(), m, s, kecuali_id)
    if bentrok:
        return _pesan_bentrok(bentrok), None, None, None

    return None, t.isoformat(), m, s


# CRUD pengajuan
def ambil_semua_pengajuan(kata="", status="Semua", tanggal=""):
    """READ + pencarian. kata dicari di peminjam, kegiatan, no. surat, dan nama ruangan."""
    sql = """SELECT p.*, r.nama_ruangan, u.nama_lengkap AS petugas
             FROM peminjaman p
             JOIN ruangan r ON r.id_ruangan = p.id_ruangan
             JOIN users u ON u.id_user = p.id_user
             WHERE 1=1"""
    params = []

    if kata.strip() != "":
        sql += """ AND (p.nama_peminjam LIKE ? OR p.nama_kegiatan LIKE ?
                        OR p.no_surat LIKE ? OR r.nama_ruangan LIKE ?)"""
        like = f"%{kata.strip()}%"
        params += [like, like, like, like]

    if status != "Semua":
        sql += " AND p.status = ?"
        params.append(status)

    if tanggal.strip() != "":
        sql += " AND p.tanggal = ?"
        params.append(tanggal.strip())

    sql += " ORDER BY p.tanggal DESC, p.jam_mulai"

    conn = get_connection()
    hasil = conn.execute(sql, params).fetchall()
    conn.close()
    return hasil


def ambil_satu_pengajuan(id_peminjaman):
    conn = get_connection()
    baris = conn.execute(
        "SELECT * FROM peminjaman WHERE id_peminjaman = ?", (id_peminjaman,)
    ).fetchone()
    conn.close()
    return baris


def tambah_pengajuan(id_ruangan, id_user, nama_peminjam, asal_peminjam, kontak,
                     no_surat, nama_kegiatan, tanggal, jam_mulai, jam_selesai):
    """CREATE. Mengembalikan (berhasil, pesan, id_baru)."""
    pesan, t, m, s = _validasi(id_ruangan, nama_peminjam, nama_kegiatan,
                               tanggal, jam_mulai, jam_selesai)
    if pesan:
        return False, pesan, None

    conn = get_connection()
    cur = conn.execute(
        """INSERT INTO peminjaman
           (id_ruangan, id_user, nama_peminjam, asal_peminjam, kontak, no_surat,
            nama_kegiatan, tanggal, jam_mulai, jam_selesai, status)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (id_ruangan, id_user, nama_peminjam.strip(), asal_peminjam.strip(),
         kontak.strip(), no_surat.strip(), nama_kegiatan.strip(), t, m, s,
         STATUS_DIAJUKAN),
    )
    id_baru = cur.lastrowid
    conn.commit()
    conn.close()
    return True, "Pengajuan berhasil disimpan dengan status Diajukan.", id_baru


def ubah_pengajuan(id_peminjaman, id_ruangan, nama_peminjam, asal_peminjam, kontak,
                   no_surat, nama_kegiatan, tanggal, jam_mulai, jam_selesai):
    """UPDATE. Hanya pengajuan berstatus Diajukan yang boleh diubah."""
    data = ambil_satu_pengajuan(id_peminjaman)
    if data is None:
        return False, "Pengajuan tidak ditemukan."
    if data["status"] != STATUS_DIAJUKAN:
        return False, f"Pengajuan berstatus {data['status']} tidak dapat diubah."

    pesan, t, m, s = _validasi(id_ruangan, nama_peminjam, nama_kegiatan,
                               tanggal, jam_mulai, jam_selesai, id_peminjaman)
    if pesan:
        return False, pesan

    conn = get_connection()
    conn.execute(
        """UPDATE peminjaman
           SET id_ruangan = ?, nama_peminjam = ?, asal_peminjam = ?, kontak = ?,
               no_surat = ?, nama_kegiatan = ?, tanggal = ?, jam_mulai = ?,
               jam_selesai = ?
           WHERE id_peminjaman = ?""",
        (id_ruangan, nama_peminjam.strip(), asal_peminjam.strip(), kontak.strip(),
         no_surat.strip(), nama_kegiatan.strip(), t, m, s, id_peminjaman),
    )
    conn.commit()
    conn.close()
    return True, "Pengajuan berhasil diubah."


# Proses bisnis: perubahan status (dijaga per role)
def _simpan_status(id_peminjaman, status_baru, id_admin=None, catatan=None):
    conn = get_connection()
    conn.execute(
        """UPDATE peminjaman
           SET status = ?, id_admin = COALESCE(?, id_admin), catatan = COALESCE(?, catatan)
           WHERE id_peminjaman = ?""",
        (status_baru, id_admin, catatan, id_peminjaman),
    )
    conn.commit()
    conn.close()


def setujui(id_peminjaman, id_admin, role):
    """Hanya Admin. Pengecekan bentrok diulang sebagai penentu akhir."""
    if role != ROLE_ADMIN:
        return False, "Hanya Admin yang dapat menyetujui pengajuan."
    data = ambil_satu_pengajuan(id_peminjaman)
    if data is None:
        return False, "Pengajuan tidak ditemukan."
    if data["status"] != STATUS_DIAJUKAN:
        return False, f"Pengajuan berstatus {data['status']}, hanya yang Diajukan dapat disetujui."

    bentrok = cek_bentrok(data["id_ruangan"], data["tanggal"], data["jam_mulai"],
                          data["jam_selesai"], id_peminjaman)
    if bentrok:
        return False, "Tidak dapat disetujui. " + _pesan_bentrok(bentrok)

    _simpan_status(id_peminjaman, STATUS_DISETUJUI, id_admin=id_admin)
    return True, "Pengajuan disetujui."


def tolak(id_peminjaman, id_admin, role, alasan):
    """Hanya Admin. Alasan wajib diisi."""
    if role != ROLE_ADMIN:
        return False, "Hanya Admin yang dapat menolak pengajuan."
    if alasan.strip() == "":
        return False, "Alasan penolakan wajib diisi."
    data = ambil_satu_pengajuan(id_peminjaman)
    if data is None:
        return False, "Pengajuan tidak ditemukan."
    if data["status"] != STATUS_DIAJUKAN:
        return False, f"Pengajuan berstatus {data['status']}, hanya yang Diajukan dapat ditolak."

    _simpan_status(id_peminjaman, STATUS_DITOLAK, id_admin=id_admin, catatan=alasan.strip())
    return True, "Pengajuan ditolak."


def batalkan(id_peminjaman, role):
    """Operator hanya boleh membatalkan yang Diajukan. Admin juga boleh membatalkan yang Disetujui."""
    data = ambil_satu_pengajuan(id_peminjaman)
    if data is None:
        return False, "Pengajuan tidak ditemukan."

    if data["status"] == STATUS_DIAJUKAN:
        pass  # Operator dan Admin boleh
    elif data["status"] == STATUS_DISETUJUI:
        if role != ROLE_ADMIN:
            return False, "Pengajuan yang sudah disetujui hanya dapat dibatalkan oleh Admin."
    else:
        return False, f"Pengajuan berstatus {data['status']} tidak dapat dibatalkan."

    _simpan_status(id_peminjaman, STATUS_DIBATALKAN)
    return True, "Pengajuan dibatalkan."


def selesaikan(id_peminjaman, role):
    """Hanya Admin, dan hanya untuk pengajuan yang Disetujui."""
    if role != ROLE_ADMIN:
        return False, "Hanya Admin yang dapat menandai pengajuan selesai."
    data = ambil_satu_pengajuan(id_peminjaman)
    if data is None:
        return False, "Pengajuan tidak ditemukan."
    if data["status"] != STATUS_DISETUJUI:
        return False, "Hanya pengajuan yang Disetujui dapat ditandai selesai."

    _simpan_status(id_peminjaman, STATUS_SELESAI)
    return True, "Pengajuan ditandai selesai."