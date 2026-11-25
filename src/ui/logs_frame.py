import os
import os.path
import subprocess
import sys

from PySide6.QtCore import QCoreApplication
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QPushButton, QGroupBox, QLabel,
                               QLineEdit, QMessageBox)

from archive_utils import make_tarfile_simple
from file_utils import delete_folder_contents
from .path_widget import PathWidget
from .style_utils import STYLE_WARNING_BUTTON, apply_style
from .wbscrolledtext import WbScrolledText


class LogsFrame(QWidget):
    """
    The Manage Logs tab
    """

    def update_output(self, text):
        self.text_output.set_text(text)

    def async_line_update(self, line):
        """
        This is the callback fn for the log download (blocking) functions as debug lines appear from STDOUT we echo
        them. We pump the event loop so the UI stays live.
        """
        print(line.replace('\n', ''))
        self.text_output.append_text(line)
        self.text_output.see_end()
        QCoreApplication.processEvents()

    def click_glass_delete(self):
        self.llama.logs_delete()

    def click_glass_list(self):
        result = self.llama.logs_list()
        self.update_output(result.get_text())

    def folder_empty_or_overwrite_check(self, path):
        """
        Ensure that the folder:
        1. Exists
        2. Is empty or that the user has opted to overwrite it.

        @return True if the download should continue. False = stop
        """
        if not path:
            QMessageBox.critical(self, "Logs path empty", "Logs path is empty. Enter a path to enable log downloads.")
            return False

        if os.path.exists(path):
            # Warn if not empty
            if os.listdir(path):
                answer = QMessageBox.question(self, "Folder not empty",
                                              "Folder not empty. Do you want to replace the contents?")
                if answer == QMessageBox.StandardButton.Yes:
                    delete_folder_contents(path)
                else:
                    return False
        else:
            # Create (recursively if needed)
            os.makedirs(path)

        return True

    def click_glass_download(self):
        """
        Download Llama logs
        """
        dir_path = self.text_path.get_folder()
        path = os.path.join(dir_path, self.glass_frame.get_folder_name())

        if self.folder_empty_or_overwrite_check(path):
            result = self.llama.logs_copy(local_target=path, line_handler=self.async_line_update)
            self.update_output(result.get_text())

    def click_live_delete(self):
        self.llama.cherry_logs_delete()

    def click_live_list(self):
        result = self.llama.cherry_logs_list()
        self.update_output(result.get_text())

    def click_live_download(self):
        """
        Download Cherry logs
        """
        dir_path = self.text_path.get_folder()
        path = os.path.join(dir_path, self.live_frame.get_folder_name())

        if self.folder_empty_or_overwrite_check(path):
            result = self.llama.cherry_logs_copy(local_target=path, line_handler=self.async_line_update)
            self.update_output(result.get_text())

    def click_download_all_logs(self):
        """
        Download both Cherry and Llama logs

        We can't fail fast on these calls - they are independent, so shouldn't ignore live upon glass failure
        """
        self.click_glass_download()
        self.click_live_download()

    def on_logs_path_changed(self, path):
        if not path:
            return
        self.settings.set(self.settings.LOGS_PATH, path)

    def click_glass_restart(self):
        result = self.llama.restart()
        self.update_output("Restarting Glass... ")
        self.async_line_update(str(result.get_friendly_result()))

    def click_live_restart(self):
        result = self.llama.cherry_restart()
        self.update_output("Restarting Cherry... ")
        self.async_line_update(str(result.get_friendly_result()))

    def _zip(self, frame, prefix):
        # FIXME: Implement MAC address and log start time
        dir_root_path = self.text_path.get_folder()
        folder_full_path = os.path.join(dir_root_path, frame.get_folder_name())
        tgz_file = prefix + ".tgz"
        tgz_full_path = os.path.join(dir_root_path, tgz_file)
        self.update_output("Writing: " + tgz_file + "\n")
        result = make_tarfile_simple(tgz_full_path, folder_full_path)
        self.async_line_update(result)

    def click_glass_zip(self):
        self._zip(self.glass_frame, "llama_")

    def click_live_zip(self):
        self._zip(self.live_frame, "cherry_")

    def click_open_folder(self):
        """
        Open folder button to start Explorer/Finder in the logs folder.
        """
        path = self.text_path.get_folder()
        if sys.platform.startswith("win"):
            os.startfile(path)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])

    def __init__(self, parent, llama, settings):
        super().__init__(parent)
        self.llama = llama
        self.settings = settings

        logs_path = settings.get(settings.LOGS_PATH, default="")

        outer = QVBoxLayout(self)
        self.text_path = PathWidget(text="Logs download path", path=logs_path)
        self.text_path.on_changed = self.on_logs_path_changed
        outer.addWidget(self.text_path)

        body = QHBoxLayout()
        outer.addLayout(body, 1)

        left = QVBoxLayout()
        body.addLayout(left)

        open_folder = QPushButton("Open log folder...")
        open_folder.clicked.connect(self.click_open_folder)
        left.addWidget(open_folder)

        self.glass_frame = LogOpsFrame(settings=settings, text="Glass",
                                       fn_list=self.click_glass_list,
                                       fn_delete=self.click_glass_delete,
                                       fn_download=self.click_glass_download,
                                       fn_restart=self.click_glass_restart,
                                       fn_zip=self.click_glass_zip,
                                       setting_key_folder_name=settings.LOGS_FOLDER_NAME_LLAMA)
        left.addWidget(self.glass_frame)
        self.live_frame = LogOpsFrame(settings=settings, text="Live",
                                      fn_list=self.click_live_list,
                                      fn_delete=self.click_live_delete,
                                      fn_download=self.click_live_download,
                                      fn_restart=self.click_live_restart,
                                      fn_zip=self.click_live_zip,
                                      setting_key_folder_name=settings.LOGS_FOLDER_NAME_CHERRY)
        left.addWidget(self.live_frame)

        bt_download_all = QPushButton("Download both Glass and Live logs")
        bt_download_all.setDefault(True)
        bt_download_all.setMinimumHeight(40)
        bt_download_all.clicked.connect(self.click_download_all_logs)
        left.addWidget(bt_download_all)
        left.addStretch(1)

        self.text_output = WbScrolledText(self, wrap=False, height_lines=20)
        body.addWidget(self.text_output, 1)


