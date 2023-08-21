import os.path
import tkinter
import tkinter as tk
from tkinter import LabelFrame, ttk

from .path_widget import PathWidget


class LogsFrame(ttk.Frame):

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

    def delete_folder_contents(self, path):
        """
        TODO: refactor - move to general utility
        https://stackoverflow.com/questions/185936/how-to-delete-the-contents-of-a-folder
        """
        import os
        import shutil

        for root, dirs, files in os.walk(path):
            for f in files:
                os.unlink(os.path.join(root, f))
            for d in dirs:
                shutil.rmtree(os.path.join(root, d))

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
                    self.delete_folder_contents(path)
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
        # FIXME: Cherry restart

        # self.llama.cherry_logs_delete()


    def __init__(self, parent, llama, settings):
        super().__init__(parent, borderwidth=1, padding=10)
        self.llama = llama
        self.settings = settings

        logs_path = settings.get(settings.LOGS_PATH, default="")

        self.text_path = PathWidget(self, "Logs path", path=logs_path)
        self.text_path.on_changed = self.on_logs_path_changed
        self.text_path.grid(column=0, row=0, columnspan=5)

        self.text_output = tkinter.Text(self, width=120, height=20)
        self.text_output.grid(column=4, row=1, rowspan=4)

        ttk.Label(self, text="Glass").grid(column=0, row=2, sticky=tk.W)
        ttk.Label(self, text="Live").grid(column=0, row=4, sticky=tk.W)

        # TODO: Refactor styles globally
        style = ttk.Style()
        # style.configure("BW.TNotebook", foreground="black", background="blue")
        style.configure("Warning.TButton", foreground="red")

        glass_delete_logs = ttk.Button(self, text="Delete", command=self.click_glass_delete, style="Warning.TButton")
        glass_delete_logs.grid(column=1, row=2)
        glass_list_logs = ttk.Button(self, text="List", command=self.click_glass_list)
        glass_list_logs.grid(column=2, row=2)
        live_delete_logs = ttk.Button(self, text="Delete", command=self.click_live_delete, style="Warning.TButton")
        live_delete_logs.grid(column=1, row=4)
        live_list_logs = ttk.Button(self, text="List", command=self.click_live_list)
        live_list_logs.grid(column=2, row=4)

        glass_download_logs = ttk.Button(self, text="Download", command=self.click_glass_download)
        glass_download_logs.grid(column=3, row=2)
        live_download_logs = ttk.Button(self, text="Download", command=self.click_live_download)
        live_download_logs.grid(column=3, row=4)

        glass_restart = ttk.Button(self, text="Restart", command=self.click_glass_restart)
        glass_restart.grid(column=1, row=3)
        live_restart = ttk.Button(self, text="Restart", command=self.click_live_restart)
        live_restart.grid(column=1, row=5)


        # vdb_frame.grid(column=0, row=2, columnspan=3, pady=10, sticky=tk.W + tk.E)  # Pad is outer
        # vdb_frame.columnconfigure(0, weight=2)
