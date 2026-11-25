import atexit
import os
import sys

from PySide6.QtCore import Qt, QCoreApplication
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTabWidget, QPushButton,
                               QMessageBox)

import file_utils
from glassuisettings import GlassUiSettings
from robot_suite_file import RobotSuiteFiles, RobotFileTestCase
from llama_device import LlamaDevice
from string_utils import split_string_ignore_nested_terms
from ui.checked_tree import ScrollingCheckedTree
from ui.device_ip_selector import DeviceIpSelector
from ui.path_widget import PathWidget
from ui.property_sheet import PropertyItem
from ui.style_utils import UiPalette
from ui.ui_utils import UiUtils
from ui.ui_components import WbSplitter
from ui.wbscrolledtext import WbScrolledText


class RobotRunUI(QMainWindow):
    """
    Robot Framework test runner UI (PySide6/Workbench framework).
    """

    def closeEvent(self, event):
        """
        On app exit - confirm (the exit handler on Program covers saving settings)
        """
        answer = QMessageBox.question(self, "Quit", "Do you want to quit?")
        if answer == QMessageBox.StandardButton.Yes:
            event.accept()
            QApplication.quit()
        else:
            event.ignore()

    def dialog_about(self):
        import PySide6
        python_version = f"Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
        message = f"Robot Runner\n2025\n\n{python_version}\nPySide6 {PySide6.__version__}"
        QMessageBox.information(self, "About", message)

    def on_robot_path_changed(self, _prop_item: PropertyItem):
        """
        Callback for when the scripts folder changes.
        This can be used to update the settings or trigger other actions.
        """
        print("Path changed")
        folder = self.robot_scripts_path.get_folder()
        print(f"Robot results path changed to: {folder}")
        self.settings.set(GlassUiSettings.ROBOT_SCRIPTS_PATH, self.robot_scripts_path.get_folder())
        self.settings.save()

        # Refresh the tree with the new folder
        if folder:
            self.refresh_tree(folder)

    def on_robot_libs_path_changed(self, _prop_item: PropertyItem):
        """
        Callback for when the libs folder changes.
        This can be used to update the settings or trigger other actions.
        """
        print("Path changed")
        folder = self.robot_libs_path.get_folder()
        print(f"Robot libs path changed to: {folder}")
        self.settings.set(GlassUiSettings.ROBOT_LIBS_PATH, self.robot_libs_path.get_folder())
        self.settings.save()

        self.refresh_command_in_output()

    def refresh_tree(self, folder=None):
        # Clear the current tree
        self.test_tree.clear()

        self.robot_files.clear()
        self.robot_files.load_files(folder)

        self.test_tree.treeview.tag_configure("dim", foreground='grey')
        accent_col = UiUtils.default_palette_text_to_color(UiPalette.ColorNames.ACCENT1)
        self.test_tree.treeview.tag_configure("accent", foreground=accent_col)

        # robot_files is a dictionary containing RobotSuiteFile objects
        for name, robot_file in self.robot_files.items():
            print(f"Found Robot file: {robot_file}")
            # Add the Robot file to the tree
            self.test_tree.add_item(f"{name}", robot_file)
            for test_case in robot_file.get_test_cases():
                # Add test cases as sub-items
                sanitised_name = test_case.name.replace(".", "_")
                iid = f"{name}.{sanitised_name}"
                print(f"Testcase: {iid}")
                self.test_tree.add_item(iid, test_case)
                if test_case.has_tag("robot:skip"):
                    self.test_tree.treeview.set_item_tag(iid, "dim")
                else:
                    self.test_tree.treeview.set_item_tag(iid, "accent")

    def tree_item_clicked(self, iid):
        """
        Callback for when a tree item is on_clicked.
        This can be used to handle item selection and display related information.
        """
        print(f"Tree item on_clicked: {iid}")
        # selected_items = self.test_tree.treeview.get_selected_items()
        # print(f"Selected items: {selected_items}")

        # Display the text of the on_clicked item in the output view
        item = self.test_tree.get_object_by_id(iid)
        if item is None:
            self.print_delegate(f"Item with iid '{iid}' not found in the tree.\n")
            return

        documentation = "\n".join(item.documentation) if hasattr(item,
                                                                 'documentation') else "No documentation available."
        tags = []
        if hasattr(item, 'get_tags'):
            tags = item.get_tags()
        documentation += f"\n\nTags: {', '.join(tags)}"
        self.detail_view.set_text(documentation)

    def tree_check_toggled_handler(self, iid, checked: bool):
        """
        Callback for when a tree item's checked state is toggled.
        This can be used to handle item selection and display related information.
        """
        print(f"Tree item check toggled: {iid} checked={checked}")

        # Display the text of the on_clicked item in the output view
        item = self.test_tree.get_object_by_id(iid)
        if item is None:
            self.print_delegate(f"Item with iid '{iid}' not found in the tree.\n")
            return

        self.refresh_command_in_output()

    def refresh_command_in_output(self):
        command = self.generate_robot_command(output_folder=self.robot_scripts_path.get_folder())
        # self.print_delegate(f"Item text: {item}\n")
        self.preview_clear()
        self.preview_delegate(f"{command}\n")

    def generate_robot_command(self, output_folder: str, command_template: str = None) -> str:
        """
        Generate the command to run Robot Framework tests.
        :param command_template:
        :param output_folder: The folder where the output files will be saved.
        :return: The command string to run Robot Framework.

        robot -d Results -V vars_rw.py -L DEBUG -b debug.txt -t "A test that fails"  cherry_telemetry.robot
        -v --variable name:value
        """
        selected_items = self.test_tree.treeview.get_checked_items()
        suites = set()
        tests = []
        for item in selected_items:
            obj = self.test_tree.get_object_by_id(item)
            if isinstance(obj, RobotSuiteFiles):
                suites = obj
                ...
            elif isinstance(obj, RobotFileTestCase):
                tests.append(obj)
                suites.add(obj.parent)

        tests_text = ""
        if tests:
            tests_text = " -t " + " -t ".join(['"' + test.name + '"' for test in tests])

        suites_text = ""
        if suites:
            suites_text = " ".join([suite.full_name for suite in suites])

        source_path = os.path.join(file_utils.get_project_root(), "src")

        if not command_template:
            command_template = self.command_template

        # Replace placeholders in the command template
        replacements = {
            "output_folder": output_folder,
            "source_path": source_path,
            "host": self.device_selector.llama.ip,
            "tests": tests_text,
            "suites": suites_text
        }
        robot_command = command_template.format(**replacements)

        additional_libs_path = self.robot_libs_path.get_folder()
        if additional_libs_path:
            robot_command = robot_command.replace(f' --pythonpath ',
                                                  f' --pythonpath {additional_libs_path} --pythonpath ')

        print(command_template)

        # robot_command = f"robot -d {output_folder} -v WORKBENCH_PATH:{source_path} -v HOST:{self.device_selector.llama.ip} {tests_text} {suites_text}"

        return robot_command

    def __init__(self, master=None, settings=None):
        super().__init__(master)
        self.settings = settings
        self.root = self

        self.robot_files = RobotSuiteFiles()  # Holds RobotSuiteFile objects

        # UI =======================================================
        self.setWindowTitle("Robot Runner")
        self.resize(1000, 800)

        self.init_lock = True  # Prevents callbacks from firing during initialization

        # Command template - provide default if not set in settings
        self.command_template = "robot -d {output_folder} -pythonpath {output_folder} -v WORKBENCH_PATH:{source_path} -v HOST:{host} {tests} {suites}"
        if self.settings:
            template = self.settings.get(GlassUiSettings.ROBOT_COMMAND_TEMPLATE, default=None)
            if template:
                self.command_template = template

        # Menu ======================
        file_menu = self.menuBar().addMenu("File")
        file_menu.addAction("Exit", self.close)
        help_menu = self.menuBar().addMenu("Help")
        help_menu.addAction("About...", self.dialog_about)

        central = QWidget()
        self.setCentralWidget(central)
        frm = QVBoxLayout(central)

        # Header ========================================================================================
        self.llama = LlamaDevice(self.settings.ip, vpn_check=False)
        self.device_selector = DeviceIpSelector(central, self, self.settings, self.llama)
        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(self.device_selector)
        row.addStretch(1)
        frm.addLayout(row)

        # Add a path widget to capture the path to the Robot results
        robot_scripts_folder__path = self.settings.get(GlassUiSettings.ROBOT_SCRIPTS_PATH, True)
        self.robot_scripts_path = PathWidget(text="Robot scripts folder:", path=robot_scripts_folder__path,
                                             on_changed=self.on_robot_path_changed, select_file=False)
        frm.addWidget(self.robot_scripts_path)

        robot_libs_folder__path = self.settings.get(GlassUiSettings.ROBOT_LIBS_PATH, True)
        self.robot_libs_path = PathWidget(text="Additional libs:", path=robot_libs_folder__path,
                                          on_changed=self.on_robot_libs_path_changed, select_file=False)
        frm.addWidget(self.robot_libs_path)

        # Vertical split ===================================================================================
        self.v_pane = WbSplitter(Qt.Orientation.Vertical)
        frm.addWidget(self.v_pane, 1)

        # Horizontal split ===================================================================================
        self.h_pane = WbSplitter(Qt.Orientation.Horizontal)
        self.v_pane.add(self.h_pane, 4)

        self.test_tree = ScrollingCheckedTree(on_clicked=self.tree_item_clicked,
                                              on_checked_changed=self.tree_check_toggled_handler)
        self.h_pane.add(self.test_tree, 4)

        # Right pane ===================================================================================
        self.detail_view = WbScrolledText(read_only=True, height_lines=6)
        self.h_pane.add(self.detail_view, 1)

        # Bottom pane ===================================================================================
        self.bottom_frame = QWidget()
        bottom = QVBoxLayout(self.bottom_frame)

        # Add a tabbed view for output and preview
        self.tab_control = QTabWidget()
        self.preview_view = WbScrolledText(read_only=True, height_lines=6)
        self.tab_control.addTab(self.preview_view, "Preview")
        self.output_view = WbScrolledText(read_only=True, height_lines=6)
        self.tab_control.addTab(self.output_view, "Output")
        bottom.addWidget(self.tab_control, 1)

        row = QHBoxLayout()
        self.copy_button = QPushButton("Copy")
        self.copy_button.clicked.connect(self.click_copy)
        row.addWidget(self.copy_button)
        self.edit_button = QPushButton("Edit template...")
        self.edit_button.clicked.connect(self.click_edit_template)
        row.addWidget(self.edit_button)
        row.addStretch(1)
        self.upload_button = QPushButton("Run Selected")
        self.upload_button.setDefault(True)
        self.upload_button.clicked.connect(self.click_run)
        row.addWidget(self.upload_button)
        bottom.addLayout(row)
        self.v_pane.add(self.bottom_frame, 1)

        self.init_lock = False  # Allow callbacks to fire after initialization

    def print_delegate(self, text, *args, **kwargs):
        """
        A delegate function to print messages to the output view (also used as a process line handler, so we pump
        the event loop to keep the UI live).
        """
        self.output_view.append_text(str(text))
        self.output_view.see_end()
        QCoreApplication.processEvents()

    def print_clear(self):
        self.output_view.clear_text()

    def preview_delegate(self, text, *args, **kwargs):
        self.preview_view.append_text(str(text))
        self.preview_view.see_end()

    def preview_clear(self):
        self.preview_view.clear_text()

    def split_on_unquoted_space(self, s: str) -> list[str]:
        """
        Split a string on spaces, but ignore spaces within quotes.
        :param s: The input string to split.
        :return: A list of substrings.
        """
        parts = []
        current = []
        in_quotes = False
        quote_char = ''

        for char in s:
            if char in ('"', "'"):
                if in_quotes and char == quote_char:
                    in_quotes = False
                    quote_char = ''
                elif not in_quotes:
                    in_quotes = True
                    quote_char = char
                current.append(char)
            elif char.isspace() and not in_quotes:
                if current:
                    parts.append(''.join(current))
                    current = []
            else:
                current.append(char)

        if current:
            parts.append(''.join(current))

        return parts

    def click_run(self):
        """
        Run the selected tests.
        """
        print("Run!")
        # Select the output tab
        self.tab_control.setCurrentIndex(1)

        scripts_folder = self.robot_scripts_path.get_folder()
        command = self.generate_robot_command(output_folder=scripts_folder)
        self.print_clear()
        self.print_delegate(f"Running command:\n{command}\n\n")
        llama = LlamaDevice(self.settings.ip, vpn_check=False)
        robot, args = command.split(" ", 1)
        print(f"Robot: {robot}\nArgs: {args}")

        args = split_string_ignore_nested_terms(command, " ", skip_empty=True)

        # Strip quotes from args
        args = [arg[1:-1] if (arg.startswith('"') and arg.endswith('"')) or (
                arg.startswith("'") and arg.endswith("'")) else arg for arg in args]

        result = llama.post_local_command(args,
                                          line_handler=self.print_delegate, cwd=scripts_folder)

        self.print_delegate(f"\nCommand completed.\n{result}")

    def click_copy(self):
        """
        Copy the command to the clipboard.
        """
        command = self.generate_robot_command(output_folder=self.robot_scripts_path.get_folder(),
                                              command_template=self.command_template)
        UiUtils.copy_to_clipboard(command)
        self.print_delegate(f"Command copied to clipboard.\n")

    def click_edit_template(self):
        """
        Open the template editor dialog.
        """
        from ui.robot_run_template_view import RobotRunTemplateView
        dlg = RobotRunTemplateView(self, win_id="robot_run_template", template=self.command_template,
                                   generate_command_delegate=self.generate_robot_command,
                                   on_close_command=self.on_template_editor_closed, llama=None)
        dlg.setWindowModality(Qt.WindowModality.ApplicationModal)  # Make the dialog modal
        dlg.show()

    def on_template_editor_closed(self, sender=None, result=None):
        """
        Callback for when the template editor dialog is closed.
        """
        if result and result.is_ok():
            from ui.robot_run_template_view import RobotRunTemplateView
            dlg: RobotRunTemplateView = sender
            self.command_template = dlg.get_template()
            self.settings.set(GlassUiSettings.ROBOT_COMMAND_TEMPLATE, self.command_template)
            self.settings.save()

            # Update the command in the output view if there are selected items
            selected_items = self.test_tree.treeview.get_checked_items()
            if selected_items:
                command = self.generate_robot_command(output_folder=self.robot_scripts_path.get_folder(),
                                                      command_template=self.command_template)
                self.preview_clear()
                self.preview_delegate(f"{command}\n")


class Program:
    """
    Top level container for app life-cycle.
    """

    def __init__(self):
        self.app = QApplication.instance() or QApplication(sys.argv)
        UiUtils(self.app)  # Ensures service locator is populated

        self.settings = GlassUiSettings.get_default()
        self.ui = RobotRunUI(None, self.settings)

        atexit.register(self.exit_handler)

    def run(self):
        self.ui.show()
        return self.app.exec()

    def exit_handler(self):
        print("Exit - save settings")
        self.settings.save()


if __name__ == '__main__':
    sys.exit(Program().run())
