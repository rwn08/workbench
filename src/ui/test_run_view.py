"""
A form to manage lists of tests.
"""
import os
import tkinter as tk
from tkinter import ttk

from ui.checked_file_list import CheckedFileList
from ui.style_utils import STYLE_TOGGLE_BUTTON, STYLE_WARNING_BUTTON
from ui.ui_components import WbWindow


class TestRunView(WbWindow):
    TAG_NAME = "TestRunView"
    SETTING_KEY = "test_scripts_path"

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
        if self.on_apply_command:
            self.on_apply_command()
        self.destroy()

    def get_checked_files(self):
        return self.file_list.get_checked_files()

    def __init__(self, root, *, settings, win_id, on_close_command=None, on_apply_command=None, import_ip="", **kwargs):
        super().__init__(root, settings=settings, win_id=win_id, **kwargs)

        # XXX: Add a 'run' name - do we need a 'reserved name' for the run config?
        self.title("Test Run Configuration")
        self.set_size(560, 440)
        self.minsize(560, 440)

        self.on_close_command = on_close_command
        self.on_apply_command = on_apply_command
        self.import_ip = import_ip

        self.presets = []
        warning_style = STYLE_WARNING_BUTTON
        toggle_style = STYLE_TOGGLE_BUTTON

        about = ttk.Label(self,
                          text="A run is a collection of test scripts. This maps onto TestRail's concept of a 'run', but a run does not have to reference a TestRails run.\n\n*** This form is WIP ***.\n\nSelect the test scripts to run.",
                          wraplength=540)
        about.pack(side=tk.TOP, padx=10, pady=10, fill=tk.X, expand=False, anchor=tk.N)
        about.bind('<Configure>', lambda e: about.config(wraplength=about.winfo_width()))

        path = settings.get(TestRunView.SETTING_KEY)
        if not path:
            path = os.path.join(os.curdir, "test_scripts")

        self.file_list = CheckedFileList(self, settings=settings, settings_key=TestRunView.SETTING_KEY, path=path)
        self.file_list.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=10, anchor=tk.N)

        fm = ttk.Frame(self)
        fm.pack(side=tk.BOTTOM, padx=10, pady=10)
        self.button_close = ttk.Button(fm, text="Close", command=self.click_close)
        self.button_close.pack(side=tk.RIGHT, padx=10)
        self.button_ok = ttk.Button(fm, text="OK", command=self.click_ok, style=STYLE_TOGGLE_BUTTON, default="active")
        self.button_ok.pack(side=tk.RIGHT, padx=10)

        self.protocol("WM_DELETE_WINDOW", self.on_close)
