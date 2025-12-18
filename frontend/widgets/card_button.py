from kivy.uix.boxlayout import BoxLayout
from kivy.uix.behaviors import ButtonBehavior
from kivy.properties import ListProperty


class CardButton(ButtonBehavior, BoxLayout):
    bg_color = ListProperty([0.9, 0.9, 0.9, 1])
