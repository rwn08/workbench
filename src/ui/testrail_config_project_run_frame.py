import tkinter as tk
from pprint import pprint
from tkinter import ttk, messagebox

import requests

import string_utils
import testrail
from glassuisettings import GlassUiSettings
from testrail_utils import find_project_by_name, find_run_by_name, TestRailApis
from ui.property_sheet import PropertyItem, PropertySheet, PropertyDescriptor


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
                    self.prop_run_id.set_value(self.selected_run_id)

                    if self._on_run_changed:
                        self._on_run_changed()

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

    def generate_projects(self, _: PropertyItem or None):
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
        print("Generating runs for project: " + str(self.selected_project_id))
        if len(self.runs_cache) > 0:
            return self.runs_cache

        url, user, key = self.testrails_config_delegate()
        client = TestRailApis(url, user, key)

        try:
            project_id = self.selected_project_id

            if project_id == -1 and self.selected_project:
                if not self.raw_projects:
                    # If we don't have the projects loaded, load them
                    self.generate_projects(None)

                # If we have a project selected, find its id
                project = find_project_by_name(self.raw_projects, self.selected_project)
                if project:
                    project_id = project.get("id", -1)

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

    def set_selected_project(self, project_name: str):
        """
        Set the selected project by name.
        """
        self.prop_project.set_value(project_name)

    def set_selected_project_id(self, project_id: int):
        self.prop_project_id.set_value(project_id)

    def set_selected_run(self, run_name: str):
        """
        Set the selected run by name.
        """
        self.prop_runs.set_value(run_name)

    def set_selected_run_id(self, run_id: int):
        """
        Set the selected run by id.
        """
        self.prop_run_id.set_value(run_id)

    def get_selected_project(self) -> str:
        """
        Get the currently selected project name.
        """
        return self.prop_project.get_value()

    def get_selected_run(self) -> str:
        """
        Get the currently selected run name.
        """
        return self.prop_runs.get_value()

    def get_selected_project_id(self) -> int:
        """
        Get the currently selected project id.
        """
        return string_utils.to_int(self.prop_project_id.get_value())

    def get_selected_run_id(self) -> int:
        """
        Get the currently selected run id.
        """
        return string_utils.to_int(self.prop_run_id.get_value())

    """
    A frame to allow the user to select a TestRail project and run.
    """

    def __init__(self, parent, settings: GlassUiSettings, testrails_config_delegate_fn, on_run_changed=None, **kwargs):
        super().__init__(parent, **kwargs)

        self.settings = settings
        self.testrails_config_delegate = testrails_config_delegate_fn
        self._on_run_changed = on_run_changed

        # raw variables are json responses from TestRails
        self.raw_projects = None  # Full response to the projects REST call
        self.raw_runs = None  # Full response to the runs REST call
        self.projects_cache = []  # List of project names
        self.runs_cache = []  # List of run names

        # These are the currently selected project and run - the properties will update these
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
