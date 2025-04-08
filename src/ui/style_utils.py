"""
Utility functions for TKInter styles
"""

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


class Palette:
    """
    Ui Palette with default colors for light/dark UI modes.

    For colour examples (well chosen and not too saturated), try:
    https://www.w3schools.com/colors/colors_metro.asp
    """
    # This is a text style name
    COLOR_TEXT_HIGHLIGHT = "highlight"
    COLOR_TEXT_LOWLIGHT = "lowlight"
    COLOR_TEXT_ACCENT1 = "accent1"

    def __init__(self, is_dark_mode):
        # Default for light mode
        self.control_text = "#222"
        self.disabled_control_text = "#bbb"
        self.warning_text = "#C22"
        self.text_highlight = "red"  # Highlight in text box
        self.text_lowlight = "#888"  # Lowlight in text box
        self.text_accent1 = "#2d89ef"  # Accent1 in text box
        self.label_highlight = "darkorange"  # Highlight for forms text (labels)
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

        self.text_colors = {
            "text": self.control_text,
            "disabled": self.disabled_control_text,
            "warning": self.warning_text,
            "highlight": self.text_highlight,
            "lowlight": self.text_lowlight,
            "accent1": self.text_accent1,
            "label_highlight": self.label_highlight,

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
