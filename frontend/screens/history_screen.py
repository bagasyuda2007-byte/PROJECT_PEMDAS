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

        # Ambil data
        masuk_raw = get_all_barang_masuk(user_id) or []
        keluar_raw = get_all_barang_keluar(user_id) or []

        masuk = [{"id": m[0], "nama": m[1], "jumlah": m[2], "catatan": m[3], "tanggal": m[4]} for m in masuk_raw]
        keluar = [{"id": k[0], "nama": k[1], "jumlah": k[2], "catatan": k[3], "tanggal": k[4]} for k in keluar_raw]

        filter_jenis = self.ids.filter_jenis.text
        filter_waktu = self.ids.filter_waktu.text

        container = self.ids.table_history
        container.clear_widgets()

        data_rows = []
        for i in masuk:
            data_rows.append({"id": i["id"], "tanggal": i["tanggal"], "nama": i["nama"], "jenis": "Masuk", "jumlah": i["jumlah"] or 0, "catatan": i["catatan"] or "-"})
        for i in keluar:
            data_rows.append({"id": i["id"], "tanggal": i["tanggal"], "nama": i["nama"], "jenis": "Keluar", "jumlah": i["jumlah"] or 0, "catatan": i["catatan"] or "-"})

        # Filter jenis
        if filter_jenis != "Semua":
            data_rows = [d for d in data_rows if d["jenis"] == filter_jenis]

        # Filter waktu
        today = datetime.now().date()

        def parse_tgl(t):
            if not t:
                return None

            if isinstance(t, datetime):
                return t.date()

            try:
                return datetime.strptime(str(t)[:10], "%Y-%m-%d").date()
            except Exception as e:
                print("❌ Gagal parse tanggal:", t)
                return None

        if filter_waktu == "Hari Ini":
            data_rows = [
                d for d in data_rows
                if parse_tgl(d["tanggal"]) == today
            ]

        elif filter_waktu == "Minggu Ini":
            start_week = today - timedelta(days=today.weekday())
            end_week = start_week + timedelta(days=6)

            data_rows = [
                d for d in data_rows
                if parse_tgl(d["tanggal"]) and start_week <= parse_tgl(d["tanggal"]) <= end_week
            ]

        elif filter_waktu == "Bulan Ini":
            data_rows = [
                d for d in data_rows
                if parse_tgl(d["tanggal"])
                and parse_tgl(d["tanggal"]).month == today.month
                and parse_tgl(d["tanggal"]).year == today.year
            ]

        # Urutkan terbaru
        data_rows.sort(key=lambda x: x["tanggal"], reverse=True)

        # Render widget HistoryRow
        for idx, d in enumerate(data_rows):
            row = HistoryRow(
                id_transaksi=d["id"],
                tanggal=d["tanggal"],
                nama=d["nama"],
                jenis=d["jenis"],
                jumlah=d["jumlah"],
                catatan=d["catatan"],
                index=idx
            )
            container.add_widget(row)

    def delete_history(self, id_transaksi, jenis):
        if jenis == "Masuk":
            delete_barang_masuk(id_transaksi)
        else:
            delete_barang_keluar(id_transaksi)
        self.load_history()

    def export_pdf(self):
        container = self.ids.table_history
        if not container.children:
            print("Tidak ada data untuk diexport")
            return

        table_data = [["Tanggal", "Nama Barang", "Jenis", "Jumlah", "Catatan"]]
        for row in reversed(container.children):
            table_data.append([row.tanggal, row.nama, row.jenis, str(row.jumlah), row.catatan])

        filename = os.path.join(os.getcwd(), "History_Export.pdf")
        pdf = SimpleDocTemplate(filename, pagesize=A4)
        table = Table(table_data, colWidths=[3*cm, 4*cm, 2*cm, 2*cm, 5*cm])

        style = TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2C3E50')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('BACKGROUND', (0,1), (-1,-1), colors.whitesmoke),
            ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('FONTSIZE', (0,0), (-1,-1), 10),
        ])
        table.setStyle(style)
        pdf.build([table])
        print("PDF berhasil dibuat di:", filename)
