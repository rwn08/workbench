"""
A form to manage lists of tests.
"""
import os
from PySide6.QtWidgets import (QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QPushButton)

from test_run import TestRun, TestRunFile
from ui.checked_file_list import CheckedFileList
from ui.iobserve import IObserver, IObservable
from ui.style_utils import STYLE_TOGGLE_BUTTON, STYLE_WARNING_BUTTON, STYLE_CHECK_PASS
from ui.tk_ui_utils import tk_set_text
from ui.ui_components import WbWindow
from ui.ui_ids import WinIds


class TestRunView(WbWindow, IObserver):
    TAG_NAME = WinIds.TestRunView
    SETTING_KEY = "test_scripts_path"

    def check_all(self):
        self.file_list.check_all()

    def uncheck_all(self):
        self.file_list.uncheck_all()

    def click_select_test_rails_run(self):
        print("Select TestRails run")
        from ui.testrail_config_view import TestRailConfigView

        win: TestRailConfigView = WbWindow.find_window(self.root, WinIds.TestRailConfigView)
        if win:
            win.lift()
        else:
            win = TestRailConfigView(self.root, settings=self.settings, win_id=WinIds.TestRailConfigView)
            win.show()

        win.switch_to_run_tab()

    def click_close(self):
        self.close()

    def on_close(self):
        if self._skip_close_command:
            self._skip_close_command = False
        elif self.on_close_command:
            self.on_close_command()
        if self.test_run:
            self.test_run.remove_observer(self)
        return True

    def click_ok(self):
        self.on_ok()

    def on_ok(self):
        print("OK - applying")

        self.test_run.refresh_files(self.get_checked_files())
        self.test_run.set_folder_path(self.file_list.get_path())
        self.test_run.save()

        if self.on_apply_command:
            self.on_apply_command(self.test_run)
        self._skip_close_command = True
        self.close()

    def get_checked_files(self):
        return self.file_list.get_checked_files()

    def on_path_changed_handler(self, path):
        print("Path changed: " + path)
        if self.settings and TestRunView.SETTING_KEY:
            self.settings.set(TestRunView.SETTING_KEY, path)

        print("Files refreshing")
        # The checked file list doesn't refresh synchronously, so we need to wait for it to update.
        # This is a bit of a kludge.
        self.update_checked_files_in_run()
        self.verify_run_file_present(path)
        self.update_run_details()

    def verify_run_file_present(self, path):
        """
        Check if a run file is present in the path and update the OK button text accordingly.
        @param path:
        @return:
        """
        ok_text = "Create Run"
        run_file_path = os.path.join(path, TestRun.RUN_CONFIG_FILE)
        if os.path.exists(run_file_path):
            print(f"Run file exists: {run_file_path}")
            # This is the folder path NOT the run file path
            self.test_run.load(path)
            self.update_checked_files_in_run()
            ok_text = "OK"

        tk_set_text(self.button_ok, ok_text)

    def update_run_details(self):
        tk_set_text(self.run_id_label, str(self.test_run.test_run_id))
        tk_set_text(self.run_name_label, self.test_run.test_run_name)

    def on_observable_notify(self, observable: "IObservable", state=None):
        if observable == self.test_run:
            self.update_run_details()

    def update_checked_files_in_run(self):
        files = self.test_run.script_files
        print(f"Update checked {len(files)} files")
        for file in files:
            print(f"Checking file {file.path}")
            w = self.file_list.get_path_checkbox(file.path)
            if w:
                w.check()

                # HACK: Test change colour
                # w.configure(style=STYLE_CHECK_PASS)

    def click_open_folder(self):
        """
        Open folder button to start Explorer/Finder in folder.
        """
        from ui.ui_utils import UiUtils
        UiUtils.open_folder(self.file_list.get_path())

    def __init__(self, root, *, settings, win_id, on_close_command=None, on_apply_command=None, import_path=None,
                 test_run: TestRun = None, **kwargs):
        super().__init__(root, settings=settings, win_id=win_id, **kwargs)
        """
        We can edit an existing test run or create a new one using the settings folder.
        """
        self._skip_close_command = False

        self.title("Test Run Configuration")
        self.set_size(580, 520)

        self.on_close_command = on_close_command
        self.on_apply_command = on_apply_command
        self.import_path = import_path  # Path to import test scripts from - override the settings path

        # The working path is either:
        # 1. The import path, if it exists
        # 2. The last used path, if it exists is settings
        # 3. The default path
        path = self.import_path
        if path and not os.path.exists(path):
            path = None

        if not path:
            path = settings.get(TestRunView.SETTING_KEY)
            if not path:
                path = os.path.join(os.curdir, "test_scripts")

        self.test_run = test_run
        # Create a TestRun
        if not self.test_run:
            self.test_run = TestRun()

        self.test_run.add_observer(self)  # Listen for changes to the test run - prevents dupes.

        if self.test_run.path is None:
            self.test_run.set_folder_path(path)
            self.test_run.load(path)

        layout = QVBoxLayout(self)
        about = QLabel("A run is a collection of test scripts. This maps onto TestRail's concept of a 'run', but a "
                       "run does not have to reference a TestRails run.")
        about.setWordWrap(True)
        layout.addWidget(about)

        grid = QGridLayout()
        grid.addWidget(QLabel("Test Run ID: "), 0, 0)
        self.run_id_label = QLabel(str(self.test_run.test_run_id))
        grid.addWidget(self.run_id_label, 0, 1)
        test_rails_button = QPushButton("Select from TestRails...")
        test_rails_button.clicked.connect(self.click_select_test_rails_run)
        grid.addWidget(test_rails_button, 0, 2)
        grid.addWidget(QLabel("Test Run Name: "), 1, 0)
        self.run_name_label = QLabel(self.test_run.test_run_name or "")
        grid.addWidget(self.run_name_label, 1, 1)
        grid.setColumnStretch(1, 1)
        layout.addLayout(grid)

        exclude = [TestRun.RUN_CONFIG_FILE]
        self.file_list = CheckedFileList(self, path=path, on_path_changed=self.on_path_changed_handler, exclude=exclude,
                                         extensions=".json", fs_cls=TestRunFile)
        layout.addWidget(self.file_list, 1)

        layout.addWidget(QLabel("Select the test scripts to include in the run."))

        row = QHBoxLayout()
        self.select_all_button = QPushButton("Select All")
        self.select_all_button.clicked.connect(self.check_all)
        row.addWidget(self.select_all_button)
        self.select_none_button = QPushButton("Select None")
        self.select_none_button.clicked.connect(self.uncheck_all)
        row.addWidget(self.select_none_button)
        row.addStretch(1)
        self.button_open_folder = QPushButton("Open folder...")
        self.button_open_folder.clicked.connect(self.click_open_folder)
        row.addWidget(self.button_open_folder)
        layout.addLayout(row)

        row = QHBoxLayout()
        row.addStretch(1)
        self.button_ok = QPushButton("OK")
        self.button_ok.setDefault(True)
        self.button_ok.clicked.connect(self.click_ok)
        row.addWidget(self.button_ok)
        self.button_close = QPushButton("Close")
        self.button_close.clicked.connect(self.click_close)
        row.addWidget(self.button_close)
        layout.addLayout(row)
