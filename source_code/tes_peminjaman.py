from datetime import date, timedelta

from functions.db import get_connection, inisialisasi_database
from functions import peminjaman as pm

inisialisasi_database()
conn = get_connection()
id_admin = conn.execute("SELECT id_user FROM users WHERE username='admin'").fetchone()[0]
id_op = conn.execute("SELECT id_user FROM users WHERE username='operator'").fetchone()[0]
id_ruang = conn.execute("SELECT id_ruangan FROM ruangan WHERE status='aktif' LIMIT 1").fetchone()[0]
conn.close()

besok = (date.today() + timedelta(days=1)).isoformat()
kemarin = (date.today() - timedelta(days=1)).isoformat()


def cetak(judul, berhasil, pesan):
    print(f"{judul}\n   -> {'BERHASIL' if berhasil else 'DITOLAK '} | {pesan}")


ok, ps, id_a = pm.tambah_pengajuan(id_ruang, id_op, "Tes A", "UKM X", "0812", "TES-1", "Rapat A", besok, "10:00", "12:00")
cetak("1. Tambah pengajuan A (10:00-12:00)", ok, ps)

ok, ps, id_b = pm.tambah_pengajuan(id_ruang, id_op, "Tes B", "UKM Y", "0813", "TES-2", "Rapat B", besok, "11:00", "13:00")
cetak("2. Tambah pengajuan B (11:00-13:00), A belum disetujui", ok, ps)

ok, ps = pm.setujui(id_a, id_op, "operator")
cetak("3. Operator mencoba menyetujui A", ok, ps)

ok, ps = pm.setujui(id_a, id_admin, "admin")
cetak("4. Admin menyetujui A", ok, ps)

ok, ps = pm.setujui(id_b, id_admin, "admin")
cetak("5. Admin menyetujui B (bentrok dengan A)", ok, ps)

ok, ps, id_c = pm.tambah_pengajuan(id_ruang, id_op, "Tes C", "UKM Z", "0814", "TES-3", "Rapat C", besok, "12:00", "13:00")
cetak("6. Tambah C (12:00-13:00, langsung setelah A)", ok, ps)

ok, ps, _ = pm.tambah_pengajuan(id_ruang, id_op, "Tes D", "UKM Z", "0815", "TES-4", "Rapat D", besok, "15:00", "14:00")
cetak("7. Tambah dengan jam selesai lebih kecil dari jam mulai", ok, ps)

ok, ps, _ = pm.tambah_pengajuan(id_ruang, id_op, "Tes E", "UKM Z", "0816", "TES-5", "Rapat E", kemarin, "10:00", "11:00")
cetak("8. Tambah dengan tanggal kemarin", ok, ps)

ok, ps = pm.batalkan(id_a, "operator")
cetak("9. Operator membatalkan A (sudah Disetujui)", ok, ps)

ok, ps = pm.tolak(id_b, id_admin, "admin", "")
cetak("10. Admin menolak B tanpa alasan", ok, ps)

ok, ps = pm.tolak(id_b, id_admin, "admin", "Jadwal bentrok dengan Rapat A")
cetak("11. Admin menolak B dengan alasan", ok, ps)

ok, ps = pm.selesaikan(id_a, "admin")
cetak("12. Admin menandai A selesai", ok, ps)

# Bersihkan semua data tes
conn = get_connection()
conn.execute("DELETE FROM peminjaman WHERE no_surat LIKE 'TES-%'")
conn.commit()
conn.close()
print("\nData tes sudah dihapus.")