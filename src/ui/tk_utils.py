import tkinter as tk
from tkinter import ttk

from _tkinter import TclError

from color_utils import is_dark_theme
from ui.style_utils import UiPalette, configure_styles


class TkUtils:
    """
    Service locator for Tk-root and utility functions.

    Create an instance of TkUtils when you start Tk, proving root to it and you're set.
    The get_default() method will return the first instance created (service locator).
    """
    # Forward declaration for type hinting, can't use "TkUtils" with '|' operator in type hints, so you have to
    # quote the whole type hint. Python really isn't very strong on type hints <sigh>.
    default: '"TkUtils" | None' = None  # Class member - service locator in the Swift style

    @classmethod
    def get_default(cls) -> '"TkUtils" | None':
        """
        Follows the iOS/Swift pattern of resource locator for a default instance (first created).
        """
        return TkUtils.default

    @classmethod
    def get_tk_root(cls) -> tk.Tk | None:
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

    @classmethod
    def is_ui_dark_mode(cls):
        if not TkUtils.default:
            return False
        return TkUtils.default.is_dark_mode()

    def configure_text_styles(self, tk_text):
        highlight_text_color = self.palette.text_highlight
        lowlight_text_color = self.palette.text_lowlight
        accent1light_text_color = self.palette.text_accent1
        tk_text.tag_configure(UiPalette.ColorNames.HIGHLIGHT, foreground=highlight_text_color)
        tk_text.tag_configure(UiPalette.ColorNames.LOWLIGHT, foreground=lowlight_text_color)
        tk_text.tag_configure(UiPalette.ColorNames.ACCENT1, foreground=accent1light_text_color)

        # Inverted text highlight
        tk_text.tag_configure(UiPalette.ColorNames.TEXT_HIGHLIGHT_INVERTED,
                              foreground=self.palette.text_highlight_inverted_fg,
                              background=self.palette.text_highlight_inverted_bg)
        tk_text.tag_configure(UiPalette.ColorNames.TEXT_HIGHLIGHT_INVERTED2,
                              foreground=self.palette.text_highlight_inverted2_fg,
                              background=self.palette.text_highlight_inverted2_bg)

    @classmethod
    def default_text_styles(cls, tk_text):
        default = TkUtils.get_default()
        if default:
            default.configure_text_styles(tk_text)

    @classmethod
    def get_default_palette(cls) -> UiPalette or None:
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

    @classmethod
    def cache_name(cls, image_name, modal=True):
        """
        Get the cache name for the image.
        NOTE: The cache name is the 'image_name' but prefixed '*' for modal resources - this prevents the cache confusing modal/non-modal requests.

        @param image_name: The name of the image to get.
        @param modal: If True then check if the UI is dark mode and use the dark version of the resource.
        @return: The cache name.
        """
        modal_prefix = "*" if modal else ""
        return modal_prefix + image_name

    @classmethod
    def image_from_cache(cls, image_name, modal=True):
        """
        Get the image from the cache if possible.
        NOTE: The cache name is the 'image_name' but prefixed '*' for modal resources - this prevents the cache confusing modal/non-modal requests.

        @param image_name: The name of the image to get.
        @param modal: If True then check if the UI is dark mode and use the dark version of the resource.
        @return: The image or None if not found.
        """
        result = None
        cache_name = TkUtils.cache_name(image_name, modal)

        # Check the cache first
        default = TkUtils.get_default()
        if default:
            result = default.image_cache.get(cache_name)
            if result is None:
                from ui.ui_components import get_image_resource_modal

                result = get_image_resource_modal(image_name, modal)
                if result:
                    default.image_cache[cache_name] = result
        else:
            print("Warning: TkUtils.default is not set, cannot get image from cache.")
        return result

    @classmethod
    def photoimage_from_cache(self, image_name, modal=True):
        """
        Get the PhotoImage from the cache if possible.
        NOTE: The cache name is the 'image_name' but prefixed '*' for modal resources - this prevents the cache confusing modal/non-modal requests.

        @param image_name: The name of the image to get.
        @param modal: If True then check if the UI is dark mode and use the dark version of the resource.
        @return: The PhotoImage or None if not found.
        """
        result = None
        cache_name = TkUtils.cache_name(image_name, modal)

        # Check the cache first
        default = TkUtils.get_default()
        if default:
            result = default.photoimage_cache.get(cache_name)
            if result is None:
                from ui.ui_components import get_photo_image_resource_modal

                # TODO: We *could* request via image cache and convert to PhotoImage here, so both caches are populated.
                result = get_photo_image_resource_modal(image_name, modal)
                if result:
                    default.photoimage_cache[cache_name] = result
        else:
            print("Warning: TkUtils.default is not set, cannot get PhotoImage from cache.")

        return result

    def __init__(self, tk_root):
        self.root = tk_root
        if not TkUtils.default:
            TkUtils.default = self  # Class member - service locator in the Swift style

        style = ttk.Style()
        self.style = style

        # Requires style defined above
        self.palette = UiPalette(self.is_dark_mode())
        pal = self.palette

        # 2 caches - one for PIL images, one for PhotoImages
        # PhotoImage is a Tkinter wrapper around a PIL image
        # PhotoImages need to be kept referenced or they get garbage collected and disappear from the UI
        self.image_cache = {}
        self.photoimage_cache = {}

        configure_styles(style, pal)
