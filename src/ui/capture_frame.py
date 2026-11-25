import datetime
import os
import subprocess
import sys

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QGroupBox, QLineEdit,
                               QRadioButton, QButtonGroup, QMessageBox)

from .selection_state_enable_list import SelectionStateEnableList
from .style_utils import UiPalette, STYLE_WARNING_BUTTON, apply_style
from .file_folder_listbox import FileFolderListBox
from .path_widget import PathWidget
from .ui_utils import UiUtils


class CaptureFrame(QWidget):
    """
    The UI frame for screen grab
    """

    def on_capture_path_changed(self, path):
        """
        Handler for changes to capture screen path Entry field
        """
        self.on_path_changed(self.settings.SCREEN_CAPTURE_PATH, path, self.list_files)

    def on_path_changed(self, setting_name, path, output_list):
        """
        Generic handler for UI Entry input changed for a path
        """
        print("Changed: " + path)
        if len(path) == 0:
            return

        self.settings.set(setting_name, path)
        self.refresh_capture_files_list(path, output_list)

    def find_next_file_sequence_number(self, folder_path, name_prefix, ext):
        """
        4 digit sequence number that isn't already a filename
        screen_shot_0004.png
        """
        num = format(self.sequence_number, "04")
        full_name = name_prefix + num + ext
        test_path = os.path.join(folder_path, full_name)
        if os.path.exists(test_path):
            self.sequence_number += 1
            return self.find_next_file_sequence_number(folder_path, name_prefix, ext)
        else:
            return full_name

    def generate_image_name(self, folder):
        """
        Create a file name appropriate to the selected naming convention
        """
        image_name = self.name_prefix.text()

        post = self.capture_postfix.checkedId()

        if post == 4:
            return self.find_next_file_sequence_number(folder, image_name, ".png")
        elif post == 2:
            image_name += datetime.datetime.now().strftime("%Y%m%d_%H-%M-%S")
        elif post == 3:
            image_name += datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d_%H-%M-%S")

        image_name += ".png"

        return image_name

    def click_capture_screen(self):
        """
        Capture the screenshot
        """
        path = self.image_capture_folder.get_folder().replace('\n', '')
        os.makedirs(path, exist_ok=True)

        image_name = self.generate_image_name(path)
        print("Image name: " + path + " > " + image_name)

        result = self.llama.capture_screenshot(path, image_name)
        if result.is_success():
            file_path = result.get_text()
            if file_path:
                self.click_refresh_screen_captures(image_name)
        else:
            QMessageBox.warning(self, "Error", "Failed to capture screen.\n\n" + result.get_error_text())

    def click_capture_live(self):
        """
        Capture the screenshot
        https://developer.android.com/tools/adb#screencap
        """
        path = self.image_capture_folder.get_folder().replace('\n', '')
        os.makedirs(path, exist_ok=True)

        image_name = self.generate_image_name(path)
        print("Image name: " + path + " > " + image_name)
        result = self.llama.ensure_adb_connected()
        if result.is_success():
            result = self.llama.capture_live(path, image_name)
            if result.is_success():
                file_path = result.get_text()
                if file_path:
                    self.click_refresh_screen_captures(image_name)
            else:
                QMessageBox.warning(self, "Error", "Failed to capture live screen.\n\n" + result.get_error_text())
        else:
            QMessageBox.warning(self, "Error",
                                   "Failed to capture live screen. Adb could not connect.\n\n" + result.get_error_text())

    def click_delete_selected(self):
        selection = self.list_files.get_selected()
        dir_path = self.image_capture_folder.get_folder().replace('\n', '')
        output_list = self.list_files

        if selection:
            for name in selection:
                file_path = os.path.join(dir_path, name)
                if os.path.exists(file_path):
                    os.remove(file_path)
            self.click_refresh_screen_captures()
            output_list.select_clear()
            self.selection_changed()

    def refresh_capture_files_list(self, path, output_list):
        """
        Clear and rebuild the list of files
        """
        self.list_files.set_path(path, force_refresh=True)

    def list_files_on_folder_changed(self, path):
        """
        Handler for changes to the folder path in the listbox
        """
        self.image_capture_folder.set_folder(path)

    def click_open_folder(self):
        """
        Open folder button to start Explorer/Finder in the logs folder.

        Some documentation here, but startfile is Windows only.
        https://docs.python.org/3.6/library/os.html#os.startfile
        os.startfile(path, None)  # Ouch Windows ONLY!
        """
        path = self.image_capture_folder.get_folder()
        if sys.platform.startswith("win"):
            os.startfile(path)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])

    def click_refresh_screen_captures(self, select_item=None):
        """
        Refreshes the list of captures, ensuring the selected item remains selected
        """
        path = self.image_capture_folder.get_folder()
        output_list = self.list_files
        self.refresh_capture_files_list(path, output_list)
        if select_item:
            i = output_list.index_of_text(select_item)
            if i > -1:
                output_list.select_clear()
                output_list.select_set(i)
                self.selection_changed()

    def show_image(self):
        """ (Re)draw the selected image scaled to fit the preview, keeping aspect ratio. """
        if self.pixmap is None or self.pixmap.isNull():
            self.image_label.clear()
            return
        size = self.image_label.size()
        self.image_label.setPixmap(self.pixmap.scaled(size, Qt.AspectRatioMode.KeepAspectRatio,
                                                      Qt.TransformationMode.SmoothTransformation))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.show_image()

    def selection_changed(self):
        selection = self.list_files.get_selected()
        self.pixmap = None
        if len(selection) == 1:
            file_path = selection[0]
            if os.path.isfile(file_path):
                self.pixmap = QPixmap(file_path)
        self.show_image()
        self.button_enable_list.auto_update_states()

    def __init__(self, parent, llama, settings):
        super().__init__(parent)
        self.llama = llama
        self.settings = settings
        self.pixmap = None

        self.sequence_number = 0
        capture_path = settings.get(settings.SCREEN_CAPTURE_PATH, default="")
        pal: UiPalette = UiUtils.get_default_palette()

        main = QHBoxLayout(self)
        left = QVBoxLayout()
        main.addLayout(left, 0)

        self.image_capture_folder = PathWidget(text="Save capture path:", path=capture_path,
                                               on_changed=self.on_capture_path_changed)
        left.addWidget(self.image_capture_folder)

        self.list_files = FileFolderListBox(folder_color="gray")
        self.list_files.setMinimumWidth(420)
        self.list_files.itemSelectionChanged.connect(self.selection_changed)
        self.list_files.set_on_folder_changed(self.list_files_on_folder_changed)
        left.addWidget(self.list_files, 1)

        row = QHBoxLayout()
        bt_delete = QPushButton("Delete")
        apply_style(bt_delete, STYLE_WARNING_BUTTON)
        bt_delete.clicked.connect(self.click_delete_selected)
        row.addWidget(bt_delete)
        row.addStretch(1)
        button_refresh = QPushButton("Refresh")
        button_refresh.clicked.connect(lambda: self.click_refresh_screen_captures())
        row.addWidget(button_refresh)
        row.addStretch(1)
        open_folder = QPushButton("Open folder...")
        open_folder.clicked.connect(self.click_open_folder)
        row.addWidget(open_folder)
        left.addLayout(row)

        frm_autoname = QGroupBox("Capture Filename")
        auto_layout = QVBoxLayout(frm_autoname)
        row = QHBoxLayout()
        row.addWidget(QLabel("Prefix"))
        self.name_prefix = QLineEdit("screenshot_")
        row.addWidget(self.name_prefix, 1)
        auto_layout.addLayout(row)

        frm_postfix = QGroupBox("Postfix")
        post_layout = QVBoxLayout(frm_postfix)
        self.capture_postfix = QButtonGroup(self)
        for text, ident in (("None", 1), ("Local time", 2), ("GMT/UTC 'log' time", 3), ("Sequence", 4)):
            rd = QRadioButton(text)
            self.capture_postfix.addButton(rd, ident)
            if ident == 2:
                post_layout.addWidget(QLabel("Date Time YYYYMMDD_hh-mm-ss"))
                rd.setChecked(True)
            post_layout.addWidget(rd)
        auto_layout.addWidget(frm_postfix)
        left.addWidget(frm_autoname)

        row = QHBoxLayout()
        row.addStretch(1)
        button_capture_cherry = QPushButton("Capture Live")
        button_capture_cherry.setToolTip(
            "Captures the Live device screen. This is implemented via ADB as such it works regardless of Casting "
            "or whether Glass is watching HDMI input.")
        button_capture_cherry.clicked.connect(self.click_capture_live)
        row.addWidget(button_capture_cherry)
        button_capture_screen = QPushButton("Capture Screen")
        button_capture_screen.setDefault(True)
        button_capture_screen.clicked.connect(self.click_capture_screen)
        row.addWidget(button_capture_screen)
        left.addLayout(row)

        right = QVBoxLayout()
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setMinimumSize(300, 200)
        right.addWidget(self.image_label, 1)
        lb_status = QLabel("NOTE: Captures do NOT include Sky Live or video sources (only OSD)")
        lb_status.setStyleSheet(f"color: {pal.label_highlight};")
        right.addWidget(lb_status)
        main.addLayout(right, 1)

        self.button_enable_list = SelectionStateEnableList(self.list_files)
        self.button_enable_list.add(bt_delete, ">0")
        self.button_enable_list.auto_update_states()

    def showEvent(self, event):
        super().showEvent(event)
        # Lazily update only when the tab is shown.
        capture_path = self.settings.get(self.settings.SCREEN_CAPTURE_PATH, default="")
        self.on_capture_path_changed(capture_path)
