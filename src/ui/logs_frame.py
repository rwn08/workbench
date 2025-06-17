import sys
import os.path
import tkinter
import tkinter as tk
from tkinter import ttk, messagebox

from .path_widget import PathWidget
from file_utils import delete_folder_contents
from archive_utils import make_tarfile_simple
from .style_utils import STYLE_WARNING_BUTTON
from .tooltip import Tooltip
from .wbscrolledtext import WbScrolledText


class LogsFrame(ttk.Frame):
    """
    The Manage Logs tab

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
        result = self.llama.logs_list()
        self.update_output(result.get_text())

    def folder_empty_or_overwrite_check(self, path):
        """
        Ensure that the folder:
        1. Exists
        2. Is empty or that the user has opted to overwrite it.

        @return True if the download should continue. False = stop
        """
        if not path:
            messagebox.showerror("Logs path empty", "Logs path is empty. Enter a path to enable log downloads.")
            return False

        if os.path.exists(path):
            dirs = os.listdir(path)

            # Warn if not empty
            if dirs:
                if messagebox.askyesno("Folder not empty", "Folder not empty. Do you want to replace the contents?"):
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
        dir_path = self.text_path.get_folder()
        folder = self.glass_frame.get_folder_name()
        path = os.path.join(dir_path, folder)

        if self.folder_empty_or_overwrite_check(path):
            result = self.llama.logs_copy(local_target=path, line_handler=self.async_line_update)
            self.update_output(result.get_text())

    def click_live_delete(self):
        print("click_live_delete  ")
        self.llama.cherry_logs_delete()

    def click_live_list(self):
        print("click_live_list  ")
        result = self.llama.cherry_logs_list()
        self.update_output(result.get_text())

    def click_live_download(self):
        """
        Download Cherry logs
        """
        print("click_live_download  ")
        dir_path = self.text_path.get_folder()
        folder = self.live_frame.get_folder_name()
        path = os.path.join(dir_path, folder)

        if self.folder_empty_or_overwrite_check(path):
            result = self.llama.cherry_logs_copy(local_target=path, line_handler=self.async_line_update)
            self.update_output(result.get_text())

    def click_download_all_logs(self):
        """
        Download both Cherry and Llama logs

        We can't fail fast on these calls - they are independent, so shouldn't ignore live upon glass failure
        """
        print("chick_download_all_logs  ")

        self.click_glass_download()
        self.click_live_download()

    def on_logs_path_changed(self, path):
        if not path:
            return
        self.settings.set(self.settings.LOGS_PATH, path)

    def click_glass_restart(self):
        print("click_glass_restart  ")
        result = self.llama.restart()
        self.update_output("Restarting Glass... ")
        self.async_line_update(str(result.get_friendly_result()))

    def click_live_restart(self):
        print("click_live_restart  ")
        result = self.llama.cherry_restart()
        self.update_output("Restarting Cherry... ")
        self.async_line_update(str(result.get_friendly_result()))

    def click_glass_zip(self):
        print("click_glass_zip  ")
        import gzip
        # FIXME: Implement MAC address and log start time
        dir_root_path = self.text_path.get_folder()
        folder_name = self.glass_frame.get_folder_name()
        folder_full_path = os.path.join(dir_root_path, folder_name)
        # D452EEFFDC55_Logs_08-08-23-10-19AM.tgz
        tgz_file = "llama_" + ".tgz"
        tgz_full_path = os.path.join(dir_root_path, tgz_file)
        self.update_output("Writing: " + tgz_file + "\n")
        result = make_tarfile_simple(tgz_full_path, folder_full_path)
        self.async_line_update(result)

    def click_live_zip(self):
        print("click_live_zip  ")
        import gzip
        # FIXME: Implement MAC address and log start time
        dir_root_path = self.text_path.get_folder()
        folder_name = self.live_frame.get_folder_name()
        folder_full_path = os.path.join(dir_root_path, folder_name)
        # D452EEFFDC55_Logs_08-08-23-10-19AM.tgz
        tgz_file = "cherry_" + ".tgz"
        tgz_full_path = os.path.join(dir_root_path, tgz_file)
        self.update_output("Writing: " + tgz_file + "\n")
        result = make_tarfile_simple(tgz_full_path, folder_full_path)
        self.async_line_update(result)

    def click_open_folder(self):
        """
        Open folder button to start Explorer/Finder in the logs folder.

        Some documentation here, but startfile is Windows only.
        https://docs.python.org/3.6/library/os.html#os.startfile
        os.startfile(path, None)  # Ouch Windows ONLY!
        """
        print("click_open_folder  ")
        path = self.text_path.get_folder()
        os.system("open '" + path + "'")

    def __init__(self, parent, llama, settings):
        super().__init__(parent, borderwidth=1, padding=10)
        self.llama = llama
        self.settings = settings

        logs_path = settings.get(settings.LOGS_PATH, default="")
        logs_folder_glass = settings.get(settings.LOGS_FOLDER_NAME_LLAMA, default="llama")
        logs_folder_live = settings.get(settings.LOGS_FOLDER_NAME_CHERRY, default="cherry")

        self.text_path = PathWidget(self, "Logs download path", path=logs_path)
        self.text_path.on_changed = self.on_logs_path_changed
        self.text_path.pack(side=tk.TOP, pady=(0, 10), fill=tk.X)

        left = ttk.Frame(self)
        left.pack(side=tk.LEFT, anchor=tk.NW)

        open_folder = ttk.Button(left, text="Open log folder...", command=self.click_open_folder)
        open_folder.pack(side=tk.TOP)

        self.glass_frame = LogOpsFrame(left, settings=settings, text="Glass",
                                       fn_list=self.click_glass_list,
                                       fn_delete=self.click_glass_delete,
                                       fn_download=self.click_glass_download,
                                       fn_restart=self.click_glass_restart,
                                       fn_zip=self.click_glass_zip,
                                       setting_key_folder_name=settings.LOGS_FOLDER_NAME_LLAMA)
        self.glass_frame.pack(side=tk.TOP, pady=10)
        self.live_frame = LogOpsFrame(left, settings=settings, text="Live",
                                      fn_list=self.click_live_list,
                                      fn_delete=self.click_live_delete,
                                      fn_download=self.click_live_download,
                                      fn_restart=self.click_live_restart,
                                      fn_zip=self.click_live_zip,
                                      setting_key_folder_name=settings.LOGS_FOLDER_NAME_CHERRY)
        self.live_frame.pack(side=tk.TOP)

        bt_download_all = ttk.Button(left, text="Download both Glass and Live logs",
                                     command=self.click_download_all_logs, default="active")
        bt_download_all.pack(side=tk.TOP, fill=tk.X, pady=(10, 0), ipady=10)

        self.text_output = WbScrolledText(self, width=120, height=20)
        self.text_output.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=(10, 0))


class LogOpsFrame(ttk.LabelFrame):

    def __init__(self, master, settings, fn_list, fn_delete, fn_download, fn_restart, fn_zip, setting_key_folder_name,
                 padding=10, **kwargs):
        super().__init__(master, padding=padding, **kwargs)
        self.settings = settings

        self.settings_key_folder_name = setting_key_folder_name
        logs_folder_name = settings.get(setting_key_folder_name)

        warning_style = STYLE_WARNING_BUTTON

        self.fn_list = fn_list
        self.fn_delete = fn_delete
        self.fn_restart = fn_restart
        self.fn_download = fn_download
        self.fn_zip = fn_zip

        self.folder_name = tk.StringVar(value=logs_folder_name)
        lb_folder_name = ttk.Label(self, text="Download folder name")
        lb_folder_name.grid(column=0, row=2, padx=(0, 5))
        text_folder_name = ttk.Entry(self, textvariable=self.folder_name)
        text_folder_name.grid(column=1, row=2, columnspan=2)
        self.folder_name.trace_add("write", lambda name, index, mode, sv=self.folder_name: self.on_text_changed(sv))

        delete_logs = ttk.Button(self, text="Delete", command=self.fn_delete, style=warning_style)
        Tooltip(delete_logs, text="Deletes logs from the device. Afterwards a restart device is recommended.")

        delete_logs.grid(column=0, row=0, padx=(0, 20), sticky=tk.EW)
        list_logs = ttk.Button(self, text="List", command=self.fn_list)
        list_logs.grid(column=2, row=0, sticky=tk.EW)

        bt_restart = ttk.Button(self, text="Restart", command=self.fn_restart)
        bt_restart.grid(column=0, row=1, columnspan=3, sticky=tk.EW, pady=10)

        download_logs = ttk.Button(self, text="Download", command=self.fn_download)
        download_logs.grid(column=3, row=2, padx=(10, 0), ipady=5, pady=5)

        zip_logs = ttk.Button(self, text="Archive folder to .tgz", command=self.fn_zip)
        zip_logs.grid(column=1, row=3, columnspan=3, sticky=tk.EW, ipady=5)

    def on_text_changed(self, str_var):
        """
        Fired every time the text is edited
        """
        val = str_var.get()
        print("on_text_changed: " + val)
        self.settings.set(self.settings_key_folder_name, val)

    def get_folder_name(self):
        return self.folder_name.get()
