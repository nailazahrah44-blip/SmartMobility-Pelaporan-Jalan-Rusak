"""Logika pengolahan data: ID, searching, sorting, filter, dan agregasi."""
from datetime import datetime

def buat_id_laporan(reports):
    """Membuat ID laporan berikutnya berdasarkan ID terbesar yang tersedia."""
    angka = []
    for report in reports:
        try:
            angka.append(int(report.id_laporan.replace("SM-", "")))
        except (ValueError, AttributeError):
            continue
    return f"SM-{(max(angka, default=0) + 1):03d}"

def linear_search(reports, keyword, field="all"):
    """Mencari data dengan Linear Search berdasarkan kata kunci."""
    keyword = str(keyword).strip().lower()
    if not keyword:
        return list(reports)

    hasil = []
    for report in reports:
        data = report.to_dict()
        nilai = [data.get(field, "")] if field != "all" else list(data.values())
        if any(keyword in str(item).lower() for item in nilai):
            hasil.append(report)
    return hasil

def merge_sort(reports, key="id", descending=False):
    """Mengurutkan laporan menggunakan algoritma Merge Sort."""
    data = list(reports)

    def nilai(report):
        value = report.to_dict().get(key, "")
        if key == "id":
            try:
                return int(str(value).replace("SM-", ""))
            except ValueError:
                return 0
        return str(value).lower()

    def gabung_kiri_kanan(kiri, kanan):
        hasil = []
        i = j = 0
        while i < len(kiri) and j < len(kanan):
            kondisi = nilai(kiri[i]) <= nilai(kanan[j])
            if kondisi:
                hasil.append(kiri[i]); i += 1
            else:
                hasil.append(kanan[j]); j += 1
        return hasil + kiri[i:] + kanan[j:]

    def urutkan(items):
        if len(items) <= 1:
            return items
        tengah = len(items) // 2
        return gabung_kiri_kanan(urutkan(items[:tengah]), urutkan(items[tengah:]))

    hasil = urutkan(data)
    return hasil[::-1] if descending else hasil

def filter_reports(reports, **kwargs):
    """Memfilter laporan dengan atribut fleksibel melalui keyword arguments."""
    hasil = list(reports)
    for field, expected in kwargs.items():
        if expected is None or str(expected).strip() == "":
            continue
        hasil = [
            report for report in hasil
            if str(report.to_dict().get(field, "")).lower() == str(expected).lower()
        ]
    return hasil

def hitung_total(*groups):
    """Menghitung jumlah item dari satu atau beberapa kelompok data (*args)."""
    return sum(len(group) for group in groups)

def ringkasan_status(reports):
    """Menghitung jumlah laporan untuk setiap status."""
    status_list = ["Menunggu", "Diproses", "Selesai", "Ditolak"]
    return {status: sum(1 for r in reports if r.status == status)
            for status in status_list}
