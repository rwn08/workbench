from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel, QComboBox, QPushButton

from ui.style_utils import apply_style, STYLE_TOGGLE_BUTTON


class ChoiceButton(QWidget):
    """
    Functionally like a split button, but not so pretty.
    Typically you would provide a dict of text/choices mapping to their callback functions.
    You CAN opt for (global) on_changed/clicked handlers, you will then have to get the value.
    """

    def __init__(self, parent=None, *, prompt: str, entries: dict, default_value: str = "--select--",
                 button_prompt: str, button_style: str = STYLE_TOGGLE_BUTTON, on_changed=None, on_clicked=None):
        super().__init__(parent)

        self.on_changed = on_changed
        self.on_clicked = on_clicked
        self.default_text = default_value
        self.entries = entries

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(QLabel(prompt))
        self.combo = QComboBox()
        self.combo.addItem(self.default_text)
        self.combo.addItems(list(entries.keys()))
        layout.addWidget(self.combo, 1)
        self.button = QPushButton(button_prompt)
        apply_style(self.button, button_style)
        self.button.clicked.connect(self.on_clicked_handler)
        layout.addWidget(self.button)

        self.button.setEnabled(False)
        self.combo.currentTextChanged.connect(self.on_changed_handler)

    @property
    def value(self):
        return self.combo.currentText()

    def on_changed_handler(self, val):
        self.button.setEnabled(bool(val) and val != self.default_text)
        if self.on_changed:
            self.on_changed()

    def on_clicked_handler(self):
        """
        Calls the function associated with the text/dict entry.
        If the function returns True the message is consumed.
        If NOT then the (global) on_clicked handler will be called.
        """
        val = self.combo.currentText()
        consumed = False
        if val:
            entry_funct = self.entries.get(val)
            if entry_funct:
                consumed = entry_funct()
        if not consumed and self.on_clicked:
            self.on_clicked()
