"""
Service locator for the QApplication and shared UI utilities (palette, clipboard, image resources).
"""
from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication, QPixmap, QIcon
from PySide6.QtWidgets import QApplication

from ui.style_utils import UiPalette


class UiUtils:
    """
    Service locator for the QApplication and utility functions.

    Create an instance of UiUtils when you start the app, providing the QApplication and you're set.
    The get_default() method will return the first instance created (service locator).
    """
    default: "UiUtils | None" = None

    @classmethod
    def get_default(cls) -> "UiUtils | None":
        return UiUtils.default

    @classmethod
    def get_app(cls) -> QApplication | None:
        if UiUtils.default:
            return UiUtils.default.app
        return QApplication.instance()

    @classmethod
    def copy_to_clipboard(cls, text):
        app = QGuiApplication.instance()
        if app:
            app.clipboard().setText(text)

    @classmethod
    def paste_from_clipboard(cls) -> str:
        app = QGuiApplication.instance()
        if app:
            return app.clipboard().text() or ""
        return ""

    @classmethod
    def open_folder(cls, path):
        """ Open the folder in Explorer/Finder/file manager """
        import os
        import subprocess
        import sys
        if sys.platform.startswith("win"):
            os.startfile(path)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])

    @classmethod
    def detect_dark_mode(cls) -> bool:
        app = QGuiApplication.instance()
        if not app:
            return False
        try:
            return app.styleHints().colorScheme() == Qt.ColorScheme.Dark
        except AttributeError:
            # Qt < 6.5 - fall back to the window colour luminance
            from color_utils import is_color_dark
            c = app.palette().window().color()
            return is_color_dark(c.red(), c.green(), c.blue())

    def is_dark_mode(self) -> bool:
        return self.detect_dark_mode()

    @classmethod
    def is_ui_dark_mode(cls) -> bool:
        return UiUtils.detect_dark_mode()

    @classmethod
    def get_default_palette(cls) -> UiPalette | None:
        default = UiUtils.get_default()
        if default:
            return default.palette
        return None

    @classmethod
    def default_palette_text_to_color(cls, text):
        result = "blue"
        pal = UiUtils.get_default_palette()
        if pal:
            result = pal.ui_text_to_color(text)
        return result

    @classmethod
    def default_text_styles(cls, text_widget):
        """
        Configure the standard highlight/lowlight/accent tags on a WbScrolledText.
        """
        pal = UiUtils.get_default_palette()
        if not pal:
            return
        C = UiPalette.ColorNames
        text_widget.tag_configure(C.HIGHLIGHT, foreground=pal.text_highlight)
        text_widget.tag_configure(C.LOWLIGHT, foreground=pal.text_lowlight)
        text_widget.tag_configure(C.ACCENT1, foreground=pal.text_accent1)
        text_widget.tag_configure(C.TEXT_HIGHLIGHT_INVERTED, foreground=pal.text_highlight_inverted_fg,
                                  background=pal.text_highlight_inverted_bg)
        text_widget.tag_configure(C.TEXT_HIGHLIGHT_INVERTED2, foreground=pal.text_highlight_inverted2_fg,
                                  background=pal.text_highlight_inverted2_bg)

    @classmethod
    def pixmap_from_cache(cls, image_name, modal=True) -> QPixmap | None:
        """
        Get the pixmap from the cache if possible. Modal resources use the '_dark' variant in a light UI
        (see ui_components.get_pixmap_resource_modal).
        """
        default = UiUtils.get_default()
        cache_name = ("*" if modal else "") + image_name
        if not default:
            print("Warning: UiUtils.default is not set, cannot get image from cache.")
            return None
        result = default.pixmap_cache.get(cache_name)
        if result is None:
            from ui.ui_components import get_pixmap_resource_modal
            result = get_pixmap_resource_modal(image_name, modal)
            if result:
                default.pixmap_cache[cache_name] = result
        return result

    @classmethod
    def icon_from_cache(cls, image_name, modal=True) -> QIcon | None:
        pm = cls.pixmap_from_cache(image_name, modal)
        return QIcon(pm) if pm else None

    def __init__(self, app: QApplication):
        self.app = app
        if not UiUtils.default:
            UiUtils.default = self
        self.palette = UiPalette(self.is_dark_mode())
        self.pixmap_cache = {}
