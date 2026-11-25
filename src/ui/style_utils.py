"""
Utility functions for Qt styles
"""
from enum import StrEnum

# Style names (applied via apply_style())
STYLE_WARNING_BUTTON = "warning"
STYLE_TOGGLE_BUTTON = "toggle"
STYLE_CHECK_PASS = "check_pass"
STYLE_CHECK_FAIL = "check_fail"


def set_buttons_enable(buttons, enable: bool = True):
    """
    Set the enabled state of a list of buttons.

    @param buttons: Button OR list of buttons
    @param enable: False==Disable(grey-out)
    """
    if not isinstance(buttons, (list, tuple)):
        buttons = [buttons]
    for b in buttons:
        b.setEnabled(enable)


def apply_style(widget, style: str | None):
    """
    Apply one of the STYLE_* names to a widget (button/checkbox).
    """
    from ui.ui_utils import UiUtils
    pal = UiUtils.get_default_palette()
    if not pal or not style:
        return
    color = {
        STYLE_WARNING_BUTTON: pal.warning_text,
        STYLE_TOGGLE_BUTTON: pal.control_text,
        STYLE_CHECK_PASS: pal.checkbox_pass,
        STYLE_CHECK_FAIL: pal.checkbox_fail,
    }.get(style)
    if color:
        cls = type(widget).__mro__
        base = "QPushButton"
        for c in cls:
            if c.__name__ in ("QCheckBox", "QPushButton", "QLabel", "QToolButton"):
                base = c.__name__
                break
        widget.setStyleSheet(f"{base} {{ color: {color}; }} {base}:disabled {{ color: {pal.disabled_control_text}; }}")


class UiPalette:
    """
    Ui UiPalette with default colors for light/dark UI modes.

    For colour examples (well chosen and not too saturated), try:
    https://www.w3schools.com/colors/colors_metro.asp
    """

    class ColorNames(StrEnum):
        """
        Enum for color names used in the palette.
        """
        TEXT = "text"
        DISABLED = "disabled"
        WARNING = "warning"
        HIGHLIGHT = "highlight"
        LOWLIGHT = "lowlight"
        ACCENT1 = "accent1"
        LABEL_HIGHLIGHT = "label_highlight"
        TEXT_HIGHLIGHT_INVERTED = "text_highlight_inverted"
        TEXT_HIGHLIGHT_INVERTED2 = "text_highlight_inverted2"
        TEXT_HIGHLIGHT_INVERTED_BG = "text_highlight_inverted_bg"
        TEXT_HIGHLIGHT_INVERTED2_BG = "text_highlight_inverted2_bg"

    def __init__(self, is_dark_mode):
        # Default for light mode
        self.control_text = "#222"
        self.disabled_control_text = "#bbb"
        self.warning_text = "#C22"
        self.text_highlight = "red"  # Highlight in text box
        self.text_lowlight = "#888"  # Lowlight in text box
        self.text_accent1 = "#2d89ef"  # Accent1 in text box
        self.label_highlight = "darkorange"  # Highlight for forms text (labels)

        self.text_highlight_inverted_fg = "#222"  # Inverted text highlight (focused) foreground
        self.text_highlight_inverted_bg = self.text_highlight
        self.text_highlight_inverted2_fg = "#222"  # Inverted text highlight (secondary non-focused) foreground
        self.text_highlight_inverted2_bg = "#ff9980"

        self.checkbox_pass = "#7bbb44"  # Green
        self.checkbox_fail = "red"

        if is_dark_mode:
            self.control_text = "#eee"
            self.disabled_control_text = "#888"
            self.warning_text = "#E62"
            self.text_highlight = "yellow"
            self.text_lowlight = "#888"
            self.text_accent1 = "#2d89ef"
            self.label_highlight = "orange"

            self.text_highlight_inverted_fg = "#222"
            self.text_highlight_inverted_bg = self.text_highlight
            self.text_highlight_inverted2_fg = "#222"
            self.text_highlight_inverted2_bg = "#ff9900"

        self.inverted_text_highlight_bg = self.text_highlight
        self.inverted_text_highlight_fg = self.control_text

        self.text_colors = {
            UiPalette.ColorNames.TEXT: self.control_text,
            UiPalette.ColorNames.DISABLED: self.disabled_control_text,
            UiPalette.ColorNames.WARNING: self.warning_text,
            UiPalette.ColorNames.HIGHLIGHT: self.text_highlight,
            UiPalette.ColorNames.LOWLIGHT: self.text_lowlight,
            UiPalette.ColorNames.ACCENT1: self.text_accent1,
            UiPalette.ColorNames.LABEL_HIGHLIGHT: self.label_highlight,
            UiPalette.ColorNames.TEXT_HIGHLIGHT_INVERTED: self.text_highlight_inverted_fg,
            UiPalette.ColorNames.TEXT_HIGHLIGHT_INVERTED_BG: self.text_highlight_inverted_bg,
            UiPalette.ColorNames.TEXT_HIGHLIGHT_INVERTED2: self.text_highlight_inverted2_fg,
            UiPalette.ColorNames.TEXT_HIGHLIGHT_INVERTED2_BG: self.text_highlight_inverted2_bg
        }

    def ui_text_to_color(self, text):
        """
        Converts a text style name to a color. See text_colors dict for mapping.
        @return: color string usable by Qt (QColor(str))
        """
        result = self.text_colors.get(text)
        if not result:
            result = self.control_text
        return result
