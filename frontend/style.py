from kivy.utils import get_color_from_hex

class Colors:
    PRIMARY = get_color_from_hex('#3498db')
    SUCCESS = get_color_from_hex('#2ecc71')
    DANGER = get_color_from_hex('#e74c3c')
    WARNING = get_color_from_hex('#f39c12')
    INFO = get_color_from_hex('#2980b9')
    LIGHT = get_color_from_hex('#ecf0f1')
    DARK = get_color_from_hex('#2c3e50')
    GRAY = get_color_from_hex('#95a5a6')
    WHITE = get_color_from_hex('#ffffff')


class FontSizes:
    TITLE = 24
    SUBTITLE = 20
    HEADER = 16
    BODY = 14
    SMALL = 12


class Spacing:
    SMALL = 5
    MEDIUM = 10
    LARGE = 20
    XLARGE = 30