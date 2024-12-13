"""
A form to allow preset devices (name + ip) to be managed.
"""
import builtins
import tkinter as tk
from tkinter import ttk

from glassuisettings import GlassUiSettings
from scripts.script_framework import ScriptFramework
from ui.path_widget import PathWidget
from ui.property_adaptor import PropertyAdaptor
from ui.property_sheet import PropertySheet, PropertyItem, PropertyDescriptorTable, PropertyStyle
from ui.script_reporting_options import ReportingOptions
from ui.style_utils import STYLE_TOGGLE_BUTTON, STYLE_WARNING_BUTTON
from ui.ui_components import WbWindow


class ScriptReportingView(WbWindow):
    TAG_NAME = "ScriptReporting"

    def on_changed_property(self, prop: PropertyItem):
        ...

    def on_template_changed_handler(self, *args):
        example = ScriptFramework.to_folder_name(self.template.get(), time_local="2024-09-27_11-22",
                                                 time_utc="2024-09-27_11-22", test_name="test_name")
        self.label_example.config(text=example)

    def click_close(self):
        self.on_close()

    def on_close(self):
        print("Closing")
        self.report_options.dir_template = self.template.get()
        if self.on_close_command:
            self.on_close_command()
        self.destroy()

    def on_path_changed(self, path):
        """
        Handler for changes to capture screen path Entry field
        """
        print("Changed: " + path)
        if len(path) == 0:
            return
        self.report_options.report_path = path
        self.settings.set(self.settings.REPORT_PATH, path)
        self.settings.save()

    def __init__(self, root, *, llama, win_id, on_close_command=None, report_options, **kwargs):
        super().__init__(root, llama=llama, win_id=win_id, **kwargs)

        self.title("Reporting Settings")
        self.set_size(760, 300)
        self.configure(padx=10)
        self.configure(pady=10)

        self.report_options = report_options
        self.on_close_command = on_close_command

        self.presets = []
        warning_style = STYLE_WARNING_BUTTON
        toggle_style = STYLE_TOGGLE_BUTTON

        fm = self

        self.report_folder = PathWidget(fm, text="Save reports path:", path=self.report_options.report_path,
                                        on_changed=self.on_path_changed)
        self.report_folder.pack(side=tk.TOP, fill='x')

        self.frm_folder = ttk.LabelFrame(fm, text="Report Folder Name")
        self.frm_folder.pack(side=tk.LEFT, padx=(0, 5), pady=10, fill=tk.BOTH, expand=True)

        fm = self.frm_folder

        self.template = tk.StringVar(value="%d_%n")
        self.text_template = ttk.Entry(fm, textvariable=self.template)
        self.text_template.pack(side=tk.TOP, pady=10)
        self.template.trace('w', self.on_template_changed_handler)

        l1 = ttk.Label(fm, text="%d = Local time")
        l1.pack(side=tk.TOP, padx=20, fill=tk.X)
        l2 = ttk.Label(fm, text="%u = UTC time")
        l2.pack(side=tk.TOP, padx=20, fill=tk.X)
        l3 = ttk.Label(fm, text="%n = Test name")
        l3.pack(side=tk.TOP, padx=20, fill=tk.X)

        l4 = ttk.Label(fm, text="Example")
        l4.pack(side=tk.TOP, pady=10, padx=20, fill=tk.X)

        self.label_example = ttk.Label(fm, text="example")
        self.label_example.pack(side=tk.TOP, pady=5, padx=25, fill=tk.X)

        # Force refresh of example
        self.on_template_changed_handler()

        fm = self

        self.frm_edit = ttk.LabelFrame(fm, text="Custom Report")
        self.frm_edit.pack(side=tk.LEFT, pady=10, fill=tk.Y, expand=True)

        self.properties = PropertySheet(self.frm_edit, on_changed=self.on_changed_property)

        prop = self.properties

        props_table = PropertyDescriptorTable()
        props_table.add_style_template("highlight", PropertyStyle(prompt_text_color="yellow"))
        props_table.add_style_template("lowlight", PropertyStyle(prompt_text_color="gray"))

        props_table.populate_for_class(ReportingOptions)

        adaptor = PropertyAdaptor(self.report_options, prop,
                                  named_fields=[
                                      ("Capture Llama screen", "capture_llama_screen", builtins.bool),
                                      ("Capture Live screen", "capture_live_screen", builtins.bool),
                                      ("Copy Llama logs", "copy_llama_logs", builtins.bool),
                                      ("Copy Live logs", "copy_live_logs", builtins.bool),
                                      (
                                          "    Generate merged results with logs", "merge_script_with_logs",
                                          builtins.bool),
                                      ("Generate TAR file of reports", "tar_reports", builtins.bool)
                                  ],
                                  descriptor_table=props_table)
        adaptor.bind()

        self.properties.pack(side=tk.LEFT, padx=10, pady=10, expand=True, fill=tk.X, anchor=tk.N)

        self.button_close = ttk.Button(self, text="OK", command=self.click_close)
        self.button_close.pack(side=tk.BOTTOM, padx=10, pady=10)

        self.protocol("WM_DELETE_WINDOW", self.on_close)
