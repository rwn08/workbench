"""
Tooltips - Qt provides these natively, this keeps the small Tooltip/ToolTipToggle API used by the app.
"""
from PySide6.QtCore import QEvent, QObject


class ToolTipToggle:
    """ Object to provide enabled/disabled toggle on a set of tooltips. """

    def __init__(self, enabled=True):
        self.enabled = enabled


class Tooltip(QObject):
    def __init__(self, widget, *, text='widget info', toggle: ToolTipToggle = None, **_ignored):
        super().__init__(widget)
        self.widget = widget
        self.text = text
        self.toggle = toggle
        widget.setToolTip(text)
        if toggle:
            widget.installEventFilter(self)

    def eventFilter(self, obj, event):
        # Swallow tooltip events when disabled via the toggle
        if event.type() == QEvent.Type.ToolTip and self.toggle and not self.toggle.enabled:
            return True
        return False
