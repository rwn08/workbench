from PySide6.QtCore import Signal
from PySide6.QtWidgets import QProgressBar


class WbProgressBar(QProgressBar):
    """
    A determinate progress bar (0-100) which also supports the dict-style `bar['value'] = x` API used by the
    worker threads. Setting the value is thread-safe (it is marshalled to the GUI thread via a queued signal).
    """
    _set_value = Signal(int)

    def __init__(self, parent=None, width=280):
        super().__init__(parent)
        self.setRange(0, 100)
        self.setValue(0)
        self.setFixedWidth(width)
        self._value = 0
        self._set_value.connect(self.setValue)

    def __setitem__(self, key, value):
        if key == "value":
            self._value = int(value)
            self._set_value.emit(int(value))
        else:
            raise KeyError(key)

    def __getitem__(self, key):
        if key == "value":
            return self._value
        raise KeyError(key)
