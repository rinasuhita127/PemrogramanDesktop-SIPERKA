import hashlib
import hmac
import os

from functions.db import get_connection
from config.settings import ROLE_ADMIN, ROLE_OPERATOR

# Makin besar angka ini, makin sulit password ditebak (tapi sedikit lebih lambat)
JUMLAH_ITERASI = 200_000


def hash_password(password):
    """Mengubah password jadi teks acak berformat 'salt$hash'.
    Salt dibuat acak, jadi dua password yang sama menghasilkan hash berbeda."""
    salt = os.urandom(16)
    hasil = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, JUMLAH_ITERASI
    )
    return salt.hex() + "$" + hasil.hex()


def cek_password(password, tersimpan):
    """Mencocokkan password yang diketik dengan hash di database."""
    try:
        salt_hex, hash_hex = tersimpan.split("$")
        salt = bytes.fromhex(salt_hex)
    except ValueError:
        return False
    hasil = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, JUMLAH_ITERASI
    )
    # compare_digest membandingkan dengan aman (tidak bocor lewat waktu proses)
    return hmac.compare_digest(hasil.hex(), hash_hex)


def isi_akun_awal():
    """Membuat 1 akun admin dan 1 akun operator kalau tabel users masih kosong."""
    conn = get_connection()
    jumlah = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    if jumlah == 0:
        akun = [
            ("admin", "admin123", "Administrator", ROLE_ADMIN),
            ("operator", "operator123", "Petugas Operator", ROLE_OPERATOR),
        ]
        for username, password, nama, role in akun:
            conn.execute(
                """INSERT INTO users (username, password_hash, nama_lengkap, role)
                   VALUES (?, ?, ?, ?)""",
                (username, hash_password(password), nama, role),
            )
        conn.commit()
    conn.close()


def verifikasi_login(username, password):
    """Mengembalikan data user (dictionary) kalau login benar, atau None kalau salah."""
    username = username.strip()
    if username == "" or password == "":
        return None

    conn = get_connection()
    baris = conn.execute(
        "SELECT * FROM users WHERE username = ?", (username,)
    ).fetchone()
    conn.close()

    if baris is None:
        return None
    if not cek_password(password, baris["password_hash"]):
        return None

    # Hash password tidak ikut dikembalikan, karena tidak dibutuhkan tampilan
    return {
        "id_user": baris["id_user"],
        "username": baris["username"],
        "nama_lengkap": baris["nama_lengkap"],
        "role": baris["role"],
    }