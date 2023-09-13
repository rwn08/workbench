import os.path
import tkinter
import tkinter as tk
import webbrowser
from datetime import timedelta
from tkinter import ttk, messagebox

from .object_listbox import ObjectListBox
from .path_widget import PathWidget
import logtools.log_file as log_file
import logtools.log_file_llama as log_llama
import logtools.log_file_cherry as log_cherry
from logtools import TimeRange


class ProcessLogsFrame(ttk.Frame):
    """
    Page for processing logs.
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

    def add_log(self, log):
        self.list_logs.add_object(log)

    def click_glass_import(self):
        print("click_glass_import")

        self.llama_logs = log_file.LogFile.combine_logs(folder_path=self.text_path.get_folder(),
                                                        log_class=log_llama.LogFileLlama)
        self.add_log(self.llama_logs)
        self.show_summary(self.llama_logs)


    def click_cherry_import(self):
        print("click_cherry_import")

        self.cherry_logs = log_file.LogFile.combine_logs(folder_path=self.text_path.get_folder(),
                                                         log_class=log_cherry.LogFileCherry)
        self.add_log(self.cherry_logs)
        self.show_summary(self.cherry_logs)

    def click_cherry_glass_merge(self):
        # HACK: master file
        self.master: log_file.LogFile = log_file.LogFile("dummy")
        self.master = self.master.merge(self.llama_logs)
        self.master = self.master.merge(self.cherry_logs)

        master: log_file.LogFile = self.master

        # FIXME: Don't add multiple-times
        self.add_log(self.master)
        self.show_summary(self.master)



    def click_cherry_glass_export(self):

        path = self.text_path.get_folder()

        master = self.master
        interval = timedelta(seconds=1)
        path_html = os.path.join(path, "log_llama.html")
        path_log = os.path.join(path, "log_combined.log")
        master.export_as_html(path_html, interval)
        master.export_as_mw(path_log)


    def click_glass_export_merged(self):
        print("click_glass_export_merged")

        # FIXME: Better resolution of working folder
        path = self.text_path.get_folder()

        master = self.llama_logs

        if master:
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
        if self.llama_logs:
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

    def click_time_mask(self):
        """
        2023-08-08 02:00:04.155977
        """
        earliest = self.earliest_entry.get()
        latest = self.latest_entry.get()
        import datetime
        dt_start = datetime.datetime.fromisoformat(earliest)
        dt_end = datetime.datetime.fromisoformat(latest)

        time_range = TimeRange(dt_start, end_time=dt_end)

        log = self.get_single_selected_log()

        if log:
            log.mask_items_by_time(time_range)
            self.show_summary(log)
        else:
            tk.messagebox.showwarning("Nothing to do", "No log selected.")

    def click_unmask(self):
        """
        Remove mask from log entries
        """
        log = self.get_single_selected_log()

        if log:
            log.unmask_all_items()
            self.show_summary(log)
        else:
            tk.messagebox.showwarning("Nothing to do", "No log selected.")

    def __init__(self, parent, llama, settings):
        super().__init__(parent, borderwidth=1, padding=10)
        self.llama_logs = None
        self.cherry_logs = None
        self.master: log_file.LogFile | None = None
        self.llama = llama
        self.settings = settings

        logs_path = settings.get(settings.PROCESS_LOGS_PATH, default="")

        self.text_path = PathWidget(self, "Logs path", path=logs_path)
        self.text_path.on_changed = self.on_logs_path_changed
        self.text_path.grid(column=0, row=0, columnspan=8)

        self.text_output = tkinter.Text(self, height=20)
        self.text_output.grid(column=4, row=1, rowspan=4)

        ttk.Label(self, text="Glass").grid(column=0, row=2, sticky=tk.W)

        glass_import_logs = ttk.Button(self, text="Import", command=self.click_glass_import)
        glass_import_logs.grid(column=1, row=2)
        glass_export_merged_logs = ttk.Button(self, text="Export merged", command=self.click_glass_export_merged)
        glass_export_merged_logs.grid(column=2, row=2)
        glass_view_merged_logs = ttk.Button(self, text="View merged", command=self.click_view_in_browser)
        glass_view_merged_logs.grid(column=3, row=2)

        ttk.Label(self, text="Live").grid(column=0, row=3, sticky=tk.W)
        cherry_import_logs = ttk.Button(self, text="Import", command=self.click_cherry_import)
        cherry_import_logs.grid(column=1, row=3)

        cherry_glass_merge_logs = ttk.Button(self, text="Merge Glass n Live", command=self.click_cherry_glass_merge)
        cherry_glass_merge_logs.grid(column=2, row=3)

        self.module_entry = ttk.Entry(self)
        self.module_entry.grid(column=1, row=4)
        filter_module = ttk.Button(self, text="Filter", command=self.click_filter_modules)
        filter_module.grid(column=2, row=4)
        self.text_modules = tkinter.Text(self, height=20)
        self.text_modules.grid(column=4, row=5, rowspan=4)

        # frm

        self.frame_time = ttk.LabelFrame(self, text="Times", borderwidth=1, relief="solid", padding=10)
        self.frame_time.grid(column=0, row=6)
        frm_time = self.frame_time

        ttk.Label(frm_time, text="Earliest").grid(column=0, row=0, sticky=tk.W)
        self.earliest_entry = ttk.Entry(frm_time, width=25)
        self.earliest_entry.grid(column=1, row=0)
        ttk.Label(frm_time, text="Latest").grid(column=0, row=1, sticky=tk.W)
        self.latest_entry = ttk.Entry(frm_time, width=25)
        self.latest_entry.grid(column=1, row=1)
        button_mask = ttk.Button(frm_time, text="Mask", command=self.click_time_mask)
        button_mask.grid(column=0, row=2)
        button_unmask = ttk.Button(frm_time, text="Unmask all", command=self.click_unmask)
        button_unmask.grid(column=1, row=2)

        # frm

        button_mask = ttk.Button(self, text="Export Merged", command=self.click_cherry_glass_export)
        button_mask.grid(column=1, row=8, columnspan=3)

        self.list_logs = ObjectListBox(self, width=60, selectmode='multiple')
        self.list_logs.grid(column=0, row=9)

        self.list_logs.bind('<<ListboxSelect>>', self.selection_changed)

        summary_frame = ttk.LabelFrame(self, text="Summary")
        summary_frame.grid(column=5, row=8)

    def get_single_selected_log(self):
        """
        Get the selected log (as long as only one long is selected)
        """
        result = None
        selections: [log_file.LogFile] = self.list_logs.get_selected()
        if len(selections) == 1:
            result = selections[0]
        return result

    def selection_changed(self, event):
        sel = self.get_single_selected_log()
        if sel is not None:
            self.show_summary(sel)
        # for log in sel:
        #     print(" >" + str(log))
        #     # log.earliest_time

    # noinspection PyListCreation
    def show_summary(self, log):
        if log is None:
            return
        print("Selected: " + str(log))

        log.update_time_span()
        log.summary(deep=False)

        # FIXME: Move me????
        self.earliest_entry.delete(0, tk.END)
        self.earliest_entry.insert(0, str(log.earliest_time))
        self.latest_entry.delete(0, tk.END)
        self.latest_entry.insert(0, str(log.latest_time))

        summary = log.summary(deep=False) + "\n"

        # FIXME: Test code
        modules = self.cherry_logs.evaluate_values("module")
        summary += "\n".join(modules)

        self.update_output(summary)
