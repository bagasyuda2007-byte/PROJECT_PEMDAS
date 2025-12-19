from kivy.uix.gridlayout import GridLayout
from kivy.properties import StringProperty, NumericProperty
from kivy.utils import get_color_from_hex
from kivy.graphics import Color, Rectangle, Line
from kivy.metrics import dp
from kivy.properties import StringProperty

class HistoryRow(GridLayout):
    id_transaksi = NumericProperty(0)
    tanggal = StringProperty("")
    nama = StringProperty("")
    jenis = StringProperty("")
    jumlah = NumericProperty(0)
    harga = StringProperty("-")
    catatan = StringProperty("")
    index = NumericProperty(0) 

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.cols = 7
        self.size_hint_y = None
        self.height = dp(45)
        self.spacing = dp(1)

        # warna zebra
        bg = "#ffffff" if self.index % 2 == 0 else "#f8f9fa"
        self.bg_color = get_color_from_hex(bg)

        with self.canvas.before:
            Color(rgba=self.bg_color)
            self.rect = Rectangle(pos=self.pos, size=self.size)
            Color(rgba=get_color_from_hex("#e0e0e0"))
            Line(rectangle=(self.x, self.y, self.width, self.height), width=0.5)

        self.bind(pos=self.update_bg, size=self.update_bg)

    def update_bg(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size
