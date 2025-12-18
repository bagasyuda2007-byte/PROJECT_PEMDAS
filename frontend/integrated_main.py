import sys
import os
from kivy.config import Config

Config.set('graphics', 'width', '1200')
Config.set('graphics', 'height', '800')
Config.set('graphics', 'minimum_width', '1000')
Config.set('graphics', 'minimum_height', '700')

current_dir = os.path.dirname(os.path.abspath(__file__))   
project_root = os.path.dirname(current_dir)                

sys.path.insert(0, current_dir)
sys.path.insert(0, project_root)
sys.path.insert(0, os.path.join(project_root, 'backend'))

print("=" * 60)
print("🚀 STARTING MANAJEMEN BARANG APPLICATION") 
print("=" * 60)

from kivy.app import App
from kivy.lang import Builder
from widgets.card_button import CardButton
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.uix.screenmanager import ScreenManager, Screen

from widgets.table_widget import TableWidget

from backend.database import init_db
from backend.barang_service import get_all_barang
from backend.barang_masuk_service import get_all_barang_masuk
from backend.barang_keluar_service import get_all_barang_keluar

from main_layout import MainLayout
from screens.auth_screen import AuthScreen  


class AuthWrapper(Screen):
    pass

class MainWrapper(Screen):
    pass


class BarangAppWithSidebar(App):
    current_user_id = None 
    def build(self):
        init_db()

        Builder.load_file("screens/auth_screen.kv")
        Builder.load_file("screens/dashboard_screen.kv")
        Builder.load_file("screens/inventory_screen.kv")
        Builder.load_file("screens/transaction_screen.kv")
        Builder.load_file("screens/history_screen.kv")
        Builder.load_file("screens/form_screen.kv")
        Builder.load_file("screens/edit_screen.kv")
        Builder.load_file("screens/account_screen.kv")

        Window.clearcolor = (0.95, 0.96, 0.98, 1)

        root_sm = ScreenManager()

        auth_screen = AuthWrapper(name="auth")
        auth_screen.add_widget(AuthScreen())
        root_sm.add_widget(auth_screen)

        main_screen = MainWrapper(name="main")

        self.main_layout = MainLayout() 
        self.root_layout = self.main_layout
        main_screen.add_widget(self.main_layout)

        root_sm.add_widget(main_screen)

        root_sm.current = "auth"

        return root_sm
    
    def get_main_sm(self):
        main_screen = self.root.get_screen("main")
        main_layout = main_screen.children[0]
        return main_layout.screen_manager

    def on_start(self):
        print("\n📦 Loading initial data...")
        self.refresh_all_data()
        Clock.schedule_interval(self.update_dashboard, 5)  

    def refresh_all_data(self):
        from kivy.app import App
        from backend.barang_service import get_all_barang

        app = App.get_running_app()

        if not hasattr(app, "current_user_id"):
            print("❌ User belum login")
            return

        user_id = app.current_user_id

        data = get_all_barang(user_id)
        for i in data:
            print(i)

    def update_dashboard(self, dt=0):
        try:
            dashboard = self.root_layout.screen_manager.get_screen('dashboard')
            if hasattr(dashboard, 'update_stats'):
                dashboard.update_stats() 
                print("📊 Dashboard updated")
        except Exception as e:
            print(f"⚠ Dashboard update failed: {e}")

    def refresh_inventory(self):
        try:
            inventory = self.root_layout.screen_manager.get_screen('inventory')
            if hasattr(inventory, 'load_table'):
                inventory.load_table()
                print("🔄 Inventory refreshed")
        except Exception as e:
            print(f"⚠ Inventory refresh failed: {e}")


if __name__ == "__main__":
    try:
        BarangAppWithSidebar().run()
    except Exception as e:
        print(f"\n💥 FATAL ERROR: {e}")
        import traceback
        traceback.print_exc()
