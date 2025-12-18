from kivy.uix.screenmanager import Screen
from kivy.properties import StringProperty, ListProperty
from kivy.clock import Clock
from kivy.app import App

from backend.barang_service import get_all_barang
from backend.barang_masuk_service import tambah_barang_masuk
from backend.barang_keluar_service import tambah_barang_keluar


class TransactionScreen(Screen):
    active_form = StringProperty("masuk")  
    barang_list = ListProperty([])
    barang_map = {}

    def on_enter(self):
        Clock.schedule_once(self.load_barang)

    def load_barang(self, *args):
        app = App.get_running_app()
        user_id = app.current_user_id

        data = get_all_barang(user_id)

        self.barang_list = []
        self.barang_map = {}

        for b in data:
            self.barang_list.append(b[1])
            self.barang_map[b[1]] = b[0]

    # =======================
    # SWITCH FORM
    # =======================
    def show_barang_masuk(self):
        self.active_form = "masuk"
        self.reset_form()

    def show_barang_keluar(self):
        self.active_form = "keluar"
        self.reset_form()

    # =======================
    # SUBMIT
    # =======================
    def submit(self):
        app = App.get_running_app()
        user_id = app.current_user_id

        nama = self.ids.spinner_barang.text
        jumlah_text = self.ids.input_jumlah.text.strip()
        catatan = self.ids.input_catatan.text.strip()

        if nama == "Pilih Barang":
            print("❌ Barang belum dipilih")
            return

        if not jumlah_text.isdigit() or int(jumlah_text) <= 0:
            print("❌ Jumlah tidak valid")
            return

        id_barang = self.barang_map.get(nama)
        if not id_barang:
            print("❌ Barang tidak ditemukan")
            return

        # ==== MASUK / KELUAR ====
        if self.active_form == "masuk":
            success = tambah_barang_masuk(
                user_id, id_barang, int(jumlah_text), catatan
            )
        else:
            success = tambah_barang_keluar(
                user_id, id_barang, int(jumlah_text), catatan
            )

        if success:
            print("✅ Transaksi berhasil")
            self.reset_form()
            app.refresh_inventory()
        else:
            print("❌ Transaksi gagal")

    # =======================
    # RESET FORM
    # =======================
    def reset_form(self):
        self.ids.spinner_barang.text = "Pilih Barang"
        self.ids.input_jumlah.text = ""
        self.ids.input_catatan.text = ""
