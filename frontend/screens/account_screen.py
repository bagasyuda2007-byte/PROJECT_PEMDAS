from kivy.uix.screenmanager import Screen
from kivy.app import App
from kivy.properties import StringProperty
from kivy.core.window import Window
from kivy.clock import Clock


class AccountScreen(Screen):
    username = StringProperty("")
    email = StringProperty("user@example.com")
    member_since = StringProperty("January 2024")
    
    def on_enter(self):
        app = App.get_running_app()
        self.username = getattr(app, "current_user", "Guest User")
        # In a real app, you would fetch more user data here
        
    def on_logout(self):
        # Add logout functionality here
        app = App.get_running_app()
        print("Logout clicked")
        # app.current_user = None
        # app.switch_screen('login')  # Uncomment if you have login screen
        
    def on_edit_profile(self):
        # Add edit profile functionality here
        print("Edit profile clicked")