import atexit
import sys

from PySide6.QtCore import QCoreApplication
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTabWidget, QPushButton,
                               QCheckBox, QProgressBar, QMessageBox)

from glassuisettings import GlassUiSettings
from robot_testrails_utils import check_file_exists_and_readable
from testrail_utils import TestRailApis, get_project_and_suite_id_from_run, find_run_by_id
from ui.path_widget import PathWidget
from ui.property_sheet import PropertyItem
from ui.ui_utils import UiUtils

from ui.testrail_config_general_frame import TestRailGeneralSettingsFrame
from ui.testrail_config_project_run_frame import TestRailConfigProjectRunFrame
from ui.wbscrolledtext import WbScrolledText


# Restore project/run settings

class RobotToTrUI(QMainWindow):
    """
    Robot output.xml to TestRails uploader (PySide6/Workbench framework).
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
        message = f"Robot output.xml to TestRails Uploader\n2025\n\n{python_version}\nPySide6 {PySide6.__version__}"
        QMessageBox.information(self, "About", message)

    def on_testrail_config_changed(self, *args):
        """
        Callback for when the TestRail configuration changes.
        This can be used to update the settings or trigger other actions.
        """
        if self.init_lock == True:
            return

        print("TestRail configuration changed")
        self.settings.set(GlassUiSettings.TESTRAIL_URL, self.frm_testrail_config_general.prop_url.get_value())
        self.settings.set(GlassUiSettings.TESTRAIL_USER, self.frm_testrail_config_general.prop_user.get_value())
        self.settings.set_encoded(GlassUiSettings.TESTRAIL_KEY, self.frm_testrail_config_general.prop_key.get_value())

        self.settings.set(GlassUiSettings.TESTRAIL_PROJECT, self.frm_testrail_config_project.get_selected_project())
        self.settings.set(GlassUiSettings.TESTRAIL_PROJECT_ID,
                          self.frm_testrail_config_project.get_selected_project_id())
        self.settings.set(GlassUiSettings.TESTRAIL_RUN, self.frm_testrail_config_project.get_selected_run())
        self.settings.set(GlassUiSettings.TESTRAIL_RUN_ID, self.frm_testrail_config_project.get_selected_run_id())
        self.settings.save()

    def on_robot_path_changed(self, prop_item: PropertyItem):
        """
        Callback for when the TestRail configuration changes.
        This can be used to update the settings or trigger other actions.
        """
        print("Path changed")
        print(f"Robot results path changed to: {self.robot_results_path.get_folder()}")
        self.settings.set(GlassUiSettings.ROBOT_OUTPUT_PATH, self.robot_results_path.get_folder())
        self.settings.save()

    def __init__(self, master=None, settings=None):
        super().__init__(master)
        self.settings = settings
        self.root = self

        # UI =======================================================
        self.setWindowTitle("Robot Results to TestRail Uploader")
        self.resize(800, 400)

        self.init_lock = True  # Prevents callbacks from firing during initialization

        # Menu ======================
        self.menuBar().addMenu("File").addAction("Exit", self.close)
        self.menuBar().addMenu("Help").addAction("About...", self.dialog_about)

        # PAGES =====================
        self.tab_control = QTabWidget()
        self.setCentralWidget(self.tab_control)

        # General settings frame ======================================================================================
        self.frm_testrail_config_general = TestRailGeneralSettingsFrame(self.tab_control, settings,
                                                                        on_changed=self.on_testrail_config_changed)
        self.tab_control.addTab(self.frm_testrail_config_general, '1. Configure TestRails')

        # Project/run settings frame ==================================================================================
        self.frm_testrail_config_project = TestRailConfigProjectRunFrame(
            self.tab_control, settings,
            testrails_config_delegate_fn=self.frm_testrail_config_general.get_testrail_config_from_edits,
            on_run_changed=self.on_testrail_config_changed)
        self.frm_testrail_config_project.main_layout.addStretch(1)
        self.tab_control.addTab(self.frm_testrail_config_project, '2. Configure Project/Run')

        # Upload results frame ========================================================================================
        self.frm_upload = QWidget()
        frm = QVBoxLayout(self.frm_upload)
        robot_output_path = self.settings.get(GlassUiSettings.ROBOT_OUTPUT_PATH, True)
        self.robot_results_path = PathWidget(text="Robot results (output.xml) path:", path=robot_output_path,
                                             on_changed=self.on_robot_path_changed, select_file=True)
        frm.addWidget(self.robot_results_path)
        self.output_view = WbScrolledText(read_only=True, height_lines=10)
        frm.addWidget(self.output_view, 1)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        frm.addWidget(self.progress_bar)

        row = QHBoxLayout()
        check_value = self.settings.get(GlassUiSettings.ROBOT_OUTPUT_FILE_RENAME, True)
        self.rename_output_checkbox = QCheckBox("Rename output file after upload (adds '_uploaded' suffix)")
        self.rename_output_checkbox.setChecked(bool(check_value))
        self.rename_output_checkbox.toggled.connect(
            lambda val: self.settings.set(GlassUiSettings.ROBOT_OUTPUT_FILE_RENAME, bool(val)))
        row.addWidget(self.rename_output_checkbox)
        row.addStretch(1)
        self.upload_button = QPushButton("Upload Results")
        self.upload_button.clicked.connect(self.upload_results)
        row.addWidget(self.upload_button)
        frm.addLayout(row)
        self.tab_control.addTab(self.frm_upload, '3. Upload Results')

        # Populate the combos with any saved settings ------------------------------------------------------------------
        selected_project = self.settings.get(GlassUiSettings.TESTRAIL_PROJECT, "")
        selected_project_id = self.settings.get(GlassUiSettings.TESTRAIL_PROJECT_ID, "")
        selected_run = self.settings.get(GlassUiSettings.TESTRAIL_RUN, "")
        selected_run_id = self.settings.get(GlassUiSettings.TESTRAIL_RUN_ID, "")

        self.frm_testrail_config_project.set_selected_project(selected_project)
        self.frm_testrail_config_project.set_selected_project_id(selected_project_id)
        self.frm_testrail_config_project.set_selected_run(selected_run)
        self.frm_testrail_config_project.set_selected_run_id(selected_run_id)

        self.init_lock = False  # Allow callbacks to fire after initialization

    def print_delegate(self, text, *args, **kwargs):
        """
        A delegate function to print messages to the output view.
        """
        self.output_view.append_text(str(text))
        self.output_view.see_end()
        QCoreApplication.processEvents()

    def upload_progress_delegate(self, count, total, message):
        """
        A delegate function to update the progress bar during the upload process.
        """
        self.progress_bar.setValue(int((count / total) * 100))
        self.print_delegate(f"{message} ({count}/{total})\n")

    def upload_results(self):
        """
        Placeholder for the upload results logic.
        This method should handle the logic to upload Robot test results to TestRail.
        """
        self.output_view.clear_text()
        self.print_delegate("Uploading results...\n")

        # Check TestRails
        url, user, key = self.frm_testrail_config_general.get_testrail_config_from_edits()
        client = TestRailApis(url, user, key)

        accessible = client.is_accessible()
        if not accessible:
            print(f"Error accessing TestRail: {client.access_error}")
            self.print_delegate(f"Error accessing TestRail: {client.access_error}\n")
            return

        # Get the path to the Robot results
        robot_results_path = self.robot_results_path.get_folder()
        if not robot_results_path:
            QMessageBox.critical(self, "Error", "Please specify the path to the Robot results (output.xml).")
            return

        # If readable
        if not check_file_exists_and_readable(robot_results_path, self.print_delegate):
            return

        # Load the Robot test results
        from robot_utils import RobotTestOutputResults
        from robot_testrails_utils import upload_robot_results_to_testrail
        test_results = RobotTestOutputResults.from_xml_file(robot_results_path)
        test_result_cases = test_results.get_all_test_cases()
        if not test_result_cases:
            self.print_delegate("No test cases found in the Robot results.\n")
            return
        self.print_delegate(f"Loaded {len(test_result_cases)} test cases from Robot results.\n")
        # Get the project and run details
        project_name = self.frm_testrail_config_project.get_selected_project()
        run_name = self.frm_testrail_config_project.get_selected_run()
        if not project_name or not run_name:
            QMessageBox.critical(self, "Error", "Please select a project and run in the TestRail configuration.")
            return

        project_id = self.frm_testrail_config_project.get_selected_project_id()
        run_id = self.frm_testrail_config_project.get_selected_run_id()
        if project_id == -1 or run_id == -1:
            QMessageBox.critical(self, "Error", "Please select a valid project and run in the TestRail configuration.")
            return
        self.print_delegate(f"Project: {project_name}, Run: {run_name}\n")

        runs = client.get_runs(project_id)
        if not runs:
            self.print_delegate("No runs found for the selected project.\n")
            return

        self.print_delegate(f"Found {len(runs)} runs in project: {project_name}\n")

        matched_run = find_run_by_id(runs, run_id)
        if matched_run is None:
            self.print_delegate(f"ERROR: No run found with ID: {run_id} in project: {project_name}\n")
            return

        _, suite_id = get_project_and_suite_id_from_run(matched_run)
        if suite_id is None:
            self.print_delegate("ERROR: No suite found for the selected run.\n")
            return

        self.print_delegate(f"Using suite ID: {suite_id} for run ID: {run_id}\n")

        project_cases = client.get_cases(project_id, suite_id)
        if not project_cases:
            self.print_delegate("No cases found in the project.\n")
            return
        self.print_delegate(f"Found {len(project_cases)} cases in the project.\n")

        # Upload the results to TestRail
        upload_robot_results_to_testrail(test_result_cases, project_cases, client, run_id,
                                         print_delegate=self.print_delegate,
                                         progress_delegate=self.upload_progress_delegate)

        # Optionally rename the output file
        if self.rename_output_checkbox.isChecked():
            from robot_testrails_utils import rename_output_file
            new_path = rename_output_file(robot_results_path, new_suffix="_uploaded",
                                          print_delegate=self.print_delegate)

        # For now, just a placeholder message
        print("Results uploaded successfully!")


class Program:
    """
    Top level container for app life-cycle.
    """

    def __init__(self):
        self.app = QApplication.instance() or QApplication(sys.argv)
        UiUtils(self.app)  # Ensures service locator is populated

        self.settings = GlassUiSettings()
        self.ui = RobotToTrUI(None, self.settings)

        atexit.register(self.exit_handler)

    def run(self):
        self.ui.show()
        return self.app.exec()

    def exit_handler(self):
        print("Exit - save settings")
        self.settings.save()


if __name__ == '__main__':
    sys.exit(Program().run())
