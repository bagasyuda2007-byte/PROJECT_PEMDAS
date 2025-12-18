from kivy.uix.screenmanager import Screen
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.utils import get_color_from_hex
from kivy.clock import Clock

class FormScreen(Screen):
    def on_pre_enter(self):
        """Clear form when entering screen"""
        if hasattr(self.ids, 'input_nama'):
            self.ids.input_nama.text = ""
        if hasattr(self.ids, 'input_kategori'):
            self.ids.input_kategori.text = ""
        if hasattr(self.ids, 'input_stok'):
            self.ids.input_stok.text = ""
        if hasattr(self.ids, 'input_harga'):
            self.ids.input_harga.text = ""
    
    def go_to_inventory(self):
        """Navigate back to inventory screen"""
        print("Navigating back to inventory screen")
        if hasattr(self, 'manager') and self.manager:
            self.manager.current = 'inventory'
    
    def tambah_barang(self):
        try:
            from kivy.app import App
            from backend.barang_service import tambah_barang

            app = App.get_running_app()
            app.update_dashboard()

            if not hasattr(app, "current_user_id"):
                self.show_error_popup("User belum login")
                return

            user_id = app.current_user_id 

            nama = self.ids.input_nama.text.strip()
            kategori = self.ids.input_kategori.text.strip()
            stok = self.ids.input_stok.text.strip()
            harga = self.ids.input_harga.text.strip()

            errors = []

            if not nama:
                errors.append("Nama barang harus diisi")
            if not kategori:
                errors.append("Kategori harus diisi")

            try:
                stok_int = int(stok)
                if stok_int < 0:
                    errors.append("Stok tidak boleh negatif")
            except ValueError:
                errors.append("Stok harus berupa angka")

            try:
                harga_float = float(harga)
                if harga_float < 0:
                    errors.append("Harga tidak boleh negatif")
            except ValueError:
                errors.append("Harga harus berupa angka")

            if errors:
                self.show_error_popup("\n".join(errors))
                return

            tambah_barang(
                user_id,
                nama,
                kategori,
                stok_int,
                harga_float
            )

            self.show_success_popup("Barang berhasil ditambahkan!")

            self.ids.input_nama.text = ""
            self.ids.input_kategori.text = ""
            self.ids.input_stok.text = ""
            self.ids.input_harga.text = ""

            Clock.schedule_once(lambda dt: self.return_to_inventory(), 1.2)

        except Exception as e:
            print(f"Error adding barang: {e}")
            self.show_error_popup(f"Gagal menambahkan barang:\n{e}")

    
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
            self.manager.current = 'inventory'
            
            inventory_screen = self.manager.get_screen('inventory')
            if hasattr(inventory_screen, 'load_table'):
                Clock.schedule_once(lambda dt: inventory_screen.load_table(), 0.5)
        except Exception as e:
            print(f"Error returning to inventory: {e}")