import os.path
import tkinter
import tkinter as tk
import webbrowser
from datetime import datetime, timedelta
from tkinter import LabelFrame, ttk

from .path_widget import PathWidget
import logtools.log_file_llama as lt_llama


class ProcessLogsFrame(ttk.Frame):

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

    def click_glass_import(self):
        print("click_glass_import")

        os.chdir(path=self.text_path.get_folder())
        self.llama_logs = lt_llama.combine_logs()
        summary = self.llama_logs.summary(deep=False)

        # FIXME: Test code
        modules = self.llama_logs.evaluate_values("module")

        summary = summary + "\n".join(modules)

        self.update_output(summary)



        print(summary)

    def click_glass_export_merged(self):
        print("click_glass_export_merged")

        # FIXME: Better resolution of working folder
        path = self.text_path.get_folder()

        master = self.llama_logs

        master.update_time_span()
        master.summary(deep=False)
        interval = timedelta(seconds=1)
        path_html = os.path.join(path, "log_llama.html")
        path_log = os.path.join(path, "log_combined.log")
        master.export_as_html(path_html, interval)
        master.export_as_mw(path_log)

    def click_view_in_browser(self):
        print("click_glass_view_merged")

        # FIXME: Better resolution of working folder
        path = self.text_path.get_folder()

        path_html = os.path.join(path, "log_llama.html")
        webbrowser.open_new_tab("file://" + path_html)

    def click_filter_modules(self):
        module_name = self.module_entry.get()

        lines = []
        for line in self.llama_logs.items:
            if line.items.get("module") == module_name:
                lines.append(line.raw)

        text = "\n".join(lines)
        self.text_modules.delete(1.0, tk.END)
        self.text_modules.insert(1.0, text)

    def on_logs_path_changed(self, path):
        if not path:
            return
        self.settings.set(self.settings.PROCESS_LOGS_PATH, path)

    def __init__(self, parent, llama, settings):
        super().__init__(parent, borderwidth=1, padding=10)
        self.llama_logs = None
        self.llama = llama
        self.settings = settings

        logs_path = settings.get(settings.PROCESS_LOGS_PATH, default="")

        self.text_path = PathWidget(self, "Logs path", path=logs_path)
        self.text_path.on_changed = self.on_logs_path_changed
        self.text_path.grid(column=0, row=0, columnspan=5)

        self.text_output = tkinter.Text(self, height=20)
        self.text_output.grid(column=4, row=1, rowspan=4)

        ttk.Label(self, text="Glass").grid(column=0, row=2, sticky=tk.W)

        glass_import_logs = ttk.Button(self, text="Import", command=self.click_glass_import)
        glass_import_logs.grid(column=1, row=2)
        glass_export_merged_logs = ttk.Button(self, text="Export merged", command=self.click_glass_export_merged)
        glass_export_merged_logs.grid(column=2, row=2)
        glass_view_merged_logs = ttk.Button(self, text="View merged", command=self.click_view_in_browser)
        glass_view_merged_logs.grid(column=3, row=2)

        self.module_entry = ttk.Entry(self)
        self.module_entry.grid(column=1, row=4)
        filter_module = ttk.Button(self, text="Filter", command=self.click_filter_modules)
        filter_module.grid(column=2, row=4)
        self.text_modules = tkinter.Text(self, height=20)
        self.text_modules.grid(column=4, row=5, rowspan=4)

