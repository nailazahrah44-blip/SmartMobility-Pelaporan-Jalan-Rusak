SMART MOBILITY - Aplikasi Pelaporan Jalan Rusak (Python + Tkinter)

CARA MENJALANKAN
1. Pastikan Python 3 sudah terpasang.
2. Ekstrak folder SMART_MOBILITY.
3. Buka terminal pada folder SMART_MOBILITY.
4. Jalankan: python main.py

LOGIN
- Pengguna: pilih "Pengguna", isi nama dan email valid. Password tidak diperlukan.
- Admin: pilih "Admin".
  Email: admin@smartmobility.com
  Password: admin123

FITUR
- Membuat laporan dan mengunggah foto.
- Menampilkan data laporan dalam tabel.
- Linear Search berdasarkan ID, nama, kategori, lokasi, atau semua kolom.
- Merge Sort untuk mengurutkan data.
- Admin dapat mengubah status dan menghapus laporan.
- Data tersimpan permanen di data/laporan.csv.
- Foto tersimpan di folder uploads.

UNIT TESTING
Jalankan dari folder utama:
python -m unittest discover -s tests -v

CATATAN
- Tkinter biasanya sudah termasuk dalam instalasi Python.
- File CSV dibuat otomatis ketika aplikasi pertama kali dijalankan.
- Data contoh belum dimasukkan; pengguna dapat membuat laporan melalui aplikasi.
- Ini merupakan proyek pembelajaran. Login admin masih menggunakan kredensial
  tetap untuk demonstrasi, bukan sistem autentikasi produksi.
