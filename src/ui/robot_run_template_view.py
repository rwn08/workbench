"""
A form to allow the runner template command to be edited.
"""
from PySide6.QtWidgets import QVBoxLayout, QHBoxLayout, QGroupBox, QLabel, QPushButton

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
        self.close()

    def on_close(self):
        if self.on_close_command:
            self.on_close_command(self, self.result)
        return True

    def get_template(self):
        return self.text_template.get_text()

    def __init__(self, root, *, llama, win_id, on_close_command=None, template, generate_command_delegate, **kwargs):
        super().__init__(root, llama=llama, win_id=win_id, **kwargs)

        self.title("Edit Robot Settings")
        self.set_size(800, 450)

        self.command_template = template
        self.on_close_command = on_close_command
        self.generate_command_delegate = generate_command_delegate
        self.result = DialogResult(DialogResultCode.CANCEL)  # Default to cancel

        layout = QVBoxLayout(self)
        frm = QGroupBox("Robot Command Template")
        fl = QVBoxLayout(frm)

        self.text_template = WbScrolledText(self, text=self.command_template, wrap=True, height_lines=5)
        self.text_template.text_modified.connect(self.on_template_changed_handler)
        fl.addWidget(self.text_template)

        self.default_text = "robot -d {output_folder} --pythonpath {output_folder} -v WORKBENCH_PATH:{source_path} -v HOST:{host} {tests} {suites}"
        row = QHBoxLayout()
        row.addStretch(1)
        reset = QPushButton("Reset to Default")
        reset.clicked.connect(lambda: self.text_template.set_text(self.default_text))
        row.addWidget(reset)
        fl.addLayout(row)

        for text in ("{output_folder} = Robot -d output folder", "{source_path} = Path to workbench/src",
                     "{host} = IP of the device", "{tests} = The list of tests to run",
                     "{suites} = The list of .robot files to use"):
            fl.addWidget(QLabel(text))

        fl.addWidget(QLabel("Example"))
        self.label_example = WbScrolledText(self, height_lines=5, wrap=True, read_only=True)
        fl.addWidget(self.label_example, 1)
        layout.addWidget(frm, 1)

        # Force refresh of example
        self.on_template_changed_handler()

        row = QHBoxLayout()
        row.addStretch(1)
        self.button_cancel = QPushButton("Cancel")
        self.button_cancel.clicked.connect(self.close)
        row.addWidget(self.button_cancel)
        self.button_ok = QPushButton("OK")
        self.button_ok.setDefault(True)
        self.button_ok.clicked.connect(self.click_ok)
        row.addWidget(self.button_ok)
        layout.addLayout(row)
