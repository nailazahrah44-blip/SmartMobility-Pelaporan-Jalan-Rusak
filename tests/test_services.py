"""Unit testing untuk fungsi pengolahan data SMART MOBILITY."""
import unittest
from models import Laporan
from services import linear_search, merge_sort, filter_reports, hitung_total, buat_id_laporan
from validation import validasi_email, validasi_laporan

class TestSmartMobilityServices(unittest.TestCase):
    """Menguji searching, sorting, filter, agregasi, ID, dan validasi."""

    def setUp(self):
        self.data = [
            Laporan("SM-003", "Citra", "citra@mail.com", "Retak", "Jalan Melati", "Retak panjang"),
            Laporan("SM-001", "Andi", "andi@mail.com", "Jalan berlubang", "Jalan Mawar", "Ada lubang"),
            Laporan("SM-002", "Budi", "budi@mail.com", "Genangan air", "Jalan Kenanga", "Air menggenang"),
        ]

    def test_linear_search_nama(self):
        self.assertEqual(len(linear_search(self.data, "andi", "nama")), 1)

    def test_linear_search_tidak_ditemukan(self):
        self.assertEqual(len(linear_search(self.data, "tidak ada", "all")), 0)

    def test_merge_sort_id_ascending(self):
        hasil = merge_sort(self.data, key="id")
        self.assertEqual([r.id_laporan for r in hasil], ["SM-001", "SM-002", "SM-003"])

    def test_merge_sort_nama_descending(self):
        hasil = merge_sort(self.data, key="nama", descending=True)
        self.assertEqual([r.nama for r in hasil], ["Citra", "Budi", "Andi"])

    def test_filter_dan_hitung_total(self):
        hasil = filter_reports(self.data, kategori="Retak")
        self.assertEqual(len(hasil), 1)
        self.assertEqual(hitung_total(self.data, hasil), 4)

    def test_buat_id_laporan(self):
        self.assertEqual(buat_id_laporan(self.data), "SM-004")

    def test_validasi_email(self):
        self.assertTrue(validasi_email("user@mail.com"))
        with self.assertRaises(ValueError):
            validasi_email("email-tidak-valid")

    def test_validasi_laporan_wajib_diisi(self):
        with self.assertRaises(ValueError):
            validasi_laporan("", "user@mail.com", "Retak", "Jalan A", "Jalan retak")

if __name__ == "__main__":
    unittest.main()
