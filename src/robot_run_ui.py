import atexit
import tkinter as tk
import tkinter.messagebox
from tkinter import *
from tkinter import ttk

import urllib3

from glassuisettings import GlassUiSettings
from robot_suite_file import RobotSuiteFiles, RobotFileTestCase
from robot_testrails_utils import check_file_exists_and_readable
from testrail_utils import TestRailApis, get_project_and_suite_id_from_run, find_run_by_id
from ui.checked_tree import ScrollingCheckedTree
from ui.device_ip_selector import DeviceIpSelector
from ui.device_presets_view import DevicePresetsView
from ui.path_widget import PathWidget
from ui.property_sheet import PropertyItem
from ui.tk_utils import TkUtils

from ui.testrail_config_general_frame import TestRailGeneralSettingsFrame
from ui.testrail_config_project_run_frame import TestRailConfigProjectRunFrame
from ui.wbscrolledtext import WbScrolledText


# Restore project/run settings

class RobotRunUI(tk.Toplevel):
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
        message = f"Robot Runner\n2025\n\n{python_version}\n{tk_version}"
        tk.messagebox.showinfo("About", message)

    def on_robot_path_changed(self, prop_item: PropertyItem):
        """
        Callback for when the TestRail configuration changes.
        This can be used to update the settings or trigger other actions.
        """
        print("Path changed")
        folder = self.robot_results_path.get_folder()
        print(f"Robot results path changed to: {folder}")
        self.settings.set(GlassUiSettings.ROBOT_SCRIPTS_PATH, self.robot_results_path.get_folder())
        self.settings.save()

        # Refresh the tree with the new folder
        if folder:
            self.refresh_tree(folder)

    def refresh_tree(self, folder=None):
        # Clear the current tree
        self.test_tree.clear()

        self.robot_files.clear()
        self.robot_files.load_files(folder)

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

    def tree_item_clicked(self, iid):
        """
        Callback for when a tree item is on_clicked.
        This can be used to handle item selection and display related information.
        """
        print(f"Tree item on_clicked: {iid}")
        self.test_tree.toggle(iid)
        self.test_tree.treeview.selection_set([iid])
        selected_items = self.test_tree.treeview.get_selected_items()
        print(f"Selected items: {selected_items}")

        # Display the text of the on_clicked item in the output view
        item = self.test_tree.get_object_by_id(iid)
        if item is None:
            self.print_delegate(f"Item with iid '{iid}' not found in the tree.\n")
            return

        command = self.generate_robot_command(self.robot_results_path.get_folder())
        # self.print_delegate(f"Item text: {item}\n")
        self.print_delegate(f"{command}\n")

    def generate_robot_command(self, output_folder: str):
        """
        Generate the command to run Robot Framework tests.
        :param output_folder: The folder where the output files will be saved.
        :return: The command string to run Robot Framework.

        robot -d Results -V vars_rw.py -L DEBUG -b debug.txt -t "A test that fails"  cherry_telemetry.robot
        -v --variable name:value
        """
        selected_items = self.test_tree.treeview.get_selected_items()
        suite = None
        tests = []
        for item in selected_items:
            obj = self.test_tree.get_object_by_id(item)
            if isinstance(obj, RobotSuiteFiles):
                suite = obj
            elif isinstance(obj, RobotFileTestCase):
                tests.append(obj)

        tests_text = ""
        if tests:
            tests_text = " -t " + " -t ".join([test.name for test in tests])

        robot_command = f"robot -d {output_folder} -V vars_rw.py -v HOST:{self.device_selector.llama.ip} {tests_text} {suite}.robot"

        return robot_command

    def __init__(self, master=None, settings=None):
        super().__init__(master=None)
        self.settings = settings
        self.root = master

        self.robot_files = RobotSuiteFiles()  # Holds RobotSuiteFile objects

        # UI =======================================================
        self.title("Robot Runner")
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.geometry("600x400")
        self.resizable(True, True)
        self.minsize(500, 360)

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

        # Upload results frame ========================================================================================
        frm = frm_main

        from llama_device import LlamaDevice
        self.llama = LlamaDevice(self.settings.ip, vpn_check=False)
        self.device_selector = DeviceIpSelector(frm_main, self.root, self.settings, self.llama)
        self.device_selector.pack(side=tk.TOP, expand=False)

        # Add a path widget to capture the path to the Robot results
        robot_scripts_folder__path = self.settings.get(GlassUiSettings.ROBOT_SCRIPTS_PATH, True)
        self.robot_results_path = PathWidget(frm, text="Robot scripts folder:", path=robot_scripts_folder__path,
                                             on_changed=self.on_robot_path_changed, select_file=False)
        self.robot_results_path.pack(side=tk.TOP, fill=tk.X, expand=False)

        self.test_tree = ScrollingCheckedTree(frm, height=2, on_clicked=self.tree_item_clicked)
        self.test_tree.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # Add a scrolled text view for output
        self.output_view = WbScrolledText(frm,
                                          wrap=tk.WORD, font=("Courier", 12), height=6, width=80,
                                          state=tk.DISABLED, padding=(0, 10, 0, 10))
        self.output_view.pack(side=tk.TOP, fill=tk.BOTH, expand=False)

        self.upload_button = ttk.Button(frm, text="Run Selected", command=self.upload_results, default="active")
        self.upload_button.pack(side=tk.TOP, anchor=tk.E, expand=False)

        self.init_lock = False  # Allow callbacks to fire after initialization

    def print_delegate(self, *args, **kwargs):
        """
        A delegate function to print messages to the output view.
        This can be used to redirect print statements to the output view.
        """
        self.output_view.config(state=tk.NORMAL)
        self.output_view.insert(tk.END, *args, **kwargs)
        self.output_view.see(tk.END)

    def upload_results(self):
        """
        Placeholder for the upload results logic.
        This method should handle the logic to upload Robot test results to TestRail.
        """
        self.output_view.config(state=tk.NORMAL)
        self.output_view.clear()
        self.output_view.insert(tk.END, "Uploading results...\n")

        # Get the path to the Robot results
        robot_results_path = self.robot_results_path.get_folder()
        if not robot_results_path:
            tk.messagebox.showerror("Error", "Please specify the path to the Robot scripts folder.")
            return

        # If readable
        if not check_file_exists_and_readable(robot_results_path, self.print_delegate):
            return

        # Load the Robot test results
        from robot_utils import RobotTestOutputResults
        test_results = RobotTestOutputResults.from_xml_file(robot_results_path)
        test_result_cases = test_results.get_all_test_cases()
        if not test_result_cases:
            self.print_delegate("No test cases found in the Robot results.\n")
            return
        self.print_delegate(f"Loaded {len(test_result_cases)} test cases from Robot results.\n")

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

        self.settings = GlassUiSettings.get_default()

        self.ui = RobotRunUI(self.root, self.settings)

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
