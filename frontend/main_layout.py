from kivy.uix.boxlayout import BoxLayout
from kivy.uix.screenmanager import ScreenManager
from sidebar import Sidebar

from screens.dashboard_screen import DashboardScreen
from screens.inventory_screen import InventoryScreen
from screens.transaction_screen import TransactionScreen
from screens.history_screen import HistoryScreen
from screens.form_screen import FormScreen
from screens.edit_screen import EditScreen
from screens.account_screen import AccountScreen


class MainLayout(BoxLayout):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'horizontal'

        self.sidebar = Sidebar()
        self.screen_manager = ScreenManager()

        self.sidebar.set_screen_manager(self.screen_manager)
        self.sidebar.set_screen_callback(self.on_sidebar_change)

        self.create_screens()

        self.add_widget(self.sidebar)
        self.add_widget(self.screen_manager)

    def create_screens(self):
        print("🖥 Membuat screens...")

        self.screen_manager.add_widget(DashboardScreen(name='dashboard'))
        self.screen_manager.add_widget(InventoryScreen(name='inventory'))
        self.screen_manager.add_widget(FormScreen(name='form'))
        self.screen_manager.add_widget(EditScreen(name='edit'))
        self.screen_manager.add_widget(TransactionScreen(name='transaction'))
        self.screen_manager.add_widget(HistoryScreen(name='history'))
        self.screen_manager.add_widget(AccountScreen(name="account"))

        self.screen_manager.current = 'dashboard'
        print("📋 Screens:", self.screen_manager.screen_names)

    def on_sidebar_change(self, screen_name):
        print(f"➡️ Sidebar request screen: {screen_name}")

        if screen_name == "logout":
            from kivy.app import App
            app = App.get_running_app()
            app.current_user_id = None
            app.root.current = "auth"
            return

        if screen_name in self.screen_manager.screen_names:
            self.screen_manager.current = screen_name
