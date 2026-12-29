# SIPERKA

Sistem Peminjaman Ruangan Kampus: aplikasi desktop untuk mencatat dan mengelola peminjaman ruangan di lingkungan kampus, lengkap dengan pengecekan bentrok jadwal otomatis, alur persetujuan, dan laporan rekap.

Project mandiri mata kuliah Pemrograman Desktop, dibuat dengan Python, PySide6, dan SQLite.

<img width="283" height="247" alt="image" src="https://github.com/user-attachments/assets/4af7ceb6-d5e3-491f-b407-3fdcc3c262b8" />

<img width="749" height="470" alt="image" src="https://github.com/user-attachments/assets/6b082d3d-db25-462d-9086-b9ceae818f90" />

<img width="749" height="468" alt="image" src="https://github.com/user-attachments/assets/a5280443-85d7-4590-837a-a4e17d41536f" />

<img width="749" height="467" alt="image" src="https://github.com/user-attachments/assets/b8dcf640-139c-4bed-bdc3-0c42082e0f54" />

<img width="745" height="470" alt="image" src="https://github.com/user-attachments/assets/05bd107a-6bc4-4a0f-a7b6-d43a9226b8cd" />

## Latar Belakang

Peminjaman ruangan kampus umumnya dimulai dari surat permohonan, lalu dicatat secara manual. Akibatnya:

- jadwal bisa bentrok karena pengecekan ketersediaan dilakukan manual,
- status pengajuan (menunggu, disetujui, ditolak) sulit dipantau,
- riwayat pemakaian ruangan sulit direkap per ruangan atau per bulan.

SIPERKA dipakai oleh petugas pengelola ruangan. Peminjam mengajukan lewat surat, lalu petugas menginput pengajuan ke aplikasi

## Fitur

- **Login dan multi-role** (Admin dan Operator) dengan menu dan hak akses yang berbeda
- **Dashboard**: jumlah pengajuan per status dan ruangan yang terpakai hari ini
- **Kelola ruangan** (CRUD): kode, nama, gedung, jenis, kapasitas, fasilitas, status
- **Kelola pengguna** (CRUD): akun, role, dan password (disimpan sebagai hash dengan salt)
- **Pengajuan peminjaman**: tambah, lihat, ubah, dan batalkan
- **Validasi bentrok jadwal** otomatis, dicek saat input dan saat persetujuan
- **Alur status**: Diajukan, Disetujui, Ditolak, Selesai, Dibatalkan
- **Pencarian dan filter** pada pengajuan, ruangan, dan pengguna
- **Laporan rekap** per ruangan dan per bulan, dengan ekspor ke CSV

## Teknologi

Bahasa: Python 3.10 atau lebih baru
GUI: PySide6
Database: SQLite (modul sqlite3)

## Cara menjalankan dari source code

```bash
git clone <url-repositori-ini>
cd <nama-folder>/source_code
 
pip install -r requirements.txt
python main.py
```
File database `database/siperka.db` dibuat otomatis pada saat pertama kali aplikasi dijalankan, lengkap dengan akun awal dan beberapa ruangan contoh.

## Akun awal

| Role | Username | Password |
|---|---|---|
| Admin | `admin` | `admin123` |
| Operator | `operator` | `operator123` |

Akun ini hanya untuk demo. Ganti password-nya lewat menu **Pengguna** jika aplikasi dipakai sungguhan.

## Hak Akses
 
| Aksi | Admin | Operator |
|---|:---:|:---:|
| Melihat dashboard dan laporan | Ya | Ya |
| Menambah dan mengubah pengajuan (status Diajukan) | Ya | Ya |
| Membatalkan pengajuan Diajukan | Ya | Ya |
| Membatalkan pengajuan Disetujui | Ya | Tidak |
| Menyetujui, menolak, dan menandai selesai | Ya | Tidak |
| Kelola ruangan | Ya | Tidak |
| Kelola pengguna | Ya | Tidak 

## Proses Bisnis
 
### Cek bentrok jadwal
 
Dua pengajuan bentrok jika ruangan dan tanggalnya sama, dan jamnya tumpang tindih:
 
```sql
jam_mulai < jam_selesai_baru  AND  jam_selesai > jam_mulai_baru
```
 
Bentrok hanya dicek terhadap pengajuan berstatus **Disetujui**, dan dilakukan dua kali: saat input (sebagai peringatan) dan saat Admin menyetujui (sebagai penentu). Pengajuan yang berurutan (misalnya 10:00-12:00 dan 12:00-13:00) tidak dianggap bentrok.
 
### Alur status
 
| Dari | Ke | Dilakukan oleh |
|---|---|---|
| (baru) | Diajukan | Operator atau Admin saat menginput |
| Diajukan | Disetujui | Admin, setelah lolos cek bentrok |
| Diajukan | Ditolak | Admin, alasan wajib diisi |
| Diajukan | Dibatalkan | Operator atau Admin |
| Disetujui | Selesai | Admin |
| Disetujui | Dibatalkan | Admin |
 
Setiap keputusan Admin dicatat pada kolom `id_admin`.

## Struktur Database

<img width="606" height="214" alt="image" src="https://github.com/user-attachments/assets/0b38f4c0-6d2c-4848-8971-d6f0c663b43d" />

## Struktur Project

```
SIPERKA/
├── source_code/
│   ├── main.py
│   ├── config/
│   │   └── settings.py
│   ├── functions/
│   │   ├── db.py
│   │   ├── auth.py
│   │   ├── pengguna.py
│   │   ├── ruangan.py
│   │   ├── peminjaman.py
│   │   └── laporan.py
│   └── forms/
│       ├── login.py
│       ├── main_window.py
│       ├── dashboard.py
│       ├── pengajuan.py
│       ├── ruangan.py
│       ├── pengguna.py
│       └── laporan.py
└── database/
    └── siperka.db
```

## Membuat File .exe (Windows)
 
```bash
cd source_code
pip install pyinstaller
pyinstaller --onefile --windowed --name SIPERKA main.py
```
 
Hasilnya ada di `source_code/dist/SIPERKA.exe`. Saat dijalankan sebagai `.exe`, database disimpan di folder `database/` di sebelah file `.exe`.
 
File `.exe` hasil PyInstaller tidak bertanda tangan digital, sehingga Windows 11 bisa menampilkan peringatan SmartScreen atau Smart App Control. Jika terblokir, jalankan dari source code seperti cara di atas.

## Batasan
 
- Peminjam tidak memiliki akun, sehingga status pengajuan disampaikan oleh petugas.
- Pengecekan bentrok belum mencakup satuan ruangan yang saling mencakup. Ruangan yang didaftarkan sebaiknya tidak saling tumpang tindih (misalnya jangan mendaftarkan satu gedung penuh bersama ruang di dalamnya).
- Belum ada fitur cetak surat atau notifikasi otomatis.
 
## Pengembangan Lanjutan
 
- Halaman web atau akun peminjam untuk memantau status pengajuan sendiri.
- Pengecekan bentrok antar satuan ruangan yang saling mencakup.
- Cetak surat persetujuan dan notifikasi otomatis.
