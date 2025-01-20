"""
A form to manage lists of tests.
"""
import os
import tkinter as tk
from tkinter import ttk

from test_run import TestRun
from ui.checked_file_list import CheckedFileList
from ui.style_utils import STYLE_TOGGLE_BUTTON, STYLE_WARNING_BUTTON
from ui.tk_ui_utils import tk_set_text
from ui.ui_components import WbWindow


class TestRunView(WbWindow):
    TAG_NAME = "TestRunView"
    SETTING_KEY = "test_scripts_path"

    def check_all(self):
        self.file_list.check_all()

    def uncheck_all(self):
        self.file_list.uncheck_all()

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

    def update_checked_files_in_run(self):
        files = self.test_run.script_files
        print(f"Update checked {len(files)} files")
        for file in files:
            print(f"Checking file {file.path}")
            w = self.file_list.contains_path_checkbox(file.path)
            if w:
                w.check()

    def __init__(self, root, *, settings, win_id, on_close_command=None, on_apply_command=None, import_path=None,
                 test_run: TestRun = None, **kwargs):
        super().__init__(root, settings=settings, win_id=win_id, **kwargs)
        """
        We can edit an existing test run or create a new one using the settings folder.
        """

        # XXX: Show 'run' number and name?
        self.title("Test Run Configuration")
        self.set_size(560, 520)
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

        # XXX: Show the test run ID
        fm = ttk.Frame(self)
        label = ttk.Label(fm, text="Test Run ID: ")
        label.grid(row=0, column=0, padx=0, pady=0, sticky=tk.W)
        run_id_entry = ttk.Entry(fm, textvariable=self.test_run.test_run_id)
        run_id_entry.grid(row=0, column=1, padx=0, pady=0, sticky=tk.W)
        label = ttk.Label(fm, text="Test Run Name: ")
        label.grid(row=1, column=0, padx=0, pady=0, sticky=tk.W)
        run_name_label = ttk.Label(fm, textvariable=self.test_run.test_run_name)
        run_name_label.grid(row=1, column=1, padx=0, pady=0, sticky=tk.W)

        fm.pack(side=tk.TOP, fill=tk.X, padx=10, expand=False, anchor=tk.N)

        exclude = [TestRun.RUN_CONFIG_FILE]
        self.file_list = CheckedFileList(self, path=path, on_path_changed=self.on_path_changed_handler, exclude=exclude,
                                         extensions=".json", height=4)
        self.file_list.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=10, anchor=tk.N)

        prompt = ttk.Label(self, text="Select the test scripts to include in the run.")

        select_frame = ttk.Frame(self)
        select_frame.pack(side=tk.TOP, fill=tk.X, expand=False, padx=10, pady=10, anchor=tk.N)
        fm = select_frame
        self.select_all_button = ttk.Button(fm, text="Select All", command=self.check_all)
        self.select_all_button.pack(side=tk.LEFT, padx=10)
        self.select_none_button = ttk.Button(fm, text="Select None", command=self.uncheck_all)
        self.select_none_button.pack(side=tk.LEFT, padx=10)

        fm = ttk.Frame(self)
        fm.pack(side=tk.BOTTOM, padx=10, pady=10, fill=tk.X, expand=False, anchor=tk.S)
        self.button_close = ttk.Button(fm, text="Close", command=self.click_close)
        self.button_close.pack(side=tk.RIGHT, padx=10)
        self.button_ok = ttk.Button(fm, text="OK", command=self.click_ok, style=STYLE_TOGGLE_BUTTON, default="active")
        self.button_ok.pack(side=tk.RIGHT, padx=10)

        self.protocol("WM_DELETE_WINDOW", self.on_close)
