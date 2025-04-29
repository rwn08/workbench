"""
Utility functions for TKInter styles
"""
from enum import StrEnum

STYLE_WARNING_BUTTON = "Warning.TButton"
STYLE_TOGGLE_BUTTON = "Toggle.TButton"
STYLE_DEBUG_FRAME = "Debug.TFrame"
STYLE_INFO_FRAME = "Info.TFrame"

STYLE_CHECK_PASS = "Check.Pass.TCheckbutton"
STYLE_CHECK_FAIL = "Check.Fail.TCheckbutton"


def set_buttons_enable(buttons, enable: bool = True):
    """
    Set the enabled state of a list of buttons.

    @param buttons: Button OR list of buttons
    @param enable: False==Disable(grey-out)
    """
    state = "disabled"
    if enable:
        state = "normal"

    if type(buttons) is not list:
        buttons = [buttons]

    for b in buttons:
        b['state'] = state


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
            self.text_lowlight = "#888"  # Lowlight in text box
            self.text_accent1 = "#2d89ef"  # Accent1 in text box
            self.label_highlight = "orange"

            self.text_highlight_inverted_fg = "#222"  # Inverted text highlight foreground
            self.text_highlight_inverted_bg = self.text_highlight
            self.text_highlight_inverted2_fg = "#222"  # Inverted text highlight (secondary non-focused) foreground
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
        @param text:
        @return: Tkinter color string
        """
        result = self.text_colors.get(text)
        if not result:
            result = self.control_text
        return result


def configure_styles(style, palette):
    """
    Provides a standard set of styles to a tkInter style.
    @param style:
    @param palette:
    """
    style.configure(STYLE_WARNING_BUTTON, foreground=palette.warning_text)
    style.configure(STYLE_TOGGLE_BUTTON,
                    foreground=palette.control_text)  # This is the 'normal' state (which isn't in the map), "#ddd" dark mode
    style.configure(STYLE_DEBUG_FRAME, background="red", foreground="blue", bordercolor="green")
    style.configure("STYLE_INFO_FRAME", background="red", foreground="blue", bordercolor="green")

    style.configure(STYLE_CHECK_PASS, foreground=palette.checkbox_pass)
    style.configure(STYLE_CHECK_FAIL, foreground=palette.checkbox_fail)

    # Button colors - don't play well with Mac, button backgrounds doesn't work although foreground does.

    # We could define the style here, but the default 'aqua' looks native on Mac.
    # https://stackoverflow.com/questions/23750141/tkinter-ttk-widgets-ignoring-background-color
    # style.theme_use('aqua')  # 'aqua' is Mac, 'default' or 'classic'
    # style.theme_use('clam')  # 'aqua' is Mac, 'default' or 'classic'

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
        STYLE_TOGGLE_BUTTON, foreground=[("active", palette.control_text), ("disabled", palette.disabled_control_text)]
    )
    style.map(
        STYLE_WARNING_BUTTON, foreground=[("active", palette.warning_text), ("disabled", palette.disabled_control_text)]
    )
    style.map(
        STYLE_CHECK_PASS, foreground=[("active", palette.checkbox_pass), ("disabled", palette.disabled_control_text)]
    )
    style.map(
        STYLE_CHECK_FAIL, foreground=[("active", palette.checkbox_fail), ("disabled", palette.disabled_control_text)]
    )
