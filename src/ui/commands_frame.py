from PySide6.QtWidgets import (QGroupBox, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QPlainTextEdit, QPushButton,
                               QLineEdit)

import glass_commands as glass
from ui.style_utils import UiPalette
from ui.ui_utils import UiUtils
from ui.wbscrolledtext import WbScrolledText


class CommandsFrame(QGroupBox):
    """
    The UI frame for the commands list.
    """

    def pick_chosen_group(self, value):
        cmds = self.glass_commands.get_cmd_name_list('group', value)
        self._set_cmd_list(cmds)

    def _set_cmd_list(self, cmds):
        self.combo_cmd.blockSignals(True)
        self.combo_cmd.clear()
        self.combo_cmd.addItems(list(cmds))
        self.combo_cmd.setCurrentIndex(-1)
        self.combo_cmd.blockSignals(False)

    def chosen_group_changed(self, filter_text):
        """
        Text that doesn't match group name is a search across several command fields.
        """
        if filter_text in self.group_list:
            self.pick_chosen_group(filter_text)
        else:
            cmds = self.glass_commands.get_cmd_name_list(['title', 'command', 'description', 'target'], filter_text,
                                                         exact_match=False)
            self._set_cmd_list(cmds)

    def pick_chosen(self, cmd_title):
        if len(cmd_title) > 0:
            cmd = self.glass_commands.get_cmd_by_title(cmd_title)
            self.show_command(cmd)

    def current_command_title(self) -> str:
        return self.combo_cmd.currentText()

    def show_command(self, cmd):
        """
        Show the command details in the UI.
        """
        if not cmd:
            print("Command == None - nothing to show")
            return

        desc = cmd.get_description()
        alias = cmd.get_alias()
        self.current_alias = alias  # Remembered so the (possibly edited) command can be traced to its alias

        t = self.text_desc
        t.set_text(desc)
        if alias:
            t.append_text('\n\nScripting alias: "', UiPalette.ColorNames.LOWLIGHT)
            t.append_text(alias, UiPalette.ColorNames.ACCENT1)
            t.append_text('"', UiPalette.ColorNames.LOWLIGHT)

        self.combo_cmd_types.setCurrentText(cmd.get_target())
        self.combo_cmd_formats.setCurrentText(cmd.get_format())
        self.text_switches.setText(cmd.get_switches() or "")
        self.text_command.set_text(cmd.generate_full_command())

    def _gather(self):
        cmd = self.text_command.get_text()
        cmd_type = self.combo_cmd_types.currentText()
        cmd_format = self.combo_cmd_formats.currentText()
        cmd_switches = self.text_switches.text().strip('\n') or None
        return cmd, cmd_type, cmd_format, cmd_switches

    def run_visible_command(self):
        """
        Runs the command in the 'command' text box (even if it's been edited)
        """
        cmd, cmd_type, cmd_format, cmd_switches = self._gather()
        if len(cmd) > 0 and self.run_glass_command:
            self.run_glass_command(cmd, cmd_type, cmd_format == "json", cmd_switches, self.current_alias)

    def relay_visible_command(self):
        """
        XXX: This is a test of a second button to use the RDK relay server
        """
        cmd, cmd_type, cmd_format, cmd_switches = self._gather()
        cmd = cmd.strip()
        if len(cmd) > 0:
            import requests
            url = "http://localhost:5000/command"
            payload = {"command": cmd, "type": cmd_type, "format": cmd_format, "switches": cmd_switches}
            try:
                response = requests.post(url, json=payload, headers={"Content-Type": "application/json"})
                if response.status_code == 200:
                    print("Command sent successfully to relay server.")
                else:
                    self.output_handler(f"Failed to send command. Status code: {response.status_code}")
            except Exception as e:
                print(f"Error sending command to relay server: {e}")

    def output_handler(self, output: str):
        if self.output_delegate:
            self.output_delegate(output)

    def __init__(self, parent, llama):
        super().__init__("Commands", parent)
        self.llama = llama

        # Delegates
        self.run_glass_command = None
        self.current_alias = None
        self.output_delegate = None
        self.glass_commands = glass.get_default_commands()

        layout = QVBoxLayout(self)

        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(QLabel("Search/Filter"))
        self.group_list = sorted(self.glass_commands.get_cmd_attribute_set('group'))
        self.group_list.insert(0, 'All')
        self.group_combo = QComboBox()
        self.group_combo.setEditable(True)
        self.group_combo.addItems(self.group_list)
        self.group_combo.setCurrentIndex(-1)
        self.group_combo.setMinimumWidth(160)
        self.group_combo.editTextChanged.connect(self.chosen_group_changed)
        row.addWidget(self.group_combo)
        layout.addLayout(row)

        self.combo_cmd = QComboBox()
        self.combo_cmd.addItems(list(self.glass_commands.get_cmd_name_list()))
        self.combo_cmd.setCurrentIndex(-1)
        self.combo_cmd.textActivated.connect(self.pick_chosen)
        layout.addWidget(self.combo_cmd)

        layout.addWidget(QLabel("Description"))
        self.text_desc = WbScrolledText(self, wrap=True, height_lines=5, mono=False)
        UiUtils.default_text_styles(self.text_desc)
        layout.addWidget(self.text_desc)

        layout.addWidget(QLabel("Command"))
        self.text_command = WbScrolledText(self, wrap=True, height_lines=4)
        layout.addWidget(self.text_command)

        row = QHBoxLayout()
        row.addWidget(QLabel("Target"))
        self.combo_cmd_types = QComboBox()
        self.combo_cmd_types.addItems(list(self.glass_commands.get_cmd_attribute_set("target")))
        row.addWidget(self.combo_cmd_types)
        row.addWidget(QLabel("Output format"))
        self.combo_cmd_formats = QComboBox()
        self.combo_cmd_formats.addItems(list(self.glass_commands.get_cmd_attribute_set("format")))
        row.addWidget(self.combo_cmd_formats)
        row.addWidget(QLabel("SSH switches"))
        self.text_switches = QLineEdit()
        self.text_switches.setMaximumWidth(100)
        row.addWidget(self.text_switches)
        row.addStretch(1)
        button_run = QPushButton("Run")
        button_run.setDefault(True)
        button_run.clicked.connect(self.run_visible_command)
        row.addWidget(button_run)
        layout.addLayout(row)
