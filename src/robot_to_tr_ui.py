import atexit
import tkinter as tk
import tkinter.messagebox
from tkinter import *
from tkinter import ttk

import urllib3

from glassuisettings import GlassUiSettings
from robot_testrails_utils import check_file_exists_and_readable
from testrail_utils import TestRailApis, get_project_and_suite_id_from_run, find_run_by_id
from ui.path_widget import PathWidget
from ui.property_sheet import PropertyItem
from ui.tk_utils import TkUtils

from ui.testrail_config_general_frame import TestRailGeneralSettingsFrame
from ui.testrail_config_project_run_frame import TestRailConfigProjectRunFrame
from ui.wbscrolledtext import WbScrolledText


# Restore project/run settings

class RobotToTrUI(tk.Toplevel):
    """
    Template UI program using Tkinter/Workbench framework.
    """

    def on_closing(self):
        """
        On app exit - check and save settings
        """
        # Use of parent centers the dialog
        if tk.messagebox.askokcancel("Quit", "Do you want to quit?", parent=self):
            # There is now an exit handler on Program (covers saving settings)
            self.root.destroy()

    @staticmethod
    def dialog_about():
        import sys
        python_version = f"Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
        tk_version = f"TkInter version {tk.TkVersion}"
        message = f"Robot output.xml to TestRails Uploader\n2025\n\n{python_version}\n{tk_version}"
        tk.messagebox.showinfo("About", message)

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
        super().__init__(master=None)
        self.settings = settings
        self.root = master

        # UI =======================================================
        self.title("Robot Results to TestRail Uploader")
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.geometry("800x400")
        self.resizable(True, True)
        self.minsize(640, 360)

        self.init_lock = True  # Prevents callbacks from firing during initialization

        # Menu ======================
        menubar = Menu(self)

        file_menu = Menu(menubar, tearoff=0)
        menu = file_menu
        menu.add_separator()
        menu.add_command(label="Exit", command=self.on_closing)
        menubar.add_cascade(label="File", menu=file_menu)

        help_menu = Menu(menubar, tearoff=0)
        menu = help_menu
        menu.add_command(label="About...", command=self.dialog_about)
        menubar.add_cascade(label="Help", menu=help_menu)

        self.config(menu=menubar)
        # Menu end ------------------

        frm_main = ttk.Frame(self, padding=10)
        frm_main.pack(side=tk.TOP, expand=True, fill=tk.BOTH)

        # PAGES =====================

        self.tab_control = ttk.Notebook(frm_main, style="BW.TNotebook", padding=10)
        tab_control = self.tab_control
        tab_control.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Pages
        self.frm_general = ttk.Frame(tab_control)
        self.frm_general.pack(fill='both', expand=True)
        tab_control.add(self.frm_general, text='1. Configure TestRails')

        self.frm_project = ttk.Frame(tab_control)
        self.frm_project.pack(fill='both', expand=True)
        tab_control.add(self.frm_project, text='2. Configure Project/Run')

        self.frm_upload = ttk.Frame(tab_control, padding=(20, 12, 20, 12))
        self.frm_upload.pack(fill='both', expand=True)
        tab_control.add(self.frm_upload, text='3. Upload Results')

        # General settings frame ======================================================================================
        frm = self.frm_general
        self.frm_testrail_config_general = TestRailGeneralSettingsFrame(frm, settings,
                                                                        on_changed=self.on_testrail_config_changed)
        self.frm_testrail_config_general.pack(side=tk.TOP, fill=tk.X, expand=False)

        # Project/run settings frame ==================================================================================
        frm = self.frm_project
        self.frm_testrail_config_project = TestRailConfigProjectRunFrame(frm, settings,
                                                                         testrails_config_delegate_fn=self.frm_testrail_config_general.get_testrail_config_from_edits,
                                                                         on_run_changed=self.on_testrail_config_changed)
        self.frm_testrail_config_project.pack(side=tk.TOP, fill=tk.X, expand=False)

        # Upload results frame ========================================================================================
        frm = self.frm_upload
        # Add a path widget to capture the path to the Robot results
        robot_output_path = self.settings.get(GlassUiSettings.ROBOT_OUTPUT_PATH, True)
        self.robot_results_path = PathWidget(frm, text="Robot results (output.xml) path:", path=robot_output_path,
                                             on_changed=self.on_robot_path_changed, select_file=True)
        self.robot_results_path.pack(side=tk.TOP, fill=tk.X, expand=False)
        # Add a scrolled text view for output
        self.output_view = WbScrolledText(frm,
                                          wrap=tk.WORD, font=("Courier", 12), height=10, width=80,
                                          state=tk.DISABLED, padding=10)
        self.output_view.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # Add a progress bar
        self.progress_bar = ttk.Progressbar(frm, orient=tk.HORIZONTAL, length=200, mode='determinate')
        self.progress_bar.pack(side=tk.TOP, fill=tk.X, expand=False, pady=(0, 10))

        # Add checkbox for renaming the outputfile
        check_value = self.settings.get(GlassUiSettings.ROBOT_OUTPUT_FILE_RENAME, True)
        self.rename_output_var = tk.BooleanVar(value=check_value)
        self.rename_output_var.trace_add("write",
                                         lambda *args: self.settings.set(GlassUiSettings.ROBOT_OUTPUT_FILE_RENAME,
                                                                         self.rename_output_var.get()))
        self.rename_output_checkbox = ttk.Checkbutton(frm,
                                                      text="Rename output file after upload (adds '_uploaded' suffix)",
                                                      variable=self.rename_output_var)
        self.rename_output_checkbox.pack(side=tk.LEFT, expand=False)

        self.upload_button = ttk.Button(frm, text="Upload Results", command=self.upload_results)
        self.upload_button.pack(side=tk.TOP, anchor=tk.E, expand=False)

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

    def print_delegate(self, *args, **kwargs):
        """
        A delegate function to print messages to the output view.
        This can be used to redirect print statements to the output view.
        """
        self.output_view.config(state=tk.NORMAL)
        self.output_view.insert(tk.END, *args, **kwargs)
        self.output_view.see(tk.END)

    def upload_progress_delegate(self, count, total, message):
        """
        A delegate function to update the progress bar during the upload process.
        """
        self.progress_bar['value'] = (count / total) * 100
        self.print_delegate(f"{message} ({count}/{total})\n")
        self.update()

    def upload_results(self):
        """
        Placeholder for the upload results logic.
        This method should handle the logic to upload Robot test results to TestRail.
        """
        self.output_view.config(state=tk.NORMAL)
        self.output_view.clear()
        self.output_view.insert(tk.END, "Uploading results...\n")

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
            tk.messagebox.showerror("Error", "Please specify the path to the Robot results (output.xml).")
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
            tk.messagebox.showerror("Error", "Please select a project and run in the TestRail configuration.")
            return

        project_id = self.frm_testrail_config_project.get_selected_project_id()
        run_id = self.frm_testrail_config_project.get_selected_run_id()
        if project_id == -1 or run_id == -1:
            tk.messagebox.showerror("Error", "Please select a valid project and run in the TestRail configuration.")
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
        if self.rename_output_var.get():
            from robot_testrails_utils import rename_output_file
            new_path = rename_output_file(robot_results_path, new_suffix="_uploaded",
                                          print_delegate=self.print_delegate)

        # For now, just a placeholder message
        self.output_view.config(state=tk.DISABLED)
        print("Results uploaded successfully!")


class Program:
    """
    Top level container for app life-cycle/tkInter.
    """

    def __init__(self):
        self.root = Tk()
        self.root.withdraw()
        TkUtils(self.root)  # Ensures service locator is populated

        self.settings = GlassUiSettings()

        self.ui = RobotToTrUI(self.root, self.settings)

        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)  # Disable SSL warnings for TestRail API

        # Exit handler - doesn't get around the Pycharm stop/restart instantly stopping program.
        atexit.register(self.exit_handler)

    def run(self):
        """
        Trigger the tk event loop.
        """
        self.ui.mainloop()

    def exit_handler(self):
        print("Exit - save settings")
        self.settings.save()


if __name__ == '__main__':
    Program().run()
