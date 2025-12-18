from kivy.uix.screenmanager import Screen
from kivy.clock import Clock
from kivy.app import App
from datetime import datetime
from backend.barang_service import get_all_barang
from backend.barang_masuk_service import get_all_barang_masuk
from backend.barang_keluar_service import get_all_barang_keluar

class DashboardScreen(Screen):

    def on_enter(self):
        self.update_stats() 
        self._refresh_event = Clock.schedule_interval(self.auto_refresh, 5)

    def on_leave(self):
        if hasattr(self, '_refresh_event'):
            self._refresh_event.cancel()

    def auto_refresh(self, dt):
        self.update_stats()
 
    def update_stats(self):
        try:
            app = App.get_running_app()
            user_id = getattr(app, "current_user_id", None)
            if not user_id:
                print("❌ User belum login")
                return

            from backend.barang_service import get_all_barang
            from backend.barang_masuk_service import get_all_barang_masuk
            from backend.barang_keluar_service import get_all_barang_keluar

            inventory = get_all_barang(user_id) or []
            masuk = get_all_barang_masuk(user_id) or []
            keluar = get_all_barang_keluar(user_id) or []

            # Untuk sqlite3.Row, gunakan indexing atau dict conversion
            total_barang = len(inventory)
            
            # Hitung total stok
            total_stok = 0
            for item in inventory:
                if isinstance(item, dict):
                    total_stok += int(item.get("stok", 0))
                else:
                    # Untuk sqlite3.Row
                    total_stok += int(item["stok"]) if "stok" in item.keys() else 0
            
            # Hitung total nilai
            total_nilai = 0
            for item in inventory:
                if isinstance(item, dict):
                    stok = int(item.get("stok", 0))
                    harga = int(item.get("harga", 0))
                else:
                    # Untuk sqlite3.Row
                    stok = int(item["stok"]) if "stok" in item.keys() else 0
                    harga = int(item["harga"]) if "harga" in item.keys() else 0
                total_nilai += stok * harga
            
            # Hitung barang masuk
            total_masuk = 0
            for m in masuk:
                if isinstance(m, dict):
                    total_masuk += int(m.get("jumlah", 0)) if "jumlah" in m else 0
                else:
                    # Untuk sqlite3.Row atau tuple
                    if len(m) > 2:
                        total_masuk += int(m[2])
            
            # Hitung barang keluar
            total_keluar = 0
            for k in keluar:
                if isinstance(k, dict):
                    total_keluar += int(k.get("jumlah", 0)) if "jumlah" in k else 0
                else:
                    # Untuk sqlite3.Row atau tuple
                    if len(k) > 2:
                        total_keluar += int(k[2])

            self.ids.total_barang.text = str(total_barang)
            self.ids.total_stok.text = str(total_stok)
            self.ids.total_nilai.text = f"Rp {total_nilai:,}"
            self.ids.barang_masuk.text = str(total_masuk)
            self.ids.barang_keluar.text = str(total_keluar)

            # Set waktu update
            now = datetime.now()
            update_time = now.strftime("%H:%M:%S")
            if hasattr(self, 'ids') and 'update_time_label' in self.ids:
                self.ids.update_time_label.text = f"Terakhir diperbarui: {update_time}"

            print("📊 Dashboard updated successfully")

        except Exception as e:
            print(f"❌ Error updating dashboard: {e}")
            import traceback
            traceback.print_exc()