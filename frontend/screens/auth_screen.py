from kivy.uix.screenmanager import Screen
from kivy.app import App
from backend.user_service import login_user, register_user


class AuthScreen(Screen):
    mode = "login"

    def switch_mode(self):
        if self.mode == "login":
            self.mode = "register"
            self.ids.submit.text = "Daftar"
            self.ids.switch.text = "Sudah punya akun? Login"
        else:
            self.mode = "login"
            self.ids.submit.text = "Masuk"
            self.ids.switch.text = "Belum punya akun? Daftar"

        self.ids.message.text = ""

    def submit_action(self):
        username = self.ids.username.text.strip()
        password = self.ids.password.text.strip()

        if not username or not password:
            self.ids.message.text = "Username dan password wajib diisi"
            return

        app = App.get_running_app()

        if self.mode == "login":
            success, result = login_user(username, password)

            if success:
                app = App.get_running_app()
                app.current_user_id = result["id"] 
                app.current_user = result["username"]  
                app.root.current = "main"
                app.main_layout.screen_manager.current = "dashboard"

            else:
                self.ids.message.text = result

        else:
            success, message = register_user(username, password)
            self.ids.message.text = message

            if success:
                self.switch_mode()

    def on_pre_enter(self):
        self.ids.username.text = ""
        self.ids.password.text = ""
        self.ids.message.text = ""
