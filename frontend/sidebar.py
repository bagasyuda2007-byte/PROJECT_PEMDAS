from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.graphics import Color, Rectangle
from kivy.properties import ObjectProperty
from kivy.metrics import dp
from kivy.uix.widget import Widget
from kivy.uix.image import Image
from kivy.resources import resource_find
from kivy.app import App
from kivy.uix.popup import Popup

class SidebarItem(Button):
    """Custom button untuk item sidebar - UI diperbaiki, logika tetap sama"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.background_normal = ''
        self.background_color = (0, 0, 0, 0)

        self.color = (1, 1, 1, 1)
        self.font_size = dp(15)
        self.halign = 'left'
        self.valign = 'middle'
        self.padding = [dp(22), 0, 0, 0]

        self.size_hint_y = None
        self.height = dp(48)

        with self.canvas.before:
            Color(0, 0, 0, 0) 
            self.rect = Rectangle(pos=self.pos, size=self.size)

        self.bind(pos=self.update_rect, size=self.update_rect)

    def update_rect(self, *args):
        """Update posisi background rectangle"""
        if hasattr(self, 'rect'):
            self.rect.pos = self.pos
            self.rect.size = self.size

    def on_state(self, instance, value):
        """Perbaikan tampilan pilihan item"""
        self.canvas.before.clear()

        with self.canvas.before:
            if value == 'down':
                Color(0.15, 0.48, 0.78, 1)
            else:
                Color(0, 0, 0, 0)

            self.rect = Rectangle(pos=self.pos, size=self.size)


class Sidebar(BoxLayout):
    """Sidebar utama (UI diperhalus, logika tetap sama)"""
    screen_manager = ObjectProperty(None)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.orientation = 'vertical'
        self.size_hint_x = None
        self.width = dp(200)

        with self.canvas.before:
            Color(0.08, 0.12, 0.22, 1)
            self.rect = Rectangle(pos=self.pos, size=self.size)

        self.bind(pos=self.update_rect, size=self.update_rect)

        self.build_sidebar()  

    def update_rect(self, *args):
        if hasattr(self, 'rect'):
            self.rect.pos = self.pos
            self.rect.size = self.size

    def build_sidebar(self):
        """Build komponen sidebar — tampilan diperbaiki"""
        logo_box = BoxLayout(
            size_hint_y=None,
            height=dp(140),
            padding=[0, dp(5), 0, dp(10)],
            orientation='vertical'
        )

        logo_path = resource_find("assets/logo.png")
        logo = Image(
            source=logo_path if logo_path else "assets/logo.png",
            size_hint=(None, None),
            size=(dp(150), dp(100)),
            allow_stretch=True,
            keep_ratio=True,
            pos_hint={"center_x": 0.5}
        )
        logo_box.add_widget(logo)
        self.add_widget(logo_box)

        # MENU
        menu_col = BoxLayout(
            orientation='vertical',
            spacing=dp(3),
            padding=[0, dp(18), 0, 0]
        )

        menu_items = [
            ('dashboard', 'Dashboard', ''),
            ('inventory', 'Inventory', ''),
            ('transaction', 'Transaction', ''),
            ('history', 'History', ''),
            ('account', 'Account', ''),
            ('logout', 'Logout', '')
        ]

        self.menu_buttons = {}

        for item_id, text, icon in menu_items:
            btn = SidebarItem(
                text=f"{text}",
                on_release=lambda btn, screen=item_id: self.on_menu_click(screen)
            )

            if item_id == 'dashboard':
                btn.state = 'down'

            self.menu_buttons[item_id] = btn
            menu_col.add_widget(btn)

        self.add_widget(menu_col)

        self.add_widget(Widget(size_hint_y=1))

        footer = BoxLayout(
            size_hint_y=None,
            height=dp(40),
            padding=[dp(20), dp(5)]
        )

        version = Label(
            text="v1.0.0",
            font_size=dp(12),
            color=(0.6, 0.6, 0.6, 1),
            halign='left',
            valign='middle'
        )
        version.bind(size=version.setter('text_size'))
        footer.add_widget(version)

        self.add_widget(footer)

    def on_menu_click(self, screen_name):
        if screen_name == "logout":
            for btn in self.menu_buttons.values():
                btn.state = 'normal'
            self.handle_logout()
            return

        for k, btn in self.menu_buttons.items():
            btn.state = 'down' if k == screen_name else 'normal'

        if hasattr(self, 'screen_callback'):
            self.screen_callback(screen_name)
        else:
            print("⚠ Sidebar: screen_callback belum diset")

    def handle_logout(self):
        content = BoxLayout(
            orientation="vertical",
            padding=20,
            spacing=15
        )

        content.add_widget(Label(
            text="Apakah Anda yakin ingin logout?",
            size_hint_y=None,
            height=40
        ))

        btn_layout = BoxLayout(size_hint_y=None, height=40, spacing=10)

        btn_yes = Button(text="Iya")
        btn_no = Button(text="Batal")

        btn_layout.add_widget(btn_no)
        btn_layout.add_widget(btn_yes)
        content.add_widget(btn_layout)

        popup = Popup(
            title="Konfirmasi Logout",
            content=content,
            size_hint=(None, None),
            size=(400, 200),
            auto_dismiss=False
        )

        # aksi tombol
        btn_no.bind(on_release=lambda x: popup.dismiss())
        btn_yes.bind(on_release=lambda x: self.confirm_logout(popup))

        popup.open()

    def confirm_logout(self, popup):
        popup.dismiss()
        app = App.get_running_app()

        if hasattr(app, "current_user"):
            app.current_user = None

        app.root.current = "auth"

    def set_screen_callback(self, callback):
        self.screen_callback = callback

    def set_screen_manager(self, manager):
        self.screen_manager = manager
