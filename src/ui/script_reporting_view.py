"""
A form to allow preset devices (name + ip) to be managed.
"""
import builtins
from PySide6.QtWidgets import (QVBoxLayout, QHBoxLayout, QGroupBox, QLabel, QLineEdit, QCheckBox, QPushButton)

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
        example = ScriptFramework.to_folder_name(self.text_template.text(), time_local="2024-09-27_11-22",
                                                 time_utc="2024-09-27_11-22", test_name="test_name")
        self.label_example.setText(example)

    def click_close(self):
        self.close()

    def on_close(self):
        self.report_options.dir_template = self.text_template.text()
        if self.on_close_command:
            self.on_close_command()
        return True

    def on_path_changed(self, path):
        """
        Handler for changes to capture screen path Entry field
        """
        print("Changed: " + path)
        if len(path) == 0:
            return

        # Store to option ONLY if we're not using the test run path
        val = self.test_run_path_checkbox.isChecked() if self.test_run_path_checkbox else False
        if not val:
            self.report_options.report_path = path
            self.settings.set(self.settings.REPORT_PATH, path)
            self.settings.save()

    def on_path_check_changed(self, val):
        """
        Handler for changes to the use_test_run_path checkbox
        """
        if val:
            self.report_folder.set_folder(self.test_run.path)
        else:
            self.report_folder.set_folder(self.report_options.report_path)

    def __init__(self, root, *, llama, win_id, settings=None, on_close_command=None, report_options, test_run=None,
                 **kwargs):
        super().__init__(root, llama=llama, settings=settings, win_id=win_id, **kwargs)

        self.title("Reporting Settings")
        self.set_size(760, 360)

        self.report_options = report_options
        self.on_close_command = on_close_command
        self.test_run = test_run
        self.test_run_path_checkbox = None

        layout = QVBoxLayout(self)

        self.report_folder = PathWidget(text="Save reports path:", path=self.report_options.report_path,
                                        on_changed=self.on_path_changed)
        layout.addWidget(self.report_folder)

        if self.test_run:
            self.test_run_path_checkbox = QCheckBox("Use test run path")
            self.test_run_path_checkbox.toggled.connect(self.on_path_check_changed)
            self.test_run_path_checkbox.setChecked(True)
            layout.addWidget(self.test_run_path_checkbox)

        options = QHBoxLayout()
        layout.addLayout(options)

        # Panel for the folder name template --------------------------------------------
        frm_folder = QGroupBox("Report Folder Name")
        fl = QVBoxLayout(frm_folder)
        self.text_template = QLineEdit("%d_%n")
        self.text_template.textChanged.connect(self.on_template_changed_handler)
        fl.addWidget(self.text_template)
        fl.addWidget(QLabel("%d = Local time"))
        fl.addWidget(QLabel("%u = UTC time"))
        fl.addWidget(QLabel("%n = Test name"))
        fl.addWidget(QLabel("Example"))
        self.label_example = QLabel("example")
        fl.addWidget(self.label_example)
        fl.addStretch(1)
        options.addWidget(frm_folder, 1)

        # Force refresh of example
        self.on_template_changed_handler()

        # Panel for the report ---------------------------------------------------------
        frm_edit = QGroupBox("Custom Report")
        el = QVBoxLayout(frm_edit)
        self.properties = PropertySheet(frm_edit, on_changed=self.on_changed_property)

        props_table = PropertyDescriptorTable()
        props_table.add_style_template("highlight", PropertyStyle(prompt_text_color="yellow"))
        props_table.add_style_template("lowlight", PropertyStyle(prompt_text_color="gray"))
        props_table.populate_for_class(ReportingOptions)

        adaptor = PropertyAdaptor(self.report_options, self.properties,
                                  named_fields=[
                                      ("Capture Llama screen", "capture_llama_screen", builtins.bool),
                                      ("Capture Live screen", "capture_live_screen", builtins.bool),
                                      ("Copy Llama logs", "copy_llama_logs", builtins.bool),
                                      ("Copy Live logs", "copy_live_logs", builtins.bool),
                                      ("    Generate merged results with logs", "merge_script_with_logs",
                                       builtins.bool),
                                      ("Generate TAR file of reports", "tar_reports", builtins.bool)
                                  ],
                                  descriptor_table=props_table)
        adaptor.bind()
        el.addWidget(self.properties)
        el.addStretch(1)
        options.addWidget(frm_edit, 1)

        layout.addStretch(1)
        row = QHBoxLayout()
        row.addStretch(1)
        self.button_close = QPushButton("OK")
        self.button_close.setDefault(True)
        self.button_close.clicked.connect(self.click_close)
        row.addWidget(self.button_close)
        layout.addLayout(row)

        if self.test_run:
            self.report_folder.set_folder(self.test_run.path)
