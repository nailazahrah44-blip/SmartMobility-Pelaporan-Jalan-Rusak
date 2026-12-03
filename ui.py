"""Antarmuka desktop SMART MOBILITY menggunakan Tkinter dan ttk."""
import shutil
import tkinter as tk
from pathlib import Path
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk

from uploads.models import Laporan, Admin
from uploads.storage import ReportStorage
from uploads.services import (buat_id_laporan, linear_search, merge_sort,
                      filter_reports, hitung_total, ringkasan_status)
from tests.validation import validasi_laporan

CATEGORIES = ["Jalan berlubang", "Retak", "Jalan amblas", "Genangan air", "Lainnya"]
STATUSES = ["Menunggu", "Diproses", "Selesai", "Ditolak"]

class SmartMobilityApp:
    """Mengatur halaman login, dashboard, form laporan, dan tabel laporan."""

    def __init__(self, root):
        self.root = root
        self.root.title("SMART MOBILITY - Pelaporan Jalan Rusak")
        self.root.geometry("1100x700")
        self.root.minsize(900, 600)
        self.root.configure(bg="#f2f5f9")
        self.storage = ReportStorage()
        try:
            self.reports = self.storage.load_reports()
        except ValueError as error:
            messagebox.showerror("Data bermasalah", str(error))
            self.reports = []
        self.current_role = None
        self.current_name = ""
        self.current_email = ""
        self.selected_photo = ""
        self._style()
        self.show_login()

    def _style(self):
        """Mengatur tema widget agar tampilan konsisten."""
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Treeview", rowheight=29, font=("Arial", 9))
        style.configure("Treeview.Heading", font=("Arial", 9, "bold"))
        style.configure("Primary.TButton", font=("Arial", 9, "bold"), padding=7)

    def clear(self):
        """Menghapus seluruh widget pada jendela utama."""
        for widget in self.root.winfo_children():
            widget.destroy()

    def show_login(self):
        """Menampilkan halaman login admin atau masuk sebagai pengguna."""
        self.clear()
        wrapper = tk.Frame(self.root, bg="#f2f5f9")
        wrapper.pack(expand=True, fill="both")
        card = tk.Frame(wrapper, bg="white", padx=38, pady=32,
                        highlightbackground="#dce3ed", highlightthickness=1)
        card.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(card, text="SMART MOBILITY", bg="white", fg="#173b67",
                 font=("Arial", 23, "bold")).pack(pady=(0, 5))
        tk.Label(card, text="Sistem Pelaporan Jalan Rusak Berbasis Geolokasi",
                 bg="white", fg="#667085", font=("Arial", 9)).pack(pady=(0, 22))

        self.role_var = tk.StringVar(value="Pengguna")
        role_box = ttk.Combobox(card, textvariable=self.role_var,
                                values=["Pengguna", "Admin"], state="readonly", width=34)
        role_box.pack(fill="x", pady=5)
        role_box.bind("<<ComboboxSelected>>", lambda event: self._toggle_login_fields())

        self.name_entry = self._field(card, "Nama pengguna")
        self.email_entry = self._field(card, "Email")
        self.password_entry = self._field(card, "Password", show="*")
        self.login_hint = tk.Label(card, text="Pengguna cukup mengisi nama dan email.",
                                   bg="white", fg="#667085", font=("Arial", 8))
        self.login_hint.pack(anchor="w", pady=(2, 12))
        ttk.Button(card, text="Masuk", style="Primary.TButton",
                   command=self.login).pack(fill="x")
        self._toggle_login_fields()

    def _field(self, parent, label, show=None):
        """Membuat label dan kolom input pada form login."""
        tk.Label(parent, text=label, bg="white", fg="#344054",
                 font=("Arial", 9, "bold")).pack(anchor="w", pady=(8, 3))
        entry = ttk.Entry(parent, width=38, show=show)
        entry.pack(fill="x")
        return entry

    def _toggle_login_fields(self):
        """Menyesuaikan kolom login berdasarkan peran yang dipilih."""
        is_admin = self.role_var.get() == "Admin"
        self.name_entry.configure(state="disabled" if is_admin else "normal")
        self.password_entry.configure(state="normal" if is_admin else "disabled")
        self.login_hint.configure(
            text="Akun admin: admin@smartmobility.com / admin123"
            if is_admin else "Pengguna cukup mengisi nama dan email."
        )

    def login(self):
        """Memeriksa login lalu membuka dashboard."""
        role = self.role_var.get()
        email = self.email_entry.get().strip()
        if role == "Admin":
            if email == "admin@smartmobility.com" and self.password_entry.get() == "admin123":
                admin = Admin()
                self.current_role, self.current_name, self.current_email = "Admin", admin.nama, admin.email
            else:
                messagebox.showerror("Login gagal", "Email atau password admin salah.")
                return
        else:
            nama = self.name_entry.get().strip()
            try:
                if not nama:
                    raise ValueError("Nama wajib diisi.")
                from tests.validation import validasi_email
                validasi_email(email)
            except ValueError as error:
                messagebox.showerror("Input tidak valid", str(error))
                return
            self.current_role, self.current_name, self.current_email = "Pengguna", nama, email
        self.show_dashboard()

    def show_dashboard(self):
        """Menampilkan dashboard dan daftar laporan."""
        self.clear()
        header = tk.Frame(self.root, bg="#173b67", padx=22, pady=16)
        header.pack(fill="x")
        tk.Label(header, text="SMART MOBILITY", bg="#173b67", fg="white",
                 font=("Arial", 17, "bold")).pack(side="left")
        tk.Label(header, text=f"{self.current_name}  |  {self.current_role}",
                 bg="#173b67", fg="white", font=("Arial", 9)).pack(side="right")
        body = tk.Frame(self.root, bg="#f2f5f9", padx=20, pady=18)
        body.pack(fill="both", expand=True)

        stats = tk.Frame(body, bg="#f2f5f9")
        stats.pack(fill="x", pady=(0, 14))
        summary = ringkasan_status(self.reports)
        for title, value in [("Total laporan", hitung_total(self.reports)),
                             ("Menunggu", summary["Menunggu"]),
                             ("Diproses", summary["Diproses"]),
                             ("Selesai", summary["Selesai"])]:
            box = tk.Frame(stats, bg="white", padx=16, pady=11,
                           highlightbackground="#e1e7ef", highlightthickness=1)
            box.pack(side="left", fill="x", expand=True, padx=(0, 8))
            tk.Label(box, text=title, bg="white", fg="#667085",
                     font=("Arial", 9)).pack(anchor="w")
            tk.Label(box, text=str(value), bg="white", fg="#173b67",
                     font=("Arial", 19, "bold")).pack(anchor="w")

        toolbar = tk.Frame(body, bg="#f2f5f9")
        toolbar.pack(fill="x", pady=(0, 10))
        if self.current_role == "Pengguna":
            ttk.Button(toolbar, text="+ Buat Laporan", style="Primary.TButton",
                       command=self.show_report_form).pack(side="left")
        else:
            ttk.Button(
                toolbar,
                text="Lihat Foto",
                command=self.view_photo
            ).pack(side="left")

            ttk.Button(
                toolbar,
                text="Ubah Status",
                command=self.update_status
            ).pack(side="left", padx=6)

            ttk.Button(
                toolbar,
                text="Hapus Laporan",
                command=self.delete_report
            ).pack(side="left")

        ttk.Button(toolbar, text="Muat Ulang", command=self.refresh_table).pack(side="right")
        ttk.Button(toolbar, text="Keluar", command=self.show_login).pack(side="right", padx=6)

        search_frame = tk.Frame(body, bg="#f2f5f9")
        search_frame.pack(fill="x", pady=(0, 8))
        tk.Label(search_frame, text="Cari:", bg="#f2f5f9").pack(side="left")
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=28)
        search_entry.pack(side="left", padx=7)
        search_entry.bind("<KeyRelease>", lambda event: self.refresh_table())
        self.search_field = tk.StringVar(value="Semua kolom")
        ttk.Combobox(search_frame, textvariable=self.search_field,
                     values=["Semua kolom", "ID", "Nama", "Kategori", "Lokasi"],
                     state="readonly", width=15).pack(side="left")
        self.search_field.trace_add("write", lambda *_: self.refresh_table())

        tk.Label(search_frame, text="Urutkan:", bg="#f2f5f9").pack(side="left", padx=(18, 5))
        self.sort_field = tk.StringVar(value="ID")
        ttk.Combobox(search_frame, textvariable=self.sort_field,
                     values=["ID", "Nama", "Kategori", "Lokasi", "Status"],
                     state="readonly", width=13).pack(side="left")
        self.sort_field.trace_add("write", lambda *_: self.refresh_table())
        self.sort_desc = tk.BooleanVar(value=False)
        ttk.Checkbutton(search_frame, text="Z-A / Terbesar", variable=self.sort_desc,
                        command=self.refresh_table).pack(side="left", padx=7)

        table_frame = tk.Frame(body, bg="white")
        table_frame.pack(fill="both", expand=True)
        columns = ("id", "nama", "kategori", "lokasi", "deskripsi", "status")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        headings = {"id": "ID", "nama": "Pelapor", "kategori": "Kategori",
                    "lokasi": "Lokasi", "deskripsi": "Deskripsi", "status": "Status"}
        widths = {"id": 75, "nama": 130, "kategori": 130, "lokasi": 170,
                  "deskripsi": 300, "status": 100}
        for col in columns:
            self.tree.heading(col, text=headings[col])
            self.tree.column(col, width=widths[col], minwidth=65)
        yscroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        xscroll = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        yscroll.grid(row=0, column=1, sticky="ns")
        xscroll.grid(row=1, column=0, sticky="ew")
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)
        self.refresh_table()

    def refresh_table(self):
        """Memperbarui isi tabel sesuai kata kunci dan pilihan sorting."""
        if not hasattr(self, "tree") or not self.tree.winfo_exists():
            return
        for item in self.tree.get_children():
            self.tree.delete(item)
        field_map = {"ID": "id", "Nama": "nama", "Kategori": "kategori", "Lokasi": "lokasi"}
        field = field_map.get(self.search_field.get(), "all")
        filtered = linear_search(self.reports, self.search_var.get(), field)
        # Keyword argument digunakan agar parameter pengurutan terbaca jelas.
        sorted_data = merge_sort(filtered, key=field_map.get(self.sort_field.get(), self.sort_field.get().lower()),
                                 descending=self.sort_desc.get())
        if self.current_role == "Pengguna":
            sorted_data = filter_reports(sorted_data, email=self.current_email)
        for report in sorted_data:
            self.tree.insert("", "end", iid=report.id_laporan,
                             values=(report.id_laporan, report.nama, report.kategori,
                                     report.lokasi, report.deskripsi, report.status))

    def show_report_form(self):
        """Membuka jendela form untuk membuat laporan baru."""
        win = tk.Toplevel(self.root)
        win.title("Buat Laporan Jalan Rusak")
        win.geometry("500x590")
        win.transient(self.root)
        win.grab_set()
        frame = tk.Frame(win, padx=22, pady=18)
        frame.pack(fill="both", expand=True)

        entries = {}
        for label, key in [("Nama", "nama"), ("Email", "email"),
                           ("Lokasi", "lokasi")]:
            tk.Label(frame, text=label).pack(anchor="w", pady=(7, 2))
            entry = ttk.Entry(frame)
            entry.pack(fill="x")
            entries[key] = entry
        entries["nama"].insert(0, self.current_name)
        entries["email"].insert(0, self.current_email)

        tk.Label(frame, text="Jenis kerusakan").pack(anchor="w", pady=(8, 2))
        category = tk.StringVar(value=CATEGORIES[0])
        ttk.Combobox(frame, textvariable=category, values=CATEGORIES,
                     state="readonly").pack(fill="x")

        tk.Label(frame, text="Deskripsi").pack(anchor="w", pady=(8, 2))
        description = tk.Text(frame, height=5, wrap="word")
        description.pack(fill="x")

        photo_label = tk.Label(frame, text="Belum ada foto", fg="#667085")
        photo_label.pack(anchor="w", pady=6)
        photo_path = {"value": ""}

        def choose_photo():
            """Memilih foto dan menyalinnya ke folder uploads."""
            path = filedialog.askopenfilename(
                title="Pilih foto kerusakan",
                filetypes=[("File gambar", "*.png *.jpg *.jpeg *.gif"), ("Semua file", "*.*")]
            )
            if path:
                photo_path["value"] = path
                photo_label.config(text=Path(path).name)

        ttk.Button(frame, text="Pilih Foto", command=choose_photo).pack(anchor="w", pady=4)

        def submit():
            """Memvalidasi, menyimpan foto, lalu menambahkan laporan ke CSV."""
            nama, email = entries["nama"].get().strip(), entries["email"].get().strip()
            lokasi = entries["lokasi"].get().strip()
            deskripsi = description.get("1.0", "end").strip()
            try:
                validasi_laporan(nama, email, category.get(), lokasi, deskripsi)
                foto_simpan = ""
                if photo_path["value"]:
                    uploads = Path("uploads")
                    uploads.mkdir(exist_ok=True)
                    source = Path(photo_path["value"])
                    destination = uploads / f"{buat_id_laporan(self.reports)}_{source.name}"
                    shutil.copy2(source, destination)
                    foto_simpan = str(destination)
                report = Laporan(buat_id_laporan(self.reports), nama, email,
                                 category.get(), lokasi, deskripsi, foto_simpan)
                self.storage.append_report(report)
                self.reports.append(report)
                win.destroy()
                self.show_dashboard()
                messagebox.showinfo("Berhasil", "Laporan berhasil disimpan.")
            except (ValueError, OSError) as error:
                messagebox.showerror("Gagal menyimpan", str(error))

        ttk.Button(frame, text="Kirim Laporan", style="Primary.TButton",
                   command=submit).pack(fill="x", pady=(14, 0))

    def _selected_report(self):
        """Mengambil objek laporan yang sedang dipilih pada tabel."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Pilih data", "Pilih salah satu laporan pada tabel.")
            return None
        report_id = selected[0]
        return next((r for r in self.reports if r.id_laporan == report_id), None)

    def update_status(self):
        """Mengubah status laporan terpilih khusus untuk admin."""
        report = self._selected_report()
        if report is None:
            return
        win = tk.Toplevel(self.root)
        win.title("Ubah Status Laporan")
        win.geometry("320x170")
        win.transient(self.root)
        win.grab_set()
        tk.Label(win, text=f"Status untuk {report.id_laporan}").pack(pady=(18, 8))
        status = tk.StringVar(value=report.status)
        ttk.Combobox(win, textvariable=status, values=STATUSES,
                     state="readonly").pack(fill="x", padx=22)

        def save():
            report.status = status.get()
            self.storage.save_reports(self.reports)
            win.destroy()
            self.show_dashboard()

        ttk.Button(win, text="Simpan", command=save).pack(pady=15)

    def delete_report(self):
        """Menghapus laporan terpilih dan memperbarui file CSV."""
        report = self._selected_report()
        if report and messagebox.askyesno("Konfirmasi", f"Hapus laporan {report.id_laporan}?"):
            self.reports.remove(report)
            self.storage.save_reports(self.reports)
            self.show_dashboard()
    def view_photo(self):
        """Menampilkan foto bukti kerusakan dari laporan yang dipilih."""
        report = self._selected_report()

        if report is None:
            return

        if not report.foto:
            messagebox.showinfo(
                "Foto tidak tersedia",
                "Laporan ini tidak memiliki foto."
            )
            return

        try:
            image = Image.open(report.foto)
            image.thumbnail((600, 450))

            window = tk.Toplevel(self.root)
            window.title(f"Foto Laporan {report.id_laporan}")
            window.geometry("650x520")

            photo = ImageTk.PhotoImage(image)

            label = tk.Label(window, image=photo)
            label.image = photo
            label.pack(expand=True)

        except FileNotFoundError:
            messagebox.showerror(
                "Foto tidak ditemukan",
                "File foto tidak ditemukan di folder uploads."
            )

        except Exception as error:
            messagebox.showerror("Gagal membuka foto", str(error))
