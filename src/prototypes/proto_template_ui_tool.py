import atexit
import tkinter as tk
import tkinter.messagebox
from tkinter import *
from tkinter import ttk

import llama_device as ll
from glassuisettings import GlassUiSettings
from ui.tk_utils import TkUtils


class TemplateUI:
    """
    Template UI program using Tkinter/Workbench framework.
    """

    def on_closing(self):
        """
        On app exit - check and save settings
        """
        # Use of parent centers the dialog
        if tk.messagebox.askokcancel("Quit", "Do you want to quit?", parent=self.root):
            # There is now an exit handler on Program (covers saving settings)
            self.root.destroy()

    @staticmethod
    def dialog_about():
        import sys
        python_version = f"Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
        tk_version = f"TkInter version {tk.TkVersion}"
        message = f"Template App\n2025\n\n{python_version}\n{tk_version}"
        tk.messagebox.showinfo("About", message)

    def __init__(self, settings, root, llama):
        self.settings = settings
        self.root = root
        self.llama = llama

        # UI =======================================================
        root.title("Template App")
        root.protocol("WM_DELETE_WINDOW", self.on_closing)
        root.geometry("800x600")

        # Menu ======================
        menubar = Menu(root)

        file_menu = Menu(menubar, tearoff=0)
        menu = file_menu
        menu.add_separator()
        menu.add_command(label="Exit", command=self.on_closing)
        menubar.add_cascade(label="File", menu=file_menu)

        example_menu = Menu(menubar, tearoff=0)
        menu = example_menu
        menu.add_command(label="Dummy1", command=self.dialog_about)
        menu.add_command(label="Dummy2", command=self.dialog_about)
        menubar.add_cascade(label="Example", menu=example_menu)

        help_menu = Menu(menubar, tearoff=0)
        menu = help_menu
        menu.add_command(label="About...", command=self.dialog_about)
        menubar.add_cascade(label="Help", menu=help_menu)

        root.config(menu=menubar)

        frm_main = ttk.Frame(root, padding=10)
        frm_main.pack(side=tk.TOP, expand=True, fill=tk.BOTH)
        # Menu end ------------------

        # PAGES =====================

        tab_control = ttk.Notebook(frm_main, style="BW.TNotebook", padding=10)
        self.tab_control = tab_control

        # Example frame
        frm_example = ttk.Frame(tab_control)
        self.frm_device = frm_example  # persist a ref, so we can switch tabs

        frm_example.pack(fill='both', expand=True)

        tab_control.add(frm_example, text='Example frame')

        tab_control.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)


class Program:
    """
    Top level container for app life-cycle/tkInter.
    """

    def __init__(self):
        self.root = Tk()
        TkUtils(self.root)  # Ensures service locator is populated

        # Optional tie-in the settings and create a LlamaDevice instance.
        self.settings = GlassUiSettings()
        self.llama = ll.LlamaDevice(self.settings.ip, vpn_check=False)

        self.template_ui = TemplateUI(self.settings, self.root, self.llama)

        # Exit handler - doesn't get around the Pycharm stop/restart instantly stopping program.
        atexit.register(self.exit_handler)

    def run(self):
        """
        Trigger the tk event loop.
        """
        self.root.mainloop()

    def exit_handler(self):
        print("Exit - save settings")
        self.settings.save()


if __name__ == '__main__':
    Program().run()
