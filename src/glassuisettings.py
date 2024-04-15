import os as os
import tkinter
from tkinter import ttk

from color_utils import is_dark_theme
from simple_settings import SimpleSettings
from ui.style_utils import Palette, configure_styles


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

    PRESET_DEVICES = "preset_devices"

    USER_CMD_PREFIX = "user_cmd_"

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
        self.root = root  # A bit 'service locator' pattern, having (tk) root attached here
        self.ip = self.get(self.IP, default="192.168.1.20")

        if not GlassUiSettings.default:
            GlassUiSettings.default = self

        style = ttk.Style()
        self.style = style

        # Requires style defined above
        self.palette = Palette(self.is_dark_mode())
        pal = self.palette

        configure_styles(style, pal)
