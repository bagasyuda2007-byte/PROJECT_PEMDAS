from kivy.uix.screenmanager import Screen
from kivy.clock import Clock
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.graphics import Color, Rectangle
from kivy.utils import get_color_from_hex
from kivy.graphics import Color, Rectangle

class InventoryScreen(Screen):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'inventory'
    
    def on_enter(self, *args):
        """Called when screen becomes active"""
        print(f"\n🟢 InventoryScreen.on_enter() - {self.name}")

        if hasattr(self, 'ids') and 'table_barang' in self.ids:
            print("Setting table callbacks...")
            try:
                self.ids.table_barang.set_callbacks(
                    on_edit=self.edit_barang,
                    on_delete=self.delete_barang
                )
                print("✅ Table callbacks set")
            except Exception as e:
                print(f"❌ Error setting callbacks: {e}")
        else:
            print("⚠ table_barang not found in ids")
            if hasattr(self, 'ids'):
                print(f"   Available ids: {list(self.ids.keys())}")

        Clock.schedule_once(lambda dt: self.load_table(), 0.5)
    
    def load_table(self):
        print("\n📊 LOAD_TABLE STARTED")

        try:
            from kivy.app import App
            from backend.barang_service import get_all_barang

            app = App.get_running_app()
            app.update_dashboard()

            if not hasattr(app, "current_user_id"):
                print("❌ User belum login")
                return

            user_id = app.current_user_id

            if 'table_barang' not in self.ids:
                print("❌ table_barang tidak ditemukan di KV")
                print("Available ids:", self.ids.keys())
                return

            table = self.ids.table_barang
            table.clear_widgets()

            data = get_all_barang(user_id)
            print(f"📦 Retrieved {len(data)} rows")

            if not data:
                table.add_widget(Label(
                    text="Tidak ada data barang",
                    halign="center"
                ))
                return

            for row in data:
                table.add_row((
                    row["id"],
                    row["nama"],
                    row["kategori"],
                    row["stok"],
                    row["harga"]
                ))
                
            table.height = table.minimum_height
            print("📊 LOAD_TABLE COMPLETED")

        except Exception as e:
            print(f"❌ ERROR in load_table: {e}")
            import traceback
            traceback.print_exc()

            if hasattr(self, 'ids') and 'table_barang' in self.ids:
                error_label = Label(
                    text=f"❌ Error: {str(e)[:50]}...",
                    color=get_color_from_hex('#e74c3c'),
                    font_size=16,
                    size_hint_y=None,
                    height=40,
                    halign='center'
                )
                error_label.bind(size=error_label.setter('text_size'))
                self.ids.table_barang.add_widget(error_label)
        
        print("\n📊 LOAD_TABLE COMPLETED")
    
    def go_to_form(self):
        """Navigate to form screen"""
        print("Navigating to form screen")
        if hasattr(self, 'manager') and self.manager:
            self.manager.current = 'form'
    
    def edit_barang(self, barang_id):
        from kivy.app import App
        app = App.get_running_app()
        app.update_dashboard()

        user_id = app.current_user_id
        from backend.barang_service import get_barang_by_id

        barang = get_barang_by_id(user_id, barang_id)
        if not barang:
            return

        # ✅ AMBIL EDIT SCREEN
        edit_screen = self.manager.get_screen('edit')

        # ✅ KIRIM ID BARANG
        edit_screen.load_barang_data(barang_id)

        # ✅ PINDAH SCREEN
        self.manager.current = 'edit'
    
    def delete_barang(self, barang_id):
        print(f"\n🗑️ Delete barang dengan ID: {barang_id}")

        from kivy.app import App
        app = App.get_running_app()
        app.update_dashboard()

        if not hasattr(app, "current_user_id"):
            print("❌ User belum login")
            return

        user_id = app.current_user_id

        content = BoxLayout(orientation='vertical', spacing=10, padding=20)

        warning_label = Label(
            text="Apakah Anda yakin ingin menghapus barang ini?",
            font_size=18,
            bold=True,
            color=get_color_from_hex('#c0392b'),
            halign='center'
        )
        warning_label.bind(size=warning_label.setter('text_size'))
        content.add_widget(warning_label)

        # Ambil nama barang
        try:
            from backend.barang_service import get_barang_by_id
            barang = get_barang_by_id(user_id, barang_id)
            if barang:
                content.add_widget(Label(
                    text=f"Nama: {barang['nama']}",
                    halign='center'
                ))
        except Exception as e:
            print("⚠ Gagal ambil data barang:", e)

        btn_layout = BoxLayout(spacing=10, size_hint_y=None, height=50)

        cancel_btn = Button(text="BATAL")
        delete_btn = Button(text="HAPUS", background_color=get_color_from_hex('#e74c3c'))

        btn_layout.add_widget(cancel_btn)
        btn_layout.add_widget(delete_btn)
        content.add_widget(btn_layout)

        popup = Popup(
            title='Konfirmasi Hapus',
            content=content,
            size_hint=(0.5, 0.4)
        )

        def confirm_delete(instance):
            from backend.barang_service import delete_barang
            success = delete_barang(user_id, barang_id)

            if success:
                popup.dismiss()
                Clock.schedule_once(lambda dt: self.load_table(), 0.3)
                print("✅ Barang berhasil dihapus")
            else:
                print("❌ Barang gagal dihapus")

        delete_btn.bind(on_release=confirm_delete)
        cancel_btn.bind(on_release=lambda x: popup.dismiss())

        popup.open()


    def export_inventory_pdf(self):
        print("\n📄 Exporting inventory to PDF...")

        try:
            from kivy.app import App
            from backend.barang_service import get_all_barang
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import A4
            from reportlab.lib.units import cm
            from kivy.uix.popup import Popup
            from kivy.uix.label import Label

            app = App.get_running_app()

            # ✅ VALIDASI LOGIN
            if not hasattr(app, "current_user_id"):
                print("❌ User belum login")
                return

            user_id = app.current_user_id

            data_barang = get_all_barang(user_id)

            if not data_barang:
                print("⚠ Tidak ada data barang")
                return

            # ✅ HEADER TABEL
            data = [
                ["Nama Barang", "Kategori", "Stok", "Harga"]
            ]

            # ✅ ISI DATA
            for row in data_barang:
                data.append([
                    row["nama"],
                    row["kategori"],
                    row["stok"],
                    f"Rp {row['harga']:,}"
                ])

            file_path = "inventory_report.pdf"
            pdf = SimpleDocTemplate(file_path, pagesize=A4)

            table = Table(data, colWidths=[6*cm, 5*cm, 3*cm, 4*cm])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
                ('GRID', (0,0), (-1,-1), 0.8, colors.black),
                ('FONTNAME', (0,0), (-1,0), "Helvetica-Bold"),
                ('FONTSIZE', (0,0), (-1,-1), 10),
                ('ALIGN', (2,1), (-1,-1), 'CENTER'),
                ('ALIGN', (3,1), (-1,-1), 'RIGHT'),
            ]))

            pdf.build([table])

            print(f"📄 PDF berhasil dibuat: {file_path}")

            Popup(
                title="PDF Berhasil Dibuat",
                content=Label(text=f"File tersimpan sebagai:\n{file_path}"),
                size_hint=(0.5, 0.3)
            ).open()

        except Exception as e:
            print(f"❌ ERROR Export PDF: {e}")
            import traceback
            traceback.print_exc()