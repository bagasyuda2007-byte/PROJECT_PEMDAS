from kivy.uix.screenmanager import Screen
from kivy.clock import Clock
from datetime import datetime, timedelta
from kivy.app import App

import os
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm

from backend.barang_masuk_service import get_all_barang_masuk, delete_barang_masuk
from backend.barang_keluar_service import get_all_barang_keluar, delete_barang_keluar
from widgets.history_row import HistoryRow


class HistoryScreen(Screen):

    def on_enter(self, *args):
        Clock.schedule_once(self.load_history, 0.1)

    def load_history(self, *args):
        app = App.get_running_app()
        user_id = getattr(app, "current_user_id", None)
        if not user_id:
            print("❌ User belum login")
            return

        container = self.ids.table_history
        container.clear_widgets()

        # ================= AMBIL DATA =================
        masuk_raw = get_all_barang_masuk(user_id) or []
        keluar_raw = get_all_barang_keluar(user_id) or []

        data_rows = []

        # ================= BARANG MASUK =================
        for m in masuk_raw:
            # (id, nama, jumlah, catatan, tanggal)
            id_, nama, jumlah, catatan, tanggal = m
            data_rows.append({
                "id": id_,
                "tanggal": tanggal,
                "nama": nama,
                "jenis": "Masuk",
                "jumlah": jumlah or 0,
                "harga": "-",
                "catatan": catatan or "-"
            })

        # ================= BARANG KELUAR =================
        for k in keluar_raw:
            # (id, nama, jumlah, harga_satuan, total_harga, catatan, tanggal)
            id_, nama, jumlah, harga_satuan, total_harga, catatan, tanggal = k
            data_rows.append({
                "id": id_,
                "tanggal": tanggal,
                "nama": nama,
                "jenis": "Keluar",
                "jumlah": jumlah or 0,
                "harga": f"Rp {int(total_harga):,}",
                "catatan": catatan or "-"
            })

        # ================= FILTER =================
        filter_jenis = self.ids.filter_jenis.text
        filter_waktu = self.ids.filter_waktu.text

        if filter_jenis != "Semua":
            data_rows = [d for d in data_rows if d["jenis"] == filter_jenis]

        today = datetime.now().date()

        def parse_tgl(t):
            if isinstance(t, datetime):
                return t.date()
            try:
                return datetime.strptime(str(t)[:10], "%Y-%m-%d").date()
            except Exception:
                return None

        if filter_waktu == "Hari Ini":
            data_rows = [d for d in data_rows if parse_tgl(d["tanggal"]) == today]

        elif filter_waktu == "Minggu Ini":
            start = today - timedelta(days=today.weekday())
            end = start + timedelta(days=6)
            data_rows = [
                d for d in data_rows
                if parse_tgl(d["tanggal"]) and start <= parse_tgl(d["tanggal"]) <= end
            ]

        elif filter_waktu == "Bulan Ini":
            data_rows = [
                d for d in data_rows
                if parse_tgl(d["tanggal"])
                and parse_tgl(d["tanggal"]).month == today.month
                and parse_tgl(d["tanggal"]).year == today.year
            ]

        # ================= SORT =================
        data_rows.sort(key=lambda x: x["tanggal"], reverse=True)

        # ================= RENDER =================
        for idx, d in enumerate(data_rows):
            container.add_widget(
                HistoryRow(
                    id_transaksi=d["id"],
                    tanggal=str(d["tanggal"]),
                    nama=d["nama"],
                    jenis=d["jenis"],
                    jumlah=d["jumlah"],
                    harga=d["harga"],
                    catatan=d["catatan"],
                    index=idx
                )
            )

    # ================= DELETE =================
    def delete_history(self, id_transaksi, jenis):
        if jenis == "Masuk":
            delete_barang_masuk(id_transaksi)
        else:
            delete_barang_keluar(id_transaksi)
        self.load_history()

    # ================= EXPORT PDF =================
    def export_pdf(self):
        container = self.ids.table_history
        if not container.children:
            print("Tidak ada data untuk diexport")
            return

        table_data = [["Tanggal", "Nama Barang", "Jenis", "Jumlah", "Harga", "Catatan"]]

        for row in reversed(container.children):
            table_data.append([
                row.tanggal,
                row.nama,
                row.jenis,
                str(row.jumlah),
                row.harga,
                row.catatan
            ])

        filename = os.path.join(os.getcwd(), "History_Export.pdf")
        pdf = SimpleDocTemplate(filename, pagesize=A4)
        table = Table(table_data, colWidths=[3*cm, 4*cm, 2*cm, 2*cm, 3*cm, 4*cm])

        table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2C3E50')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
            ('FONTSIZE', (0,0), (-1,-1), 10),
        ]))

        pdf.build([table])
        print("PDF berhasil dibuat:", filename)
