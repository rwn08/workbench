from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel, QLineEdit, QPushButton, QFileDialog


class PathWidget(QWidget):
    """
    A widget comprising:
        A folder prompt
        A text entry field
        A "..." button linking to a folder select dialog
        e.g.
            Select log folder: [   type here    ]  [...]
    An on_changed fn is triggered when either:
        Folder select dialog is closed
        Text is changed and user hits <Return>
        Text is changed and an idle period (default 2sec) expires
    """

    def check_for_update(self):
        """
        We should only send an update if the path has changed.
        """
        self.idle_timer.stop()
        if self.on_changed is not None:
            path = self.text_path.text()
            if path != self.last_updated_path:
                self.last_updated_path = path
                self.on_changed(path)

    def click_select_dir(self):
        folder_selected = QFileDialog.getExistingDirectory(self, "Select folder", self.text_path.text())
        if not folder_selected:  # Cancel
            return
        self.text_path.setText(folder_selected)
        self.check_for_update()

    def click_select_file(self):
        file_selected, _ = QFileDialog.getOpenFileName(self, "Select file", self.text_path.text())
        if not file_selected:  # Cancel
            return
        self.text_path.setText(file_selected)
        self.check_for_update()

    def on_text_changed(self, _text=None):
        """
        Fired every time the text is edited - (re)starts the idle auto-update timer
        """
        if self.idle_refresh_ms_timer:
            self.idle_timer.start(self.idle_refresh_ms_timer)

    def get_folder(self):
        """ Gets the selected text (path). The path does NOT have to exist. Kept for compatibility, see get_path. """
        return self.get_path()

    def set_folder(self, path):
        self.set_path(path)

    def get_path(self):
        return self.text_path.text()

    def set_path(self, path, force_refresh=False):
        """
        Sets the selected text (path). The path does NOT have to exist at this point.
        """
        # Avoid potentially cyclic calls if the path is the same and we have an on_changed callback.
        if not force_refresh and path == self.text_path.text():
            return
        self.text_path.setText(path)

    def __init__(self, parent=None, text="", path="", on_changed=None, select_file=False):
        super().__init__(parent)
        if not isinstance(path, str):
            path = ""
        self.on_changed = on_changed
        self.last_updated_path = None  # The last path we've sent an update for
        self.idle_refresh_ms_timer = 2000  # Auto refresh after manual typing after 'idle' ms. None == disable.
        self.idle_timer = QTimer(self)
        self.idle_timer.setSingleShot(True)
        self.idle_timer.timeout.connect(self.check_for_update)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(QLabel(text))
        self.text_path = QLineEdit(path)
        layout.addWidget(self.text_path, 1)
        self.text_path.returnPressed.connect(self.check_for_update)
        self.text_path.textChanged.connect(self.on_text_changed)

        button_dir = QPushButton("...")
        button_dir.setFixedWidth(32)
        button_dir.clicked.connect(self.click_select_file if select_file else self.click_select_dir)
        layout.addWidget(button_dir)

        # If a path is set, we should trigger an update, BUT don't do it synchronously as the caller may not have
        # finished creating the UI.
        QTimer.singleShot(20, self.check_for_update)
