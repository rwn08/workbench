import atexit
import os
import tkinter as tk
import tkinter.messagebox
from tkinter import *
from tkinter import ttk

import urllib3
from PIL import ImageTk

import file_utils
import image_utils
from glassuisettings import GlassUiSettings
from robot_suite_file import RobotSuiteFiles, RobotFileTestCase
from ui.checked_tree import ScrollingCheckedTree
from ui.device_ip_selector import DeviceIpSelector
from ui.path_widget import PathWidget
from ui.property_sheet import PropertyItem
from ui.style_utils import UiPalette
from ui.tk_ui_utils import update_treeview_item_tags, tk_fixed_treeview_setup
from ui.tk_utils import TkUtils
from ui.ui_components import WbPanedWindow
from ui.wbscrolledtext import WbScrolledText


# XXX: Run command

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

    def on_robot_path_changed(self, _prop_item: PropertyItem):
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

        self.test_tree.treeview.tag_configure("dim", foreground='grey')
        accent_col = TkUtils.default_palette_text_to_color(UiPalette.ColorNames.ACCENT1)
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
                    update_treeview_item_tags(self.test_tree.treeview, iid, "dim")
                else:
                    update_treeview_item_tags(self.test_tree.treeview, iid, "accent")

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

        command = self.generate_robot_command(self.robot_results_path.get_folder())
        # self.print_delegate(f"Item text: {item}\n")
        self.print_clear()
        self.print_delegate(f"{command}\n")

    def generate_robot_command(self, output_folder: str):
        """
        Generate the command to run Robot Framework tests.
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

        robot_command = f"robot -d {output_folder} -v WORKBENCH_PATH:{source_path} -v HOST:{self.device_selector.llama.ip} {tests_text} {suites_text}"

        return robot_command

    def __init__(self, master=None, settings=None):
        super().__init__(master=None)
        self.settings = settings
        self.root = master

        self.robot_files = RobotSuiteFiles()  # Holds RobotSuiteFile objects

        # UI =======================================================
        self.title("Robot Runner")
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.geometry("1000x800")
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

        # Header ========================================================================================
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

        # self.frm_bottom = ttk.Frame(frm)
        # self.frm_bottom.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # Vertical split ===================================================================================
        pane = WbPanedWindow(frm, orient=tk.VERTICAL)
        pane.pack(side=tk.TOP, fill=tk.BOTH, expand=True, pady=(10, 10), padx=(10, 10))
        self.v_pane = pane

        # Horizontal split ===================================================================================
        pane = WbPanedWindow(self.v_pane, orient=tk.HORIZONTAL)
        pane.pack(side=tk.TOP, fill=tk.BOTH, expand=True, pady=(0, 0), padx=(0, 0))
        self.h_pane = pane
        self.v_pane.add(pane, weight=4)

        self.test_tree = ScrollingCheckedTree(pane, height=2, on_clicked=self.tree_item_clicked,
                                              on_checked_changed=self.tree_check_toggled_handler, selectmode="browse")
        self.test_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        img = TkUtils.image_from_cache("square_empty16.png")
        img2 = TkUtils.image_from_cache("square_tick16.png")
        img3 = TkUtils.image_from_cache("square_inset16.png")

        # The images fill their bounds so add some padding to the right to space them out from the text
        img = image_utils.add_padding(img, right=6, color="#fff0")
        img2 = image_utils.add_padding(img2, right=6, color="#fff0")
        img3 = image_utils.add_padding(img3, right=6, color="#fff0")
        unchecked = ImageTk.PhotoImage(img)
        checked = ImageTk.PhotoImage(img2)
        semi = ImageTk.PhotoImage(img3)
        tree: ScrollingCheckedTree = self.test_tree
        tree.set_images(unchecked_image=unchecked, checked_image=checked, semi_checked_image=semi)

        pane.add(self.test_tree, weight=4)

        # Right pane ===================================================================================
        self.detail_view = WbScrolledText(pane,
                                          wrap=tk.WORD, font=("Courier", 12), height=6, width=50,
                                          state=tk.DISABLED, padding=(0, 10, 0, 10))
        self.detail_view.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        pane.add(self.detail_view, weight=1)

        # Bottom pane ===================================================================================
        pane = self.v_pane

        frm = ttk.Frame(pane, padding=(0, 1, 0, 0))
        frm.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # Add a scrolled text view for output
        self.output_view = WbScrolledText(frm,
                                          wrap=tk.WORD, font=("Courier", 12), height=6, width=80,
                                          state=tk.DISABLED, padding=(0, 10, 0, 10))
        self.output_view.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        self.upload_button = ttk.Button(frm, text="Copy", command=self.click_copy)
        self.upload_button.pack(side=tk.LEFT, anchor=tk.W, expand=False)

        self.upload_button = ttk.Button(frm, text="Run Selected", command=self.click_run, default="active")
        self.upload_button.pack(side=tk.TOP, anchor=tk.E, expand=False)

        pane.add(frm, weight=1)

        self.init_lock = False  # Allow callbacks to fire after initialization

    def print_delegate(self, *args, **kwargs):
        """
        A delegate function to print messages to the output view.
        This can be used to redirect print statements to the output view.
        """
        self.output_view.config(state=tk.NORMAL)
        self.output_view.insert(tk.END, *args, **kwargs)
        self.output_view.see(tk.END)

    def print_clear(self):
        """
        Clear the output view.
        """
        self.output_view.config(state=tk.NORMAL)
        self.output_view.delete(1.0, tk.END)
        self.output_view.config(state=tk.DISABLED)

    def click_run(self):
        """
        """
        print("Run!")

    def click_copy(self):
        """
        Copy the command to the clipboard.
        """
        command = self.generate_robot_command(self.robot_results_path.get_folder())
        self.clipboard_clear()
        self.clipboard_append(command)
        self.print_delegate(f"Command copied to clipboard.\n")


class Program:
    """
    Top level container for app life-cycle/tkInter.
    """

    def __init__(self):
        self.root = Tk()
        self.root.withdraw()
        TkUtils(self.root)  # Ensures service locator is populated

        tk_fixed_treeview_setup()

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
