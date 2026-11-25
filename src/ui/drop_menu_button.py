from PySide6.QtWidgets import QPushButton, QMenu


class DropMenuButton(QPushButton):
    """
    A button which opens a drop-down menu. The menu is re-populated each time it's opened via pre_open_command.
    """

    def __init__(self, parent=None, *, text: str | None = None, pre_open_command=None, direction="D"):
        if not text:
            text = "▲" if direction == "U" else "▼"
        super().__init__(text, parent)
        self.on_pre_open = pre_open_command
        self.direction = direction
        self.setFixedWidth(max(28, self.fontMetrics().horizontalAdvance(text) + 18))

        self.menu = QMenu(self)
        self.clicked.connect(self.do_popup)

    def do_popup(self):
        if self.on_pre_open:
            self.on_pre_open(self)
        if self.direction == "U":
            pos = self.mapToGlobal(self.rect().topLeft())
            pos.setY(pos.y() - self.menu.sizeHint().height())
        else:
            pos = self.mapToGlobal(self.rect().bottomLeft())
        self.menu.popup(pos)

    def get_menu(self) -> QMenu:
        return self.menu
