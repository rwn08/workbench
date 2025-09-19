"""
A form to allow the runner template command to be edited.
"""
import tkinter as tk
from tkinter import ttk

from ui.style_utils import STYLE_TOGGLE_BUTTON, STYLE_WARNING_BUTTON
from ui.tk_ui_utils import tk_set_text
from ui.ui_components import WbWindow, DialogResult, DialogResultCode
from ui.wbscrolledtext import WbScrolledText


class RobotRunTemplateView(WbWindow):
    TAG_NAME = "RobotTemplateView"

    def on_template_changed_handler(self, *args):
        example = self.generate_command_delegate("example/folder", command_template=self.text_template.get_text())
        tk_set_text(self.label_example, example)

    def click_ok(self):
        self.result = DialogResult(DialogResultCode.OK)
        self.on_close()

    def on_close(self):
        print("Closing")

        if self.on_close_command:
            self.on_close_command(self, self.result)
        self.destroy()

    def get_template(self):
        return self.text_template.get_text()

    def __init__(self, root, *, llama, win_id, on_close_command=None, template, generate_command_delegate, **kwargs):
        super().__init__(root, llama=llama, win_id=win_id, **kwargs)

        self.title("Edit Robot Settings")
        self.set_size(800, 450)
        self.minsize(680, 450)
        self.configure(padx=10)
        self.configure(pady=10)

        self.command_template = template
        self.on_close_command = on_close_command
        self.generate_command_delegate = generate_command_delegate
        self.result = DialogResult(DialogResultCode.CANCEL)  # Default to cancel

        self.presets = []
        warning_style = STYLE_WARNING_BUTTON
        toggle_style = STYLE_TOGGLE_BUTTON

        fm = self

        fm_options = ttk.Frame(fm)
        fm_options.pack(side=tk.TOP, fill='x', pady=10)

        fm = fm_options

        # Panel for the folder name template --------------------------------------------
        self.frm_folder = ttk.LabelFrame(fm, text="Robot Command Template")
        self.frm_folder.pack(side=tk.LEFT, padx=(0, 5), pady=10, fill=tk.X, expand=True, anchor=tk.N)

        fm = self.frm_folder

        self.text_template = WbScrolledText(fm, text=self.command_template, wrap="word", height=5)
        self.text_template.pack(side=tk.TOP, pady=10, fill=tk.X, padx=10)
        self.text_template.bind("<<TextModified>>", lambda event: self.on_template_changed_handler())

        self.default_text = "robot -d {output_folder} --pythonpath {output_folder} -v WORKBENCH_PATH:{source_path} -v HOST:{host} {tests} {suites}"
        ttk.Button(fm, text="Reset to Default",
                   command=lambda: self.text_template.set_text(self.default_text), ).pack(side=tk.TOP, pady=(0, 0),
                                                                                          padx=10, anchor=tk.E)

        l1 = ttk.Label(fm, text="{output_folder} = Robot -d output folder")
        l1.pack(side=tk.TOP, padx=50, fill=tk.X)
        l2 = ttk.Label(fm, text="{source_path} = Path to workbench/src")
        l2.pack(side=tk.TOP, padx=50, fill=tk.X)
        l3 = ttk.Label(fm, text="{host} = IP of the device")
        l3.pack(side=tk.TOP, padx=50, fill=tk.X)
        l4 = ttk.Label(fm, text="{tests} = The list of tests to run")
        l4.pack(side=tk.TOP, padx=50, fill=tk.X)
        l5 = ttk.Label(fm, text="{suites} = The list of .robot files to use")
        l5.pack(side=tk.TOP, padx=50, fill=tk.X)

        l6 = ttk.Label(fm, text="Example")
        l6.pack(side=tk.TOP, pady=(10, 5), padx=10, fill=tk.X)

        self.label_example = WbScrolledText(fm, height=5, wrap="word", state="disabled")
        self.label_example.pack(side=tk.TOP, pady=5, padx=10, fill=tk.X, expand=True)

        # XXX: Default
        #

        # Force refresh of example
        self.on_template_changed_handler()

        fm = fm_options

        # Bottom buttons ---------------------------------------------------------------
        fm = self
        self.button_ok = ttk.Button(fm, text="OK", command=self.click_ok, style=STYLE_TOGGLE_BUTTON,
                                    default="active")
        self.button_ok.pack(side=tk.RIGHT, padx=10, pady=(0, 0), anchor=tk.E)

        self.button_cancel = ttk.Button(fm, text="Cancel", command=self.on_close)
        self.button_cancel.pack(side=tk.RIGHT, padx=10, anchor=tk.E)

        self.protocol("WM_DELETE_WINDOW", self.on_close)
