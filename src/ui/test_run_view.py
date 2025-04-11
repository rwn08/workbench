"""
A form to manage lists of tests.
"""
import os
import tkinter as tk
from tkinter import ttk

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
            win.deiconify()
            win.lift()
        else:
            win = TestRailConfigView(self.root, settings=self.settings, win_id=WinIds.TestRailConfigView)

        win.switch_to_run_tab()

    def click_close(self):
        self.on_close()

    def on_close(self):
        print("Closing")
        if self.on_close_command:
            self.on_close_command()
        self.destroy()

    def click_ok(self):
        self.on_ok()

    def on_ok(self):
        print("OK - applying")

        self.test_run.refresh_files(self.get_checked_files())
        self.test_run.set_folder_path(self.file_list.get_path())
        self.test_run.save()

        if self.on_apply_command:
            self.on_apply_command(self.test_run)
        self.destroy()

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
        print("click_open_folder  ")
        path = self.file_list.get_path()
        os.system("open " + path)

    def destroy(self):
        if self.test_run:
            self.test_run.remove_observer(self)
        super().destroy()

    def __init__(self, root, *, settings, win_id, on_close_command=None, on_apply_command=None, import_path=None,
                 test_run: TestRun = None, **kwargs):
        super().__init__(root, settings=settings, win_id=win_id, **kwargs)
        """
        We can edit an existing test run or create a new one using the settings folder.
        """

        self.title("Test Run Configuration")
        self.set_size(580, 520)
        self.minsize(560, 510)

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

        self.presets = []
        warning_style = STYLE_WARNING_BUTTON
        toggle_style = STYLE_TOGGLE_BUTTON

        about = ttk.Label(self,
                          text="A run is a collection of test scripts. This maps onto TestRail's concept of a 'run', but a run does not have to reference a TestRails run.",
                          wraplength=540)
        about.pack(side=tk.TOP, padx=10, pady=10, fill=tk.X, expand=False, anchor=tk.N)
        # Neat technique to make the label use the full width
        # https://stackoverflow.com/a/71599924/3193623
        about.bind('<Configure>', lambda e: about.config(wraplength=about.winfo_width()))

        # Show the test run ID
        fm = ttk.Frame(self)
        label = ttk.Label(fm, text="Test Run ID: ")
        label.grid(row=0, column=0, padx=0, pady=0, sticky=tk.W)
        self.run_id_label = ttk.Label(fm, text=str(self.test_run.test_run_id))
        self.run_id_label.grid(row=0, column=1, padx=0, pady=0, sticky=tk.W)
        test_rails_button = ttk.Button(fm, text="Select from TestRails...", command=self.click_select_test_rails_run)
        test_rails_button.grid(row=0, column=2, padx=0, pady=0, sticky=tk.W)
        label = ttk.Label(fm, text="Test Run Name: ")
        label.grid(row=1, column=0, padx=0, pady=0, sticky=tk.W)
        self.run_name_label = ttk.Label(fm, text=self.test_run.test_run_name)
        self.run_name_label.grid(row=1, column=1, padx=0, pady=0, sticky=tk.W)

        fm.pack(side=tk.TOP, fill=tk.X, padx=10, expand=False, anchor=tk.N)

        exclude = [TestRun.RUN_CONFIG_FILE]
        self.file_list = CheckedFileList(self, path=path, on_path_changed=self.on_path_changed_handler, exclude=exclude,
                                         extensions=".json", fs_cls=TestRunFile, height=4)
        self.file_list.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=10, anchor=tk.N)

        prompt = ttk.Label(self, text="Select the test scripts to include in the run.")
        prompt.pack(side=tk.TOP, padx=10, pady=10, fill=tk.X, expand=False, anchor=tk.N)

        select_frame = ttk.Frame(self)
        select_frame.pack(side=tk.TOP, fill=tk.X, expand=False, padx=10, pady=5, anchor=tk.N)
        fm = select_frame
        self.select_all_button = ttk.Button(fm, text="Select All", command=self.check_all)
        self.select_all_button.pack(side=tk.LEFT, padx=0)
        self.select_none_button = ttk.Button(fm, text="Select None", command=self.uncheck_all)
        self.select_none_button.pack(side=tk.LEFT, padx=10)

        self.button_open_folder = ttk.Button(fm, text="Open folder...", command=self.click_open_folder)
        self.button_open_folder.pack(side=tk.RIGHT, padx=0)

        fm = ttk.Frame(self)
        fm.pack(side=tk.BOTTOM, padx=10, pady=(5, 10), fill=tk.X, expand=False, anchor=tk.S)
        self.button_close = ttk.Button(fm, text="Close", command=self.click_close)
        self.button_close.pack(side=tk.RIGHT, padx=0)
        self.button_ok = ttk.Button(fm, text="OK", command=self.click_ok, style=STYLE_TOGGLE_BUTTON, default="active")
        self.button_ok.pack(side=tk.RIGHT, padx=10)

        self.protocol("WM_DELETE_WINDOW", self.on_close)
