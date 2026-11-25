"""
A form to allow preset devices (name + ip) to be managed.
"""
import os
import subprocess
import sys
from pprint import pprint

from PySide6.QtCore import QCoreApplication
from PySide6.QtWidgets import (QTabWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QPushButton, QMessageBox,
                               QProgressBar)

import requests

import testrail
from file_utils import is_folder_empty, delete_folder_contents
from glassuisettings import GlassUiSettings
from test_run import TestRun
from testrail_utils import TestRailApis
from ui.path_widget import PathWidget
from ui.property_sheet import PropertyItem
from ui.script_view import ScriptView
from ui.testrail_config_general_frame import TestRailGeneralSettingsFrame
from ui.testrail_config_project_run_frame import TestRailConfigProjectRunFrame
from ui.ui_components import WbWindow
from ui.ui_ids import WinIds


class TestRailConfigView(WbWindow):
    TAG_NAME = WinIds.TestRailConfigView

    def on_changed_property(self, property_item: PropertyItem):
        # If anything changes we need to invalidate the projects_cache list
        self.frm_project_run.on_changed_property(property_item)

    def click_download_test_cases(self):
        path = self.download_path_widget.get_folder()

        # Folder not exist
        if not os.path.exists(path):
            os.makedirs(path)
        else:
            # Folder not empty
            if not is_folder_empty(path):
                # reply == True if user clicks Yes
                reply = QMessageBox.question(self, "Folder not empty",
                                             "The folder is not empty. The download folder will be emptied.\n\nDo you want to continue?")
                if reply != QMessageBox.StandardButton.Yes:
                    return
                delete_folder_contents(path)

        self.settings.set(GlassUiSettings.TESTRAIL_SCRIPTS_DOWNLOAD_PATH, path)

        # Download test cases
        url, user, key = self.frm_general.get_testrail_config_from_edits()
        client = TestRailApis(url, user, key)
        try:
            tests_raw = client.get_tests(self.frm_project_run.get_selected_run_id())
            print(f"Tests -------> {len(tests_raw)}")
            pprint(tests_raw)
            test_count = len(tests_raw)
            i = 0
            for test in tests_raw:
                print(f"Test: {test['title']}")
                case_id = test.get('case_id')
                i += 1
                self.download_progress.setValue(int(i / test_count * 100))
                QCoreApplication.processEvents()

                if case_id:
                    print(f"Case: {case_id}")
                    attachments = client.get_attachments_for_case(case_id)
                    if len(attachments) > 0:
                        for attachment in attachments:
                            attachment_id = attachment['id']
                            print(f"===> Attachment: {attachment_id}")
                            pprint(attachment)
                            filename = attachment['name']
                            print(f"Attachment: {filename}")
                            download_path = os.path.join(path, filename)
                            attachment_path = client.get_attachment(attachment_id, download_path)

        except (requests.exceptions.ConnectionError, testrail.APIError) as e:
            print("Error: " + str(e))
            QMessageBox.critical(self, "TestRails connection", "TestRails connection - Failed\n\n" + str(e))

        self.download_progress.setValue(0)

        self.update_and_save_test_run()

    def on_run_changed(self):
        """
        Callback when the run is changed in the frm_project_run.
        This will update the test_run object with the new run details.
        """
        print("Run changed")
        self.update_and_save_test_run()
        # Save project and run to settings
        self.settings.set(GlassUiSettings.TESTRAIL_PROJECT, self.frm_project_run.get_selected_project())
        self.settings.set(GlassUiSettings.TESTRAIL_PROJECT_ID, self.frm_project_run.get_selected_project_id())
        self.settings.set(GlassUiSettings.TESTRAIL_RUN, self.frm_project_run.get_selected_run())
        self.settings.set(GlassUiSettings.TESTRAIL_RUN_ID, self.frm_project_run.get_selected_run_id())
        self.settings.save()

    def update_and_save_test_run(self):
        path = self.download_path_widget.get_folder()

        # Save a run config file with the scripts
        test_run = self.test_run
        test_run.project_name = self.frm_project_run.get_selected_project()
        test_run.project_id = self.frm_project_run.get_selected_project_id()
        test_run.test_run_name = self.frm_project_run.get_selected_run()
        test_run.test_run_id = self.frm_project_run.get_selected_run_id()
        test_run.path = path
        test_run.save()
        test_run.notify_observers()

    def switch_to_run_tab(self):
        self.pane.setCurrentIndex(1)

    def click_open_download_folder(self):
        path = self.download_path_widget.get_folder()
        if not os.path.exists(path):
            QMessageBox.critical(self, "Folder not found", f"Folder not found: {path}")
            return
        if sys.platform.startswith("win"):
            os.startfile(path)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])

    def click_configure_run(self):
        print("Configure run")
        # Open the test run view - needs to be done through the ScriptView (could re-engineer this)
        path = self.download_path_widget.get_folder()
        ScriptView.new_script_window(self.root, self.settings, self.llama, open_script_path=path)

    def click_ok(self):
        self.on_ok()

    def click_cancel(self):
        self._applying = False
        self.close()

    def closeEvent(self, event):
        # Closing the window applies (as per OK) unless cancelled.
        if self._applying:
            self.on_ok(close=False)
        event.accept()

    def on_ok(self, close=True):

        # Save settings
        # General tab
        url, user, key = self.frm_general.get_testrail_config_from_edits()

        self.settings.set(GlassUiSettings.TESTRAIL_URL, url)
        self.settings.set(GlassUiSettings.TESTRAIL_USER, user)
        self.settings.set_encoded(GlassUiSettings.TESTRAIL_KEY, key)

        # Project/run tab
        self.settings.set(GlassUiSettings.TESTRAIL_PROJECT, self.frm_project_run.get_selected_project())
        self.settings.set(GlassUiSettings.TESTRAIL_PROJECT_ID, self.frm_project_run.get_selected_project_id())
        self.settings.set(GlassUiSettings.TESTRAIL_RUN, self.frm_project_run.get_selected_run())
        self.settings.set(GlassUiSettings.TESTRAIL_RUN_ID, self.frm_project_run.get_selected_run_id())

        path = self.download_path_widget.get_folder()
        self.settings.set(GlassUiSettings.TESTRAIL_SCRIPTS_DOWNLOAD_PATH, path)

        self.settings.save()

        if self.on_close_command:
            self.on_close_command()
        if close:
            self._applying = False
            self.close()

    def __init__(self, root, *, win_id, on_close_command=None, test_run=None, **kwargs):
        super().__init__(root, win_id=win_id, **kwargs)

        self.title("TestRails Configuration")
        self.set_size(700, 450)
        self._applying = True

        self.on_close_command = on_close_command

        # Ensure we always have a TestRun object
        self.test_run = test_run
        if not self.test_run:
            self.test_run = TestRun()

        outer = QVBoxLayout(self)
        self.pane = QTabWidget()
        outer.addWidget(self.pane, 1)

        # General pane =================================================================================================
        self.frm_general = TestRailGeneralSettingsFrame(self.pane, settings=self.settings)
        self.pane.addTab(self.frm_general, "General")

        # Project/run pane =============================================================================================
        self.frm_project_run = TestRailConfigProjectRunFrame(
            self.pane, settings=self.settings,
            testrails_config_delegate_fn=self.frm_general.get_testrail_config_from_edits,
            on_run_changed=self.on_run_changed)
        self.pane.addTab(self.frm_project_run, "Project/Run")

        download_frame = QGroupBox("Download Test Cases from Run")
        dl = QVBoxLayout(download_frame)
        self.download_path_widget = PathWidget(text="Download Path", path="C:/temp")
        dl.addWidget(self.download_path_widget)
        self.download_progress = QProgressBar()
        self.download_progress.setRange(0, 100)
        self.download_progress.setValue(0)
        dl.addWidget(self.download_progress)
        row = QHBoxLayout()
        download_button = QPushButton("Download Test Cases")
        download_button.clicked.connect(self.click_download_test_cases)
        row.addWidget(download_button)
        row.addStretch(1)
        configure_run_button = QPushButton("Configure test run...")
        configure_run_button.clicked.connect(self.click_configure_run)
        row.addWidget(configure_run_button)
        open_folder_button = QPushButton("Open download folder...")
        open_folder_button.clicked.connect(self.click_open_download_folder)
        row.addWidget(open_folder_button)
        dl.addLayout(row)
        self.frm_project_run.main_layout.addWidget(download_frame)
        self.frm_project_run.main_layout.addStretch(1)

        # Populate the combos with any saved settings ------------------------------------------------------------------
        selected_project = self.settings.get(GlassUiSettings.TESTRAIL_PROJECT, "")
        selected_project_id = self.settings.get(GlassUiSettings.TESTRAIL_PROJECT_ID, "")
        selected_run = self.settings.get(GlassUiSettings.TESTRAIL_RUN, "")
        selected_run_id = self.settings.get(GlassUiSettings.TESTRAIL_RUN_ID, "")
        self.selected_download_path = self.settings.get(GlassUiSettings.TESTRAIL_SCRIPTS_DOWNLOAD_PATH, "")

        self.frm_project_run.set_selected_project(selected_project)
        self.frm_project_run.set_selected_project_id(selected_project_id)
        self.frm_project_run.set_selected_run(selected_run)
        self.frm_project_run.set_selected_run_id(selected_run_id)

        self.download_path_widget.set_folder(self.selected_download_path)

        # Footer =======================================================================================================
        row = QHBoxLayout()
        row.addStretch(1)
        self.button_cancel = QPushButton("Cancel")
        self.button_cancel.clicked.connect(self.click_cancel)
        row.addWidget(self.button_cancel)
        self.button_ok = QPushButton("OK")
        self.button_ok.setDefault(True)
        self.button_ok.clicked.connect(self.click_ok)
        row.addWidget(self.button_ok)
        outer.addLayout(row)
