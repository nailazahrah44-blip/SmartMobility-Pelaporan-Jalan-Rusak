"""Modul untuk penyimpanan permanen data laporan dalam format CSV."""
import csv
from pathlib import Path
from uploads.models import Laporan

FIELDNAMES = ["id", "nama", "email", "kategori", "lokasi",
              "deskripsi", "foto", "status"]

class ReportStorage:
    """Mengelola proses baca dan tulis file CSV."""

    def __init__(self, file_path="data/laporan.csv"):
        self.file_path = Path(file_path)
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        self._pastikan_file()

    def _pastikan_file(self):
        """Membuat file dan header jika file belum tersedia."""
        if not self.file_path.exists():
            with open(self.file_path, "x", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
                writer.writeheader()

    def load_reports(self):
        """Membaca semua laporan; file hilang atau rusak ditangani dengan aman."""
        try:
            with open(self.file_path, "r", newline="", encoding="utf-8") as file:
                reader = csv.DictReader(file)
                if reader.fieldnames is None or not set(FIELDNAMES).issubset(reader.fieldnames):
                    raise ValueError("Struktur file CSV tidak sesuai.")
                reports = []
                for row in reader:
                    if not row.get("id") or not row.get("nama"):
                        continue
                    reports.append(Laporan.from_dict(row))
                return reports
        except FileNotFoundError:
            self._pastikan_file()
            return []
        except (csv.Error, UnicodeDecodeError, KeyError, ValueError) as error:
            raise ValueError(f"File laporan tidak dapat dibaca: {error}") from error

    def save_reports(self, reports):
        """Menulis ulang seluruh data laporan agar perubahan tersimpan permanen."""
        with open(self.file_path, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
            writer.writeheader()
            for report in reports:
                writer.writerow(report.to_dict())

    def append_report(self, report):
        """Menambahkan satu laporan baru menggunakan mode append."""
        self._pastikan_file()
        with open(self.file_path, "a", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
            writer.writerow(report.to_dict())
