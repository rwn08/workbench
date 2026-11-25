from PySide6.QtWidgets import QSpinBox


class IntSpinbox(QSpinBox):
    """
    A spinbox which only allows ints (QSpinBox already validates). Keeps the get_value() API.
    """

    def __init__(self, parent=None, *, from_=-2_147_483_648, to=2_147_483_647, **kwargs):
        super().__init__(parent)
        self.setRange(from_, to)

    def get_value(self) -> int:
        return self.value()
