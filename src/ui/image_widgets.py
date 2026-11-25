from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QPixmap, QIcon
from PySide6.QtWidgets import QLabel, QPushButton


class ImageLabel(QLabel):
    """
    A label that can be clicked and has an image (with an alternate image when disabled).
    """
    clicked = Signal()

    def __init__(self, parent=None, image: QPixmap | None = None, *, image_active: QPixmap | None = None,
                 image_disabled: QPixmap | None = None, command=None):
        super().__init__(parent)
        self.image_active = image_active or image
        self.image_disabled = image_disabled
        self.command = command
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._refresh()

    def _refresh(self):
        img = self.image_active if self.isEnabled() or not self.image_disabled else self.image_disabled
        if img:
            self.setPixmap(img)

    def set_command(self, command):
        self.command = command

    def setEnabled(self, enabled: bool):
        super().setEnabled(enabled)
        self._refresh()

    def changeEvent(self, event):
        super().changeEvent(event)
        self._refresh()

    def mouseReleaseEvent(self, event):
        if self.isEnabled() and event.button() == Qt.MouseButton.LeftButton and self.rect().contains(event.pos()):
            self.clicked.emit()
            if self.command:
                self.command()
        super().mouseReleaseEvent(event)


class ImageButton(QPushButton):
    """
    A button that has state images (active/disabled).
    """

    def __init__(self, parent=None, text: str = "", *, image_active: QPixmap | None = None,
                 image_disabled: QPixmap | None = None, command=None, checkable=False):
        super().__init__(text, parent)
        self.image_active = image_active
        self.image_disabled = image_disabled
        self.setCheckable(checkable)
        if command:
            self.clicked.connect(command)
        self._refresh()

    def _refresh(self):
        icon = QIcon()
        if self.image_active:
            icon.addPixmap(self.image_active, QIcon.Mode.Normal)
        if self.image_disabled:
            icon.addPixmap(self.image_disabled, QIcon.Mode.Disabled)
        self.setIcon(icon)
