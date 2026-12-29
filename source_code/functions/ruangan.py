import sqlite3

from functions.db import get_connection

DAFTAR_JENIS = ["Ruang Kelas", "Laboratorium", "Lantai Gedung",
                "Aula/Gedung Pertemuan", "Lainnya"]
DAFTAR_STATUS_RUANGAN = ["aktif", "nonaktif"]


def ambil_semua_ruangan(kata="", jenis="Semua"):
    """READ + pencarian. Bisa difilter dengan kata (nama/kode/gedung) dan jenis."""
    sql = "SELECT * FROM ruangan WHERE 1=1"   # 1=1 hanya supaya kondisi bisa ditambah dengan AND
    params = []

    if kata.strip() != "":
        sql += " AND (nama_ruangan LIKE ? OR kode_ruangan LIKE ? OR gedung LIKE ?)"
        like = f"%{kata.strip()}%"
        params += [like, like, like]

    if jenis != "Semua":
        sql += " AND jenis = ?"
        params.append(jenis)

    sql += " ORDER BY gedung, nama_ruangan"

    conn = get_connection()
    hasil = conn.execute(sql, params).fetchall()
    conn.close()
    return hasil


def ambil_satu_ruangan(id_ruangan):
    """Mengambil satu ruangan berdasarkan id (untuk mengisi form ubah)."""
    conn = get_connection()
    baris = conn.execute(
        "SELECT * FROM ruangan WHERE id_ruangan = ?", (id_ruangan,)
    ).fetchone()
    conn.close()
    return baris


def _periksa_input(nama, jenis, kapasitas):
    """Validasi input. Mengembalikan pesan kesalahan, atau None kalau semuanya benar."""
    if nama.strip() == "":
        return "Nama ruangan wajib diisi."
    if jenis.strip() == "":
        return "Jenis ruangan wajib dipilih."
    try:
        if int(kapasitas) <= 0:
            return "Kapasitas harus lebih dari 0."
    except (ValueError, TypeError):
        return "Kapasitas harus berupa angka."
    return None


def tambah_ruangan(kode, nama, gedung, jenis, kapasitas, fasilitas, status):
    """CREATE. Mengembalikan (berhasil, pesan)."""
    pesan = _periksa_input(nama, jenis, kapasitas)
    if pesan:
        return False, pesan

    conn = get_connection()
    try:
        conn.execute(
            """INSERT INTO ruangan
               (kode_ruangan, nama_ruangan, gedung, jenis, kapasitas, fasilitas, status)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (kode.strip() or None, nama.strip(), gedung.strip(), jenis,
             int(kapasitas), fasilitas.strip(), status),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        return False, "Kode ruangan sudah dipakai ruangan lain."
    finally:
        conn.close()
    return True, "Ruangan berhasil ditambahkan."


def ubah_ruangan(id_ruangan, kode, nama, gedung, jenis, kapasitas, fasilitas, status):
    """UPDATE. Mengembalikan (berhasil, pesan)."""
    pesan = _periksa_input(nama, jenis, kapasitas)
    if pesan:
        return False, pesan

    conn = get_connection()
    try:
        conn.execute(
            """UPDATE ruangan
               SET kode_ruangan = ?, nama_ruangan = ?, gedung = ?, jenis = ?,
                   kapasitas = ?, fasilitas = ?, status = ?
               WHERE id_ruangan = ?""",
            (kode.strip() or None, nama.strip(), gedung.strip(), jenis,
             int(kapasitas), fasilitas.strip(), status, id_ruangan),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        return False, "Kode ruangan sudah dipakai ruangan lain."
    finally:
        conn.close()
    return True, "Data ruangan berhasil diubah."


def hapus_ruangan(id_ruangan):
    """DELETE. Ruangan yang sudah punya pengajuan tidak boleh dihapus."""
    conn = get_connection()
    jumlah = conn.execute(
        "SELECT COUNT(*) FROM peminjaman WHERE id_ruangan = ?", (id_ruangan,)
    ).fetchone()[0]

    if jumlah > 0:
        conn.close()
        return False, (f"Ruangan ini sudah punya {jumlah} pengajuan peminjaman, "
                       "jadi tidak bisa dihapus. Ubah statusnya menjadi nonaktif saja.")

    conn.execute("DELETE FROM ruangan WHERE id_ruangan = ?", (id_ruangan,))
    conn.commit()
    conn.close()
    return True, "Ruangan berhasil dihapus."