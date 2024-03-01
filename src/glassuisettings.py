import math
import os as os
import tkinter
from tkinter import ttk

from color_utils import is_dark_theme
from simple_settings import SimpleSettings

class Palette:
    # This is a text style name
    COLOR_TEXT_HIGHLIGHT = "highlight"

    def __init__(self, settings):
        # Default for light mode
        self.control_text = "#222"
        self.disabled_control_text = "#bbb"
        self.warning_text = "#C22"
        self.text_highlight = "red"             # Highlight in text box
        self.label_highlight = "darkorange"     # Highlight for forms text (labels)

        if settings.is_dark_mode():
            self.control_text = "#eee"
            self.disabled_control_text = "#888"
            self.warning_text = "#E62"
            self.text_highlight = "yellow"
            self.label_highlight = "orange"


class GlassUiSettings(SimpleSettings):
    """
    Glass specific settings

    Defs to avoid client code understanding json structure.

    Settings need creating after tk initialisation - the styles require tk styles DB.
    """

    OUTPUT_FORMAT = "output_format"
    IP = "ip"
    CHERRY_IMAGE_PATH = "cherry_image_path"
    LLAMA_IMAGE_PATH = "llama_image_path"
    RCU_IMAGE_PATH = "rcu_image_path"
    LOGS_PATH = "logs_path"
    LOGS_FOLDER_NAME_LLAMA = "logs_folder_name_llama"
    LOGS_FOLDER_NAME_CHERRY = "logs_folder_name_cherry"
    PROCESS_LOGS_PATH = "process_logs_path"
    SCREEN_CAPTURE_PATH = "screen_capture_path"

    USER_CMD_PREFIX = "user_cmd_"

    STYLE_WARNING_BUTTON = "Warning.TButton"
    STYLE_TOGGLE_BUTTON = "Toggle.TButton"

    default = None

    @classmethod
    def get_default(cls) -> "GlassUiSettings" or None:
        """
        Follows the iOS/Swift pattern of resource locator for a default instance (first created).
        """
        return GlassUiSettings.default

    @classmethod
    def copy_to_clipboard(cls, text):
        default = GlassUiSettings.default
        if default and default.root:
            default.root.clipboard_clear()
            default.root.clipboard_append(text)

    def is_dark_mode(self):
        return is_dark_theme(self.root, self.style)

    def configure_text_styles(self, tk_text):
        highlight_text_color = self.palette.text_highlight
        tk_text.tag_configure(Palette.COLOR_TEXT_HIGHLIGHT, foreground=highlight_text_color)

    def __init__(self, root: tkinter.Tk):
        path = os.path.join(os.getcwd(), "glass_ui_settings.json")
        super().__init__(path)
        self.root = root    # A bit 'service locator' pattern, having (tk) root attached here
        self.ip = self.get(self.IP, default="192.168.1.20")

        # Debatable if styles are part of settings

        # Button colors - don't play well with Mac, button backgrounds doesn't work although foreground does.
        style = ttk.Style()
        self.style = style
        # We could define the style here, but the default 'aqua' looks native on Mac.
        # https://stackoverflow.com/questions/23750141/tkinter-ttk-widgets-ignoring-background-color
        # style.theme_use('aqua')  # 'aqua' is Mac, 'default' or 'classic'
        # style.theme_use('clam')  # 'aqua' is Mac, 'default' or 'classic'

        # Requires style defined above
        self.palette = Palette(self)
        pal = self.palette

        style.configure("Warning.TButton", foreground=pal.warning_text)
        style.configure("Toggle.TButton", foreground=pal.control_text)  # This is the 'normal' state (which isn't in the map), "#ddd" dark mode

        # On Mac default styling appears to have "invisible" splitter/sash in Panedwindow <sigh>.
        # Unless you use "clam" theme (which is horrible)
        # style.configure('custom.TPanedwindow', background='red')
        # style.configure('custom.TPanedwindow.Sash', relief='flat', gripcount=15, handlesize=10, sashthinkness=20, sashpad=10)

        # Debug ONLY - highlight UI layout regions (doesn't work on Mac - but very colourful on PC).
        # style.configure("TLabelframe", background="red", foreground="blue", bordercolor="green")
        # style.configure("TFrame", background="red", foreground="blue", bordercolor="green")

        # ttk styles are pretty poorly documented, some good supplementary documentation here:
        # https://ultrapythonic.com/ttk-and-ttk-style/
        # Note: active is hover state - NOT just 'normal' which isn't a state.
        style.map(
            "Toggle.TButton", foreground=[("active", pal.control_text), ("disabled", pal.disabled_control_text)]
        )

        if not GlassUiSettings.default:
            GlassUiSettings.default = self
