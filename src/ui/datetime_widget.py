from datetime import datetime

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel, QLineEdit


class DateTimeWidget(QWidget):
    """
    A widget comprising:
        A prompt, a text entry field and a "✓/⨯" validated feedback label
    An on_changed fn is triggered when either:
        Text is changed and user hits <Return>
        Text is changed and an idle period (default 2sec) expires
    """

    def check_for_update(self):
        """
        We should only send an update if the value has changed.
        """
        self.idle_timer.stop()
        if self.on_changed is not None:
            value = self.text_entry.text()
            if value != self.last_updated_value:
                self.last_updated_value = value
                self.on_changed(value)

    def on_text_changed(self, _text=None):
        # Has side-effect of updating validation tick/cross
        self.get_datetime()
        if self.idle_refresh_ms_timer:
            self.idle_timer.start(self.idle_refresh_ms_timer)

    def get_datetime(self, update_valid=True):
        """
        Gets the selected text's datetime representation. OR None if invalid.
        Has side-effect of updating the "valid" check/cross.
        """
        result: datetime | None = None
        valid_indicator = "✓"
        try:
            result = datetime.fromisoformat(self.text_entry.text())
        except ValueError:
            valid_indicator = "⨯"
        if update_valid:
            self.label_valid.setText(valid_indicator)
        return result

    def set_text(self, text):
        self.text_entry.setText(text)

    def set_datetime(self, time):
        self.set_text(str(time) if time is not None else "")

    def __init__(self, parent=None, prompt_text="", time_text="", on_changed=None):
        super().__init__(parent)
        if time_text is None:
            time_text = ""
        self.on_changed = on_changed
        self.last_updated_value = None
        self.idle_refresh_ms_timer = 2000  # Auto refresh after manual typing after 'idle' ms. None == disable.
        self.idle_timer = QTimer(self)
        self.idle_timer.setSingleShot(True)
        self.idle_timer.timeout.connect(self.check_for_update)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(QLabel(prompt_text))
        self.text_entry = QLineEdit(time_text)
        self.text_entry.setMinimumWidth(220)
        self.text_entry.textChanged.connect(self.on_text_changed)
        self.text_entry.returnPressed.connect(self.check_for_update)
        layout.addWidget(self.text_entry, 1)
        self.label_valid = QLabel("-")
        self.label_valid.setMinimumWidth(20)
        layout.addWidget(self.label_valid)
