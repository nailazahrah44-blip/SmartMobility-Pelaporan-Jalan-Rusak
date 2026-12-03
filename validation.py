"""Kumpulan fungsi validasi masukan pengguna."""
import re

def validasi_email(email):
    """Memastikan email memiliki format dasar yang benar."""
    pola = r"^[\w.+-]+@[\w-]+\.[\w.-]+$"
    if not re.match(pola, email.strip()):
        raise ValueError("Format email tidak valid.")
    return True

def validasi_laporan(nama, email, kategori, lokasi, deskripsi):
    """Memastikan semua kolom wajib pada laporan telah diisi."""
    wajib = {
        "Nama": nama, "Email": email, "Kategori": kategori,
        "Lokasi": lokasi, "Deskripsi": deskripsi
    }
    kosong = [label for label, nilai in wajib.items() if not str(nilai).strip()]
    if kosong:
        raise ValueError("Kolom wajib belum diisi: " + ", ".join(kosong))
    validasi_email(email)
    if len(deskripsi.strip()) < 5:
        raise ValueError("Deskripsi minimal 5 karakter.")
    return True