class LogOpsFrame(QGroupBox):

    def __init__(self, parent=None, *, settings, fn_list, fn_delete, fn_download, fn_restart, fn_zip,
                 setting_key_folder_name, text=""):
        super().__init__(text, parent)
        self.settings = settings
        self.settings_key_folder_name = setting_key_folder_name

        grid = QGridLayout(self)

        delete_logs = QPushButton("Delete")
        apply_style(delete_logs, STYLE_WARNING_BUTTON)
        delete_logs.setToolTip("Deletes logs from the device. Afterwards a restart device is recommended.")
        delete_logs.clicked.connect(fn_delete)
        grid.addWidget(delete_logs, 0, 0)
        list_logs = QPushButton("List")
        list_logs.clicked.connect(fn_list)
        grid.addWidget(list_logs, 0, 2)

        bt_restart = QPushButton("Restart")
        bt_restart.clicked.connect(fn_restart)
        grid.addWidget(bt_restart, 1, 0, 1, 3)

        grid.addWidget(QLabel("Download folder name"), 2, 0)
        self.text_folder_name = QLineEdit(settings.get(setting_key_folder_name) or "")
        self.text_folder_name.textChanged.connect(self.on_text_changed)
        grid.addWidget(self.text_folder_name, 2, 1, 1, 2)
        download_logs = QPushButton("Download")
        download_logs.clicked.connect(fn_download)
        grid.addWidget(download_logs, 2, 3)

        zip_logs = QPushButton("Archive folder to .tgz")
        zip_logs.clicked.connect(fn_zip)
        grid.addWidget(zip_logs, 3, 1, 1, 3)

    def on_text_changed(self, val):
        self.settings.set(self.settings_key_folder_name, val)

    def get_folder_name(self):
        return self.text_folder_name.text()
