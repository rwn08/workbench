"""
A form to allow preset devices (name + ip) to be managed.
"""
import base64
import os
import tkinter as tk
from pprint import pprint
from tkinter import ttk, messagebox

import requests

import testrail
from glassuisettings import GlassUiSettings
from file_utils import is_folder_empty, delete_folder_contents
from test_run import TestRun
from testrail_utils import TestRailApis, find_project_by_name, find_run_by_name
from ui.path_widget import PathWidget
from ui.property_sheet import PropertySheet, PropertyItem, PropertyDescriptor
from ui.script_view import ScriptView
from ui.style_utils import STYLE_TOGGLE_BUTTON, STYLE_WARNING_BUTTON
from ui.testrail_config_general_frame import TestRailGeneralSettingsFrame
from ui.ui_components import WbWindow
from ui.ui_ids import WinIds


class TestRailConfigView(WbWindow):
    TAG_NAME = WinIds.TestRailConfigView

    def on_changed_property(self, property_item: PropertyItem):
        # If anything changes we need to invalidate the projects_cache list
        self.frm_right.on_changed_property(property_item)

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
            tests_raw = client.get_tests(self.selected_run_id)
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

    def update_and_save_test_run(self):
        path = self.download_path_widget.get_folder()

        # Save a run config file with the scripts
        test_run = self.test_run
        test_run.project_name = self.selected_project
        test_run.project_id = self.selected_project_id
        test_run.test_run_name = self.selected_run
        test_run.test_run_id = self.selected_run_id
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

        encoded_key = base64.b64encode(bytes(key, "utf-8")).decode("utf-8")

        self.settings.set(GlassUiSettings.TESTRAIL_URL, url)
        self.settings.set(GlassUiSettings.TESTRAIL_USER, user)
        self.settings.set(GlassUiSettings.TESTRAIL_KEY, encoded_key)

        # Project/run tab
        self.settings.set(GlassUiSettings.TESTRAIL_PROJECT, self.selected_project)
        self.settings.set(GlassUiSettings.TESTRAIL_PROJECT_ID, self.selected_project_id)
        self.settings.set(GlassUiSettings.TESTRAIL_RUN, self.selected_run)
        self.settings.set(GlassUiSettings.TESTRAIL_RUN_ID, self.selected_run_id)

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

        warning_style = STYLE_WARNING_BUTTON
        toggle_style = STYLE_TOGGLE_BUTTON

        self.pane = ttk.Notebook(self)
        pane = self.pane

        pane.pack(fill=tk.BOTH, expand=True, padx=10, pady=(10, 0))

        # General pane =================================================================================================
        self.frm_general = TestRailGeneralSettingsFrame(pane, settings=self.settings, padding=10)

        # ----------------
        self.frm_general.pack(side=tk.TOP, fill=tk.BOTH)
        pane.add(self.frm_general, text="General")

        # Project/run pane =============================================================================================

        self.frm_right = TestRailConfigProjectRunFrame(
            pane, settings=self.settings, testrails_config_delegate_fn=self.frm_general.get_testrail_config_from_edits)

        # --------
        self.frm_right.pack(side=tk.TOP, fill=tk.X, expand=True)
        pane.add(self.frm_right, text="Project/Run")
        # -------------------------------------------------------------------------------------------------------------

        fm = self.frm_right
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
        self.selected_project = self.settings.get(GlassUiSettings.TESTRAIL_PROJECT, "")
        self.selected_project_id = self.settings.get(GlassUiSettings.TESTRAIL_PROJECT_ID, "")
        self.selected_run = self.settings.get(GlassUiSettings.TESTRAIL_RUN, "")
        self.selected_run_id = self.settings.get(GlassUiSettings.TESTRAIL_RUN_ID, "")
        self.selected_download_path = self.settings.get(GlassUiSettings.TESTRAIL_SCRIPTS_DOWNLOAD_PATH, "")

        # self.prop_project.set_value(self.selected_project)
        # self.prop_project_id.set_value(self.selected_project_id)
        # self.prop_runs.set_value(self.selected_run)
        # self.prop_run_id.set_value(self.selected_run_id)

        self.download_path_widget.set_folder(self.selected_download_path)

        # Footer =======================================================================================================
        self.button_ok = ttk.Button(self, text="OK", command=self.click_ok, default="active")
        self.button_ok.pack(side=tk.RIGHT, padx=10, pady=10)
        self.button_cancel = ttk.Button(self, text="Cancel", command=self.click_cancel)
        self.button_cancel.pack(side=tk.RIGHT, padx=10, pady=10)

        self.protocol("WM_DELETE_WINDOW", self.on_ok)


