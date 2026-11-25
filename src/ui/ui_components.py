import os
from enum import IntEnum
from pathlib import Path

from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QWidget, QSplitter, QGroupBox, QVBoxLayout, QApplication

from glassuisettings import GlassUiSettings
from ui.ui_utils import UiUtils


def _src_path():
    """
    NOTE: This is dependent on project structure - if folders are moved, this will need updating.
    @return: The full path of the <project>/src folder
    """
    source_path = Path(__file__).resolve()
    source_dir = source_path.parent
    return source_dir


def get_resource_folder_path():
    """
    NOTE: This is dependent on project structure - if folders are moved, this will need updating.
    @return: The full path of the <project>/res folder
    """
    return os.path.abspath(os.path.join(_src_path(), "../res"))


def get_resource_path(resource_file_name):
    """
    @return: The full path of a resource file in <project>/res folder
    """
    return os.path.join(get_resource_folder_path(), resource_file_name)


def get_pixmap_resource(resource_file_name) -> QPixmap | None:
    resource_path = get_resource_path(resource_file_name)
    if os.path.isfile(resource_path):
        return QPixmap(resource_path)
    print(f"Image resource NOT found: {resource_path}")
    return None


def get_pixmap_resource_modal(resource_file_name, modal=True) -> QPixmap | None:
    """
    Gets the image resource suitable for the ui light/dark mode.
    Requires the resource to be in the form <name>_dark.<ext> for the dark version.
    @param modal: If True then check if the UI is dark mode and use the dark version of the resource.
    @return: QPixmap or None
    """
    if modal:
        # See if we need the dark version of a resource (light ui -> dark resource)
        if not UiUtils.is_ui_dark_mode():
            dark_file_name = resource_file_name.replace(".", "_dark.")
            if os.path.isfile(get_resource_path(dark_file_name)):
                return get_pixmap_resource(dark_file_name)

    return get_pixmap_resource(resource_file_name)


class WbWindow(QWidget):
    """
    Workbench Window
    A (non-modal) top level window with an ID to allow the window to be found (single instance).
    """

    @staticmethod
    def find_window(root, tag_name):
        """
        Find any displayed window with the tag.
        @param root: unused (kept for API compatibility)
        @return: the window or None
        """
        for w in QApplication.topLevelWidgets():
            if getattr(w, "tag", None) == tag_name and w.isVisible():
                return w
        return None

    def __init__(self, root=None, *, settings=None, llama=None, win_id=None, **kwargs):
        super().__init__(root, Qt.WindowType.Window)
        self.root = root
        self.settings: GlassUiSettings | None = settings
        self.llama = llama
        self.tag = win_id  # Tag the window, so it can be identified later (ensure single instance)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)

    def title(self, text):
        self.setWindowTitle(text)

    def set_size(self, width, height):
        self.resize(width, height)

    def lift(self):
        self.show()
        self.raise_()
        self.activateWindow()

    def destroy(self):
        self.close()

    def on_close(self):
        """ Override to run clean-up on close. Return False to veto the close. """
        return True

    def closeEvent(self, event):
        if self.on_close() is False:
            event.ignore()
        else:
            event.accept()


class WbSplitter(QSplitter):
    """
    Workbench splitter - with a visible handle.
    """

    def __init__(self, orientation=Qt.Orientation.Horizontal, parent=None):
        super().__init__(orientation, parent)
        self.setHandleWidth(6)
        self.setChildrenCollapsible(False)

    def add(self, widget, weight=1):
        self.addWidget(widget)
        self.setStretchFactor(self.count() - 1, weight)


class WbCollapseFrame(QGroupBox):
    """
    A group box which can be collapsed by clicking the title check-box.
    Add content to self.content_layout.
    """

    def __init__(self, text="", expanded=True, parent=None):
        super().__init__(text, parent)
        self.setCheckable(True)
        self.setChecked(expanded)
        self.content = QWidget(self)
        self.content_layout = QVBoxLayout(self.content)
        outer = QVBoxLayout(self)
        outer.addWidget(self.content)
        self.toggled.connect(self.content.setVisible)
        self.content.setVisible(expanded)


class DialogResultCode(IntEnum):
    OK = 1
    CANCEL = 0
    YES = 2
    NO = 3
    ABORT = 4
    RETRY = 5
    IGNORE = 6
    YES_TO_ALL = 7
    NO_TO_ALL = 8
    SKIP = 9
    TRY_AGAIN = 10
    CONTINUE = 11
    CLOSED = 12


class DialogResult:

    def is_ok(self):
        return self.code == DialogResultCode.OK

    def is_cancel(self):
        return self.code == DialogResultCode.CANCEL

    def is_closed(self):
        return self.code == DialogResultCode.CLOSED

    def is_yes(self):
        return self.code == DialogResultCode.YES

    def is_no(self):
        return self.code == DialogResultCode.NO

    def is_abort(self):
        return self.code == DialogResultCode.ABORT

    def is_retry(self):
        return self.code == DialogResultCode.RETRY

    def is_ignore(self):
        return self.code == DialogResultCode.IGNORE

    def is_yes_to_all(self):
        return self.code == DialogResultCode.YES_TO_ALL

    def is_no_to_all(self):
        return self.code == DialogResultCode.NO_TO_ALL

    def is_skip(self):
        return self.code == DialogResultCode.SKIP

    def is_try_again(self):
        return self.code == DialogResultCode.TRY_AGAIN

    def is_continue(self):
        return self.code == DialogResultCode.CONTINUE

    def __init__(self, code: DialogResultCode = DialogResultCode.OK, value=None):
        self.code = code
        self.value = value
