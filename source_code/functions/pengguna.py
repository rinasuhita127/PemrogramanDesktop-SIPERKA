import sqlite3

from functions.db import get_connection
from functions.auth import hash_password
from config.settings import ROLE_ADMIN, ROLE_OPERATOR

DAFTAR_ROLE = [ROLE_ADMIN, ROLE_OPERATOR]
PASSWORD_MINIMAL = 6


def ambil_semua_pengguna(kata="", role="Semua"):
    """READ + pencarian. Hash password sengaja tidak ikut diambil."""
    sql = "SELECT id_user, username, nama_lengkap, role FROM users WHERE 1=1"
    params = []

    if kata.strip() != "":
        sql += " AND (username LIKE ? OR nama_lengkap LIKE ?)"
        like = f"%{kata.strip()}%"
        params += [like, like]

    if role != "Semua":
        sql += " AND role = ?"
        params.append(role)

    sql += " ORDER BY role, username"

    conn = get_connection()
    hasil = conn.execute(sql, params).fetchall()
    conn.close()
    return hasil


def ambil_satu_pengguna(id_user):
    conn = get_connection()
    baris = conn.execute(
        "SELECT id_user, username, nama_lengkap, role FROM users WHERE id_user = ?",
        (id_user,),
    ).fetchone()
    conn.close()
    return baris


def _periksa_input(username, nama_lengkap, role, password, wajib_password):
    """Mengembalikan pesan kesalahan, atau None kalau semuanya benar."""
    if username.strip() == "":
        return "Username wajib diisi."
    if " " in username.strip():
        return "Username tidak boleh mengandung spasi."
    if nama_lengkap.strip() == "":
        return "Nama lengkap wajib diisi."
    if role not in DAFTAR_ROLE:
        return "Role tidak valid."
    if wajib_password or password != "":
        if len(password) < PASSWORD_MINIMAL:
            return f"Password minimal {PASSWORD_MINIMAL} karakter."
    return None


def tambah_pengguna(role_pelaku, username, password, nama_lengkap, role):
    """CREATE. Hanya Admin. Mengembalikan (berhasil, pesan)."""
    if role_pelaku != ROLE_ADMIN:
        return False, "Hanya Admin yang dapat menambah pengguna."
    pesan = _periksa_input(username, nama_lengkap, role, password, wajib_password=True)
    if pesan:
        return False, pesan

    conn = get_connection()
    try:
        conn.execute(
            """INSERT INTO users (username, password_hash, nama_lengkap, role)
               VALUES (?, ?, ?, ?)""",
            (username.strip(), hash_password(password), nama_lengkap.strip(), role),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        return False, "Username sudah dipakai pengguna lain."
    finally:
        conn.close()
    return True, "Pengguna berhasil ditambahkan."


def ubah_pengguna(role_pelaku, id_pelaku, id_user, username, nama_lengkap, role,
                  password_baru=""):
    """UPDATE. Hanya Admin. Password dikosongkan = tidak diganti."""
    if role_pelaku != ROLE_ADMIN:
        return False, "Hanya Admin yang dapat mengubah pengguna."

    lama = ambil_satu_pengguna(id_user)
    if lama is None:
        return False, "Pengguna tidak ditemukan."

    # Admin tidak boleh menurunkan role akunnya sendiri (supaya tidak terkunci)
    if id_user == id_pelaku and role != lama["role"]:
        return False, "Role akun yang sedang dipakai tidak dapat diubah."

    pesan = _periksa_input(username, nama_lengkap, role, password_baru, wajib_password=False)
    if pesan:
        return False, pesan

    conn = get_connection()
    try:
        if password_baru != "":
            conn.execute(
                """UPDATE users SET username = ?, nama_lengkap = ?, role = ?,
                          password_hash = ?
                   WHERE id_user = ?""",
                (username.strip(), nama_lengkap.strip(), role,
                 hash_password(password_baru), id_user),
            )
        else:
            conn.execute(
                """UPDATE users SET username = ?, nama_lengkap = ?, role = ?
                   WHERE id_user = ?""",
                (username.strip(), nama_lengkap.strip(), role, id_user),
            )
        conn.commit()
    except sqlite3.IntegrityError:
        return False, "Username sudah dipakai pengguna lain."
    finally:
        conn.close()
    return True, "Data pengguna berhasil diubah."


def hapus_pengguna(role_pelaku, id_pelaku, id_user):
    """DELETE. Hanya Admin. Tidak boleh menghapus akun sendiri atau akun yang punya riwayat."""
    if role_pelaku != ROLE_ADMIN:
        return False, "Hanya Admin yang dapat menghapus pengguna."
    if id_user == id_pelaku:
        return False, "Akun yang sedang dipakai tidak dapat dihapus."

    conn = get_connection()
    jumlah = conn.execute(
        "SELECT COUNT(*) FROM peminjaman WHERE id_user = ? OR id_admin = ?",
        (id_user, id_user),
    ).fetchone()[0]

    if jumlah > 0:
        conn.close()
        return False, (f"Pengguna ini tercatat pada {jumlah} pengajuan peminjaman, "
                       "jadi tidak dapat dihapus agar riwayat tetap utuh.")

    conn.execute("DELETE FROM users WHERE id_user = ?", (id_user,))
    conn.commit()
    conn.close()
    return True, "Pengguna berhasil dihapus."