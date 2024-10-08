import tkinter as tk
from tkinter import ttk

from _tkinter import TclError

from color_utils import is_dark_theme
from ui.style_utils import Palette, configure_styles


class TkUtils:
    """
    Service locator for Tk-root and utility functions.
    """
    default: "TkUtils" or None = None  # Class member - service locator in the Swift style

    @classmethod
    def get_default(cls) -> "TkUtils" or None:
        """
        Follows the iOS/Swift pattern of resource locator for a default instance (first created).
        """
        return TkUtils.default

    @classmethod
    def get_tk_root(cls) -> tk.Tk or None:
        if TkUtils.default:
            return TkUtils.default.root
        return None

    @classmethod
    def copy_to_clipboard(cls, text):
        root = TkUtils.get_tk_root()
        if root:
            root.clipboard_clear()
            root.clipboard_append(text)

    @classmethod
    def paste_from_clipboard(cls):
        root = TkUtils.get_tk_root()
        result = ""
        if root:
            try:
                result = root.selection_get(selection='CLIPBOARD')
            except TclError:
                # If the clipboard is empty
                ...
        return result

    def is_dark_mode(self):
        return is_dark_theme(self.root, self.style)

    def configure_text_styles(self, tk_text):
        highlight_text_color = self.palette.text_highlight
        lowlight_text_color = self.palette.text_lowlight
        accent1light_text_color = self.palette.text_accent1
        tk_text.tag_configure(Palette.COLOR_TEXT_HIGHLIGHT, foreground=highlight_text_color)
        tk_text.tag_configure(Palette.COLOR_TEXT_LOWLIGHT, foreground=lowlight_text_color)
        tk_text.tag_configure(Palette.COLOR_TEXT_ACCENT1, foreground=accent1light_text_color)

    @classmethod
    def default_text_styles(cls, tk_text):
        default = TkUtils.get_default()
        if default:
            default.configure_text_styles(tk_text)

    @classmethod
    def get_default_palette(cls) -> Palette or None:
        default = TkUtils.get_default()
        if default:
            return default.palette
        return None

    @classmethod
    def default_palette_text_to_color(cls, text):
        result = "blue"
        pal = TkUtils.get_default_palette()
        if pal:
            result = pal.ui_text_to_color(text)
        return result


    def __init__(self, tk_root):
        self.root = tk_root
        if not TkUtils.default:
            TkUtils.default = self    # Class member - service locator in the Swift style

        style = ttk.Style()
        self.style = style

        # Requires style defined above
        self.palette = Palette(self.is_dark_mode())
        pal = self.palette

        configure_styles(style, pal)
