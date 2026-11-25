"""
Utility functions for Qt widgets (name kept from the Tk era).
"""
from PySide6.QtWidgets import QLineEdit, QLabel, QAbstractButton, QPlainTextEdit, QTextEdit, QWidget, QComboBox


def tk_set_text(wgt, text: str | None):
    """
    Set the text of a variety of widget types.
    """
    if text is None:
        text = ""
    from ui.output_frame import OutputFrame
    if isinstance(wgt, OutputFrame):
        wgt.set_text(text)
    elif isinstance(wgt, QLineEdit):
        wgt.setText(text)
    elif isinstance(wgt, (QPlainTextEdit, QTextEdit)):
        wgt.setPlainText(text)
    elif isinstance(wgt, (QLabel, QAbstractButton)):
        wgt.setText(text)
    elif isinstance(wgt, QComboBox):
        wgt.setCurrentText(text)
    else:
        print("Not implemented for " + str(wgt))


set_text = tk_set_text


def set_enabled_state(widgets, enable: bool = True):
    if widgets is None:
        return
    if not isinstance(widgets, (list, tuple)):
        widgets = [widgets]
    for widget in widgets:
        widget.setEnabled(enable)