class TestRailConfigProjectRunFrame(ttk.Frame):

    def on_changed_property(self, _: PropertyItem):
        # If anything changes we need to invalidate the projects_cache list
        self.projects_cache = []

    def on_changed_project(self, prop: PropertyItem):
        """
        When the project changes, we need to update the runs list.
        """
        print("Project changed: " + prop.get_value())

        # Do we want to refresh the runs list - here or in the generate_runs?

        project_name = prop.get_value()
        if project_name != self.selected_project:
            self.selected_project = project_name

            # Clear the run list
            self.runs_cache = []
            self.raw_runs = None
            self.prop_runs.set_value("")
            self.prop_run_id.set_value(-1)

        project = find_project_by_name(self.raw_projects, project_name)
        if project:
            project_id = project.get("id")
            if project_id:
                self.selected_project_id = project_id
            else:
                self.selected_project_id = -1

            self.prop_project_id.set_value(self.selected_project_id)

            # runs = client.get_runs(project_id)
            # print("Runs: " + str(runs))

    def on_changed_runs(self, prop: PropertyItem):
        """
        When the runs change, we need to update the runs list.
        """
        run_name = prop.get_value()

        print("Runs changed: " + run_name)

        if run_name != self.selected_run:
            self.selected_run = run_name

            # Clear the run id
            self.selected_run_id = -1

            run = find_run_by_name(self.raw_runs, run_name)
            if run:
                pprint(run)
                run_id = run.get("id")
                if run_id:
                    self.selected_run_id = run_id
                    self.update_and_save_test_run()

                    # suite_id = run.get("suite_id")

                    # Test the run id
                    url, user, key = self.testrails_config_delegate()
                    client = TestRailApis(url, user, key)
                    try:
                        tests_raw = client.get_tests(self.selected_run_id)
                        print(f"Tests -------> {len(tests_raw)}")
                        pprint(tests_raw)

                    except (requests.exceptions.ConnectionError, testrail.APIError) as e:
                        print("Error: " + str(e))
                        messagebox.showerror("TestRails connection", "TestRails connection - Failed\n\n" + str(e))

            self.prop_run_id.set_value(self.selected_run_id)

    def generate_projects(self, _: PropertyItem):
        """
        Populate the project list.
        """
        if len(self.projects_cache) > 0:
            return self.projects_cache

        url, user, key = self.testrails_config_delegate()
        client = TestRailApis(url, user, key)

        try:
            self.raw_projects = client.get_projects()
            if self.raw_projects:
                for project in self.raw_projects:
                    self.projects_cache.append(project["name"])
            return self.projects_cache

        except (requests.exceptions.ConnectionError, testrail.APIError) as e:
            print("Error: " + str(e))
            messagebox.showerror("TestRails connection", "TestRails connection - Failed\n\n" + str(e))
        return []

    def generate_runs(self, _: PropertyItem):
        """
        Populate the runs list.
        """
        if len(self.runs_cache) > 0:
            return self.runs_cache

        url, user, key = self.testrails_config_delegate()
        client = TestRailApis(url, user, key)

        try:
            project_id = self.selected_project_id
            if project_id != -1:
                self.raw_runs = client.get_runs(project_id)
                if self.raw_runs:
                    self.runs_cache = []
                    for run in self.raw_runs:
                        self.runs_cache.append(run["name"])
                    return self.runs_cache
        except (requests.exceptions.ConnectionError, testrail.APIError) as e:
            print("Error: " + str(e))
            messagebox.showerror("TestRails connection", "TestRails connection - Failed\n\n" + str(e))
        return []

    """
    A frame to allow the user to select a TestRail project and run.
    """

    def __init__(self, parent, settings: GlassUiSettings, testrails_config_delegate_fn, **kwargs):
        super().__init__(parent, **kwargs)

        self.settings = settings
        self.testrails_config_delegate = testrails_config_delegate_fn

        # raw variables are json responses from TestRails
        self.raw_projects = None  # Full response to the projects REST call
        self.raw_runs = None  # Full response to the runs REST call
        self.projects_cache = []  # List of project names
        self.runs_cache = []  # List of run names

        self.selected_project = None
        self.selected_run = None
        self.selected_project_id = -1
        self.selected_run_id = -1

        fm = self

        self.proj_properties = PropertySheet(fm, padding=10, on_changed=self.on_changed_property)
        self.proj_properties.left_column_pad = (0, 10)
        projects_descriptor = PropertyDescriptor("", force_type=list,
                                                 options_generator=self.generate_projects, options_filter=True,
                                                 tip_text="The list of TestRails projects.")
        self.prop_project = self.proj_properties.add_combo("Project", value="", editable=True,
                                                           descriptor=projects_descriptor,
                                                           on_changed=self.on_changed_project)

        project_id_descriptor = PropertyDescriptor("", read_only=True, force_type=int, style="gray",
                                                   tip_text="The id of the selected project.")
        self.prop_project_id = self.proj_properties.add_label("Project id", value="", descriptor=project_id_descriptor)

        runs_descriptor = PropertyDescriptor("", force_type=list,
                                             options_generator=self.generate_runs, options_filter=True,
                                             tip_text="The list of TestRails runs for this project.")
        self.prop_runs = self.proj_properties.add_combo("Run", value="", editable=True, descriptor=runs_descriptor,
                                                        on_changed=self.on_changed_runs, v_space=10)

        run_id_descriptor = PropertyDescriptor("", read_only=True, force_type=int,
                                               tip_text="The id of the selected run.", style="gray")
        self.prop_run_id = self.proj_properties.add_label("Run id", value="", descriptor=run_id_descriptor)

        self.proj_properties.pack(side=tk.TOP, padx=10, expand=False, fill=tk.X, anchor=tk.N)
