"""Model objek untuk pengguna dan laporan jalan rusak."""

class Pengguna:
    """Menyimpan identitas pengguna aplikasi."""

    def __init__(self, nama, email):
        self.nama = nama
        self.email = email

class Admin(Pengguna):
    """Admin mewarisi identitas Pengguna dan memiliki hak pengelolaan laporan."""

    def __init__(self, nama="Administrator", email="admin@smartmobility.com"):
        super().__init__(nama, email)

class Laporan:
    """Mewakili satu laporan kerusakan jalan."""

    def __init__(self, id_laporan, nama, email, kategori, lokasi,
                 deskripsi, foto="", status="Menunggu"):
        self.id_laporan = str(id_laporan)
        self.nama = nama
        self.email = email
        self.kategori = kategori
        self.lokasi = lokasi
        self.deskripsi = deskripsi
        self.foto = foto
        self.status = status

    def to_dict(self):
        """Mengubah objek laporan menjadi dictionary untuk penyimpanan CSV."""
        return {
            "id": self.id_laporan,
            "nama": self.nama,
            "email": self.email,
            "kategori": self.kategori,
            "lokasi": self.lokasi,
            "deskripsi": self.deskripsi,
            "foto": self.foto,
            "status": self.status,
        }

    @classmethod
    def from_dict(cls, data):
        """Membentuk objek Laporan dari satu baris dictionary CSV."""
        return cls(
            data["id"], data["nama"], data["email"], data["kategori"],
            data["lokasi"], data["deskripsi"], data.get("foto", ""),
            data.get("status", "Menunggu")
        )
