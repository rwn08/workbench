"""
A form to allow preset devices (name + ip) to be managed.
"""
import os
import tkinter as tk
from pprint import pprint
from tkinter import ttk, messagebox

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
                reply = messagebox.askyesno("Folder not empty",
                                            "The folder is not empty. The download folder will be emptied.\n\nDo you want to continue?")
                print("Reply: " + str(reply))
                if not reply:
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
                self.download_progress['value'] = i / test_count * 100
                self.update_idletasks()
                self.update()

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
            messagebox.showerror("TestRails connection", "TestRails connection - Failed\n\n" + str(e))

        self.download_progress['value'] = 0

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
        self.pane.select(1)

    def click_open_download_folder(self):
        path = self.download_path_widget.get_folder()
        if not os.path.exists(path):
            messagebox.showerror("Folder not found", f"Folder not found: {path}")
            return
        os.system("open " + path)

    def click_configure_run(self):
        print("Configure run")
        # Open the test run view - needs to be done through the ScriptView (could re-engineer this)
        path = self.download_path_widget.get_folder()
        ScriptView.new_script_window(self.root, self.settings, self.llama, open_script_path=path)

    def click_ok(self):
        print("click_OK")
        self.on_ok()

    def click_cancel(self):
        self.destroy()

    def on_ok(self):
        print("Closing")
        print("on_OK - applying")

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
        self.destroy()

    def __init__(self, root, *, win_id, on_close_command=None, test_run=None, **kwargs):
        super().__init__(root, win_id=win_id, **kwargs)

        self.title("TestRails Configuration")
        self.set_size(700, 450)
        self.minsize(640, 430)
        self.maxsize(800, 500)

        self.on_close_command = on_close_command

        # Ensure we always have a TestRun object
        self.test_run = test_run
        if not self.test_run:
            self.test_run = TestRun()

        self.pane = ttk.Notebook(self)
        pane = self.pane

        pane.pack(fill=tk.BOTH, expand=True, padx=10, pady=(10, 0))

        # General pane =================================================================================================
        self.frm_general = TestRailGeneralSettingsFrame(pane, settings=self.settings, padding=10)
        # ----------------
        self.frm_general.pack(side=tk.TOP, fill=tk.BOTH)
        pane.add(self.frm_general, text="General")
        # --------------------------------------------------------------------------------------------------------------

        # Project/run pane =============================================================================================
        self.frm_project_run = TestRailConfigProjectRunFrame(
            pane, settings=self.settings, testrails_config_delegate_fn=self.frm_general.get_testrail_config_from_edits,
            on_run_changed=self.on_run_changed)
        # --------
        self.frm_project_run.pack(side=tk.TOP, fill=tk.X, expand=True)
        pane.add(self.frm_project_run, text="Project/Run")
        # --------------------------------------------------------------------------------------------------------------

        fm = self.frm_project_run
        download_frame = ttk.LabelFrame(fm, text="Download Test Cases from Run")
        download_frame.pack(side=tk.TOP, padx=10, pady=10, fill=tk.X, expand=False)
        fm = download_frame

        # Get default path from settings (or case)
        self.download_path_widget = PathWidget(fm, text="Download Path", path="C:/temp")
        self.download_path_widget.pack(side=tk.TOP, fill=tk.X, expand=True, padx=10, pady=10)
        self.download_progress = ttk.Progressbar(fm, orient=tk.HORIZONTAL, length=100, mode='determinate')
        self.download_progress.pack(side=tk.TOP, fill=tk.X, expand=True, padx=10, pady=(0, 10))

        download_button = ttk.Button(fm, text="Download Test Cases", command=self.click_download_test_cases)
        download_button.pack(side=tk.TOP, padx=10, pady=0, anchor=tk.N)
        open_folder_button = ttk.Button(fm, text="Open download folder...", command=self.click_open_download_folder)
        open_folder_button.pack(side=tk.RIGHT, padx=(5, 10), pady=10, anchor=tk.E)
        configure_run_button = ttk.Button(fm, text="Configure test run...",
                                          command=self.click_configure_run)
        configure_run_button.pack(side=tk.RIGHT, padx=0, pady=10, anchor=tk.E)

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
        self.button_ok = ttk.Button(self, text="OK", command=self.click_ok, default="active")
        self.button_ok.pack(side=tk.RIGHT, padx=10, pady=10)
        self.button_cancel = ttk.Button(self, text="Cancel", command=self.click_cancel)
        self.button_cancel.pack(side=tk.RIGHT, padx=10, pady=10)

        self.protocol("WM_DELETE_WINDOW", self.on_ok)
