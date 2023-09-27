import os.path
import tkinter
import tkinter as tk
from tkinter import ttk

from .path_widget import PathWidget
from file_utils import delete_folder_contents


class LogsFrame(ttk.Frame):
    """

    """

    def update_output(self, text):
        self.text_output.delete(1.0, tk.END)
        self.text_output.insert(1.0, text)

    def async_line_update(self, line):
        """
        This is the callback fn for the log download (async) functions as debug lines appear from STDOUT we echo them.
        """
        non_cr_line = line.replace('\n', '')
        print(non_cr_line)
        self.text_output.insert(tk.END, line)
        self.text_output.see(tk.END)
        self.text_output.update()

    def click_glass_delete(self):
        print("click_glass_delete  ")
        self.llama.logs_delete()

    def click_glass_list(self):
        print("click_glass_list  ")
        logs = self.llama.logs_list()
        logs = "".join(logs)
        self.update_output(logs)

    def folder_empty_or_overwrite_check(self, path):
        """
        Ensure that the folder:
        1. Exists
        2. Is empty or that the user has opted to overwrite it.
        """
        if os.path.exists(path):
            dirs = os.listdir(path)

            # Warn if not empty
            if dirs:
                if tk.messagebox.askyesno("Folder not empty", "Folder not empty. Do you want to replace the contents?"):
                    delete_folder_contents(path)
                else:
                    return False
        else:
            # Create (recursively if needed)
            os.makedirs(path)

        return True

    def click_glass_download(self):
        """
        Download Llama logs
        """
        print("click_glass_download  ")
        path = self.text_path.get_folder()
        path = os.path.join(path, "llama")

        if self.folder_empty_or_overwrite_check(path):
            logs = self.llama.logs_copy(local_target=path, line_handler=self.async_line_update)
            logs = "".join(logs)
            self.update_output(logs)

    def click_live_delete(self):
        print("click_live_delete  ")
        self.llama.cherry_logs_delete()

    def click_live_list(self):
        print("click_live_list  ")
        logs = self.llama.cherry_logs_list()
        logs = "".join(logs)
        self.update_output(logs)

    def click_live_download(self):
        """
        Download Cherry logs
        """
        print("click_live_download  ")
        path = self.text_path.get_folder()
        path = os.path.join(path, "cherry")

        if self.folder_empty_or_overwrite_check(path):
            logs = self.llama.cherry_logs_copy(local_target=path, line_handler=self.async_line_update)
            logs = "".join(logs)
            self.update_output(logs)

    def on_logs_path_changed(self, path):
        if not path:
            return
        self.settings.set(self.settings.LOGS_PATH, path)

    def click_glass_restart(self):
        print("click_glass_restart  ")
        self.llama.restart()

    def click_live_restart(self):
        print("click_live_restart  ")
        self.llama.cherry_restart()

    def click_open_folder(self):
        """
        Open folder button to start Explorer/Finder in the logs folder.

        Some documentation here, but startfile is Windows only.
        https://docs.python.org/3.6/library/os.html#os.startfile
        os.startfile(path, None)  # Ouch Windows ONLY!
        """
        print("click_open_folder  ")
        path = self.text_path.get_folder()
        os.system("open " + path)

    def __init__(self, parent, llama, settings):
        super().__init__(parent, borderwidth=1, padding=10)
        self.llama = llama
        self.settings = settings

        logs_path = settings.get(settings.LOGS_PATH, default="")

        self.text_path = PathWidget(self, "Logs path", path=logs_path)
        self.text_path.on_changed = self.on_logs_path_changed
        self.text_path.grid(column=0, row=0, columnspan=5, pady=(0, 10), sticky=tk.EW)

        open_folder = ttk.Button(self, text="Open log folder...", command=self.click_open_folder)
        open_folder.grid(column=0, row=1, columnspan=2)

        self.text_output = tkinter.Text(self, width=120, height=20)
        self.text_output.grid(column=4, row=1, rowspan=4)

        warning_style = settings.STYLE_WARNING_BUTTON

        glass_frame = LogOpsFrame(self, settings=settings, text="Glass",
                                  fn_list=self.click_glass_list,
                                  fn_delete=self.click_glass_delete,
                                  fn_download=self.click_glass_download,
                                  fn_restart=self.click_glass_restart)
        glass_frame.grid(column=0, row=2)
        live_frame = LogOpsFrame(self, settings=settings, text="Live",
                                 fn_list=self.click_live_list,
                                 fn_delete=self.click_live_delete,
                                 fn_download=self.click_live_download,
                                 fn_restart=self.click_live_restart)
        live_frame.grid(column=0, row=3)


        self.columnconfigure(1, weight=2)


class LogOpsFrame(ttk.LabelFrame):

    def __init__(self, master, settings, fn_list, fn_delete, fn_download, fn_restart, padding=10, **kwargs):
        super().__init__(master, padding=padding, **kwargs)
        self.settings = settings

        warning_style = settings.STYLE_WARNING_BUTTON

        self.fn_list = fn_list
        self.fn_delete = fn_delete
        self.fn_restart = fn_restart
        self.fn_download = fn_download

        delete_logs = ttk.Button(self, text="Delete", command=self.fn_delete, style=warning_style)
        delete_logs.grid(column=0, row=0, padx=(0, 20))
        list_logs = ttk.Button(self, text="List", command=self.fn_list)
        list_logs.grid(column=2, row=0)

        download_logs = ttk.Button(self, text="Download", command=self.fn_download)
        download_logs.grid(column=3, row=0, padx=(10, 0))

        bt_restart = ttk.Button(self, text="Restart", command=self.fn_restart)
        bt_restart.grid(column=0, row=1, columnspan=3, sticky=tk.EW)
