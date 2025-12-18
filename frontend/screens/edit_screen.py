from kivy.uix.screenmanager import Screen
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.utils import get_color_from_hex
from kivy.clock import Clock

class EditScreen(Screen):
    current_id = None

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'edit'
        print(f"🟣 EditScreen initialized: {self.name}")
    
    def on_pre_enter(self):
        if self.current_id is None:
            if hasattr(self.ids, 'input_nama'):
                self.ids.input_nama.text = ""
            if hasattr(self.ids, 'input_kategori'):
                self.ids.input_kategori.text = ""
            if hasattr(self.ids, 'input_stok'):
                self.ids.input_stok.text = ""
            if hasattr(self.ids, 'input_harga'):
                self.ids.input_harga.text = ""

        if hasattr(self.ids, 'title_label'):
            self.ids.title_label.text = "EDIT BARANG"
    
    def go_to_inventory(self):
        """Navigate back to inventory screen"""
        print("Navigating back to inventory screen")

        self.current_id = None
        
        if hasattr(self, 'manager') and self.manager:
            self.manager.current = 'inventory'
    
    def load_barang_data(self, barang_id):
        try:
            from backend.barang_service import get_barang_by_id
            from kivy.app import App

            app = App.get_running_app()
            user_id = app.current_user_id
            app.update_dashboard()

            barang = get_barang_by_id(user_id, barang_id)

            if barang is None:
                self.current_id = None
                self.show_error_popup("Barang tidak ditemukan")
                return

            # ✅ PASTIKAN INTEGER
            self.current_id = int(barang_id)

            self.ids.input_nama.text = str(barang[2])
            self.ids.input_kategori.text = str(barang[3])
            self.ids.input_stok.text = str(barang[4])
            self.ids.input_harga.text = str(barang[5])

            if hasattr(self.ids, 'title_label'):
                self.ids.title_label.text = f"EDIT BARANG: {barang[2]}"

            print("✅ EDIT MODE, current_id =", self.current_id)

        except Exception as e:
            self.current_id = None
            print("❌ load_barang_data error:", e)
            self.show_error_popup(str(e))

    def update_barang(self):
        if self.current_id is None:
            self.show_error_popup("ID barang tidak valid")
            return

        try:
            from backend.barang_service import update_barang
            from kivy.app import App

            user_id = App.get_running_app().current_user_id

            nama = self.ids.input_nama.text.strip()
            kategori = self.ids.input_kategori.text.strip()
            stok = int(self.ids.input_stok.text.strip())
            harga = float(self.ids.input_harga.text.strip())

            success = update_barang(
                user_id,
                self.current_id,
                nama,
                kategori,
                stok,
                harga
            )

            if not success:
                self.show_error_popup("Gagal memperbarui barang (tidak ditemukan)")
                return

            self.show_success_popup("Barang berhasil diperbarui!")
            self.current_id = None
            Clock.schedule_once(lambda dt: self.return_to_inventory(), 1)

        except Exception as e:
            print("❌ update_barang error:", e)
            self.show_error_popup(str(e))

    def show_success_popup(self, message):
        """Show success popup"""
        popup = Popup(
            title='Sukses',
            content=Label(
                text=message, 
                halign='center',
                valign='middle',
                font_size=16
            ),
            size_hint=(0.5, 0.3),
            separator_color=get_color_from_hex('#27ae60'),
            title_size='18sp',
            title_color=get_color_from_hex('#27ae60'),
            background_color=get_color_from_hex('#ffffff')
        )
        popup.open()
        Clock.schedule_once(lambda dt: popup.dismiss(), 1.5)
    
    def show_error_popup(self, message):
        """Show error popup"""
        popup = Popup(
            title='Error',
            content=Label(
                text=message, 
                halign='center',
                valign='middle',
                font_size=16
            ),
            size_hint=(0.5, 0.3),
            separator_color=get_color_from_hex('#e74c3c'),
            title_size='18sp',
            title_color=get_color_from_hex('#e74c3c'),
            background_color=get_color_from_hex('#ffffff')
        )
        popup.open()
    
    def return_to_inventory(self):
        """Return to inventory screen and refresh"""
        try:
            if hasattr(self, 'manager') and self.manager:
                self.manager.current = 'inventory'
                inventory_screen = self.manager.get_screen('inventory')
                if hasattr(inventory_screen, 'load_table'):
                    Clock.schedule_once(lambda dt: inventory_screen.load_table(), 0.1)
        except Exception as e:
            print(f"Error returning to inventory: {e}")
            import traceback
            traceback.print_exc()