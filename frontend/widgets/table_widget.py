from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.boxlayout import BoxLayout
from kivy.graphics import Color, Rectangle, Line
from kivy.utils import get_color_from_hex
from kivy.metrics import dp
from kivy.properties import NumericProperty, ObjectProperty

class ActionButtons(BoxLayout):
    """Container untuk tombol aksi Edit dan Delete"""
    item_id = NumericProperty(0)
    on_edit = ObjectProperty(None)
    on_delete = ObjectProperty(None)
    
    def __init__(self, item_id, on_edit_callback, on_delete_callback, **kwargs):
        super().__init__(**kwargs)
        self.item_id = item_id
        self.on_edit = on_edit_callback
        self.on_delete = on_delete_callback
        self.size_hint_y = None
        self.height = dp(35)
        self.spacing = dp(5)
        self.padding = dp(5)

        edit_btn = Button(
            text="EDIT",
            size_hint=(None, None),
            size=(dp(60), dp(30)),
            background_color=get_color_from_hex('#3498db'),
            background_normal='',
            color=get_color_from_hex('#ffffff'),
            font_size=dp(12),
            bold=True
        )
        edit_btn.bind(on_release=lambda x: self.on_edit(self.item_id))

        delete_btn = Button(
            text="HAPUS",
            size_hint=(None, None),
            size=(dp(60), dp(30)),
            background_color=get_color_from_hex('#e74c3c'),
            background_normal='',
            color=get_color_from_hex('#ffffff'),
            font_size=dp(12),
            bold=True
        )
        delete_btn.bind(on_release=lambda x: self.on_delete(self.item_id))
        
        self.add_widget(edit_btn)
        self.add_widget(delete_btn)


class TableWidget(GridLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        print("TableWidget initialized")
        self.data_rows = [] 
        self.cols = 5  
        self.size_hint_y = None
        self.height = dp(100)
        self.spacing = dp(1)
        self.padding = dp(5)

        self.on_edit_callback = None
        self.on_delete_callback = None

        self._add_header()
    
    def set_callbacks(self, on_edit, on_delete):
        """Set callback functions for edit and delete buttons"""
        self.on_edit_callback = on_edit
        self.on_delete_callback = on_delete
    
    def _add_header(self):
        """Add table headers"""
        headers = ['NAMA BARANG', 'KATEGORI', 'STOK', 'HARGA', 'AKSI']
        
        for header in headers:
            label = Label(
                text=header,
                bold=True,
                color=get_color_from_hex('#ffffff'),
                font_size=dp(16),
                size_hint_y=None,
                height=dp(45),
                halign='center',
                valign='middle'
            )
            
            with label.canvas.before:
                Color(rgba=get_color_from_hex('#2c3e50'))
                Rectangle(pos=label.pos, size=label.size)
                # Border
                Color(rgba=get_color_from_hex('#ffffff'))
                Line(rectangle=(label.x, label.y, label.width, label.height), width=1)

            def update_bg(instance, value):
                instance.canvas.before.clear()
                with instance.canvas.before:
                    Color(rgba=get_color_from_hex('#2c3e50'))
                    Rectangle(pos=instance.pos, size=instance.size)
                    Color(rgba=get_color_from_hex('#ffffff'))
                    Line(rectangle=(instance.x, instance.y, instance.width, instance.height), width=1)
            
            label.bind(size=update_bg, pos=update_bg)
            self.add_widget(label)
    
    def add_row(self, row_data):
        """Add a row of data to table"""
        try:
            # Struktur data dari DB:
            # (id, nama, kategori, stok, harga)
            if not isinstance(row_data, (list, tuple)) or len(row_data) != 5:
                print(f"❌ Invalid row data: {row_data}")
                return

            item_id = row_data[0]
            nama = str(row_data[1])
            kategori = str(row_data[2])
            stok = row_data[3]
            harga = row_data[4]

            print(f"Adding row - ID:{item_id}, Nama:{nama}, Stok:{stok}")

            row_index = (len(self.children) - self.cols) // self.cols
            bg_color = (
                get_color_from_hex('#ffffff')
                if row_index % 2 == 0
                else get_color_from_hex('#f8f9fa')
            )

            # Nama
            self.add_widget(self._create_label(nama, bg_color))

            # Kategori
            self.add_widget(self._create_label(kategori, bg_color, color='#7f8c8d'))

            # Stok
            stok_label = self._create_label(str(stok), bg_color)
            try:
                stok_int = int(stok)
                if stok_int <= 0:
                    stok_label.text = "HABIS"
                    stok_label.color = get_color_from_hex('#e74c3c')
                    stok_label.bold = True
                elif stok_int < 10:
                    stok_label.text = f"{stok_int} (Kurang)"
                    stok_label.color = get_color_from_hex('#f39c12')
                    stok_label.bold = True
                else:
                    stok_label.color = get_color_from_hex('#27ae60')
            except:
                pass
            self.add_widget(stok_label)

            # Harga
            self.add_widget(
                self._create_label(
                    f"Rp {int(harga):,}",
                    bg_color,
                    color='#2980b9',
                    bold=True
                )
            )

            # Aksi
            action_cell = ActionButtons(
                item_id=item_id,
                on_edit_callback=self.on_edit_callback,
                on_delete_callback=self.on_delete_callback,
                size_hint_y=None,
                height=dp(40)
            )
            self._add_action_bg(action_cell, bg_color)
            self.add_widget(action_cell)

            self.height = self.minimum_height

        except Exception as e:
            print(f"❌ Error in add_row: {e}")


    def _create_label(self, text, bg_color, color='#2c3e50', bold=False):
        label = Label(
            text=text,
            color=get_color_from_hex(color),
            font_size=dp(14),
            bold=bold,
            size_hint_y=None,
            height=dp(40),
            halign='center',
            valign='middle'
        )
        self.add_cell_background(label, bg_color)
        return label


    def _add_action_bg(self, widget, bg_color):
        with widget.canvas.before:
            Color(rgba=bg_color)
            Rectangle(pos=widget.pos, size=widget.size)
            Color(rgba=get_color_from_hex('#e0e0e0'))
            Line(rectangle=(widget.x, widget.y, widget.width, widget.height), width=0.5)

        def update_bg(instance, value):
            instance.canvas.before.clear()
            with instance.canvas.before:
                Color(rgba=bg_color)
                Rectangle(pos=instance.pos, size=instance.size)
                Color(rgba=get_color_from_hex('#e0e0e0'))
                Line(rectangle=(instance.x, instance.y, instance.width, instance.height), width=0.5)

        widget.bind(size=update_bg, pos=update_bg)

    
    def add_cell_background(self, label, bg_color):
        """Helper method to add background to table cell"""
        with label.canvas.before:
            Color(rgba=bg_color)
            Rectangle(pos=label.pos, size=label.size)
            Color(rgba=get_color_from_hex('#e0e0e0'))
            Line(rectangle=(label.x, label.y, label.width, label.height), width=0.5)

        def update_cell_bg(instance, value, color=bg_color):
            instance.canvas.before.clear()
            with instance.canvas.before:
                Color(rgba=color)
                Rectangle(pos=instance.pos, size=instance.size)
                Color(rgba=get_color_from_hex('#e0e0e0'))
                Line(rectangle=(instance.x, instance.y, instance.width, instance.height), width=0.5)
        
        label.bind(size=update_cell_bg, pos=update_cell_bg)
    
    def clear_widgets(self):
        print("Clearing table widgets...")

        self.data_rows = []

        for child in self.children[:]:
            self.remove_widget(child)
            
        self._add_header()

        print(f"Table cleared. Children: {len(self.children)}")
