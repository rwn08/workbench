"""
Utility functions for TKInter styles
"""


def set_buttons_enable(buttons, enable: bool = True):
    """
    Set the enabled state of a list of buttons.

    @param buttons: List of buttons
    @param enable: False==Disable(grey-out)
    """
    state = "disabled"
    if enable:
        state = "normal"
    for b in buttons:
        b['state'] = state
