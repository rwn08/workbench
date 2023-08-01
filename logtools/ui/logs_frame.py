import tkinter
import tkinter as tk
from tkinter import LabelFrame, ttk

from logtools.ui.path_widget import PathWidget


class LogsFrame(ttk.Frame):

    def update_output(self, text):
        self.text_output.delete(1.0, tk.END)
        self.text_output.insert(1.0, text)


    def click_glass_delete(self):
        print("click_glass_delete  ")
        self.llama.logs_delete()

    def click_glass_list(self):
        print("click_glass_list  ")
        logs = self.llama.logs_list()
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

    def on_logs_path_changed(self, path):
        if not path:
            return
        self.settings.set(self.settings.LOGS_PATH, path)

    def __init__(self, parent, llama, settings):
        super().__init__(parent, borderwidth=1, padding=10)
        self.llama = llama
        self.settings = settings

        logs_path = settings.get(settings.LOGS_PATH, default="")

        self.text_path = PathWidget(self, "Logs path", path=logs_path)
        self.text_path.on_changed = self.on_logs_path_changed
        self.text_path.grid(column=0, row=0, columnspan=5)

        self.text_output = tkinter.Text(self, height=20)
        self.text_output.grid(column=3, row=1, rowspan=4)

        ttk.Label(self, text="Glass").grid(column=0, row=2, sticky=tk.W)
        ttk.Label(self, text="Live").grid(column=0, row=3, sticky=tk.W)

        glass_delete_logs = ttk.Button(self, text="Delete", command=self.click_glass_delete)
        glass_delete_logs.grid(column=1, row=2)
        glass_list_logs = ttk.Button(self, text="List", command=self.click_glass_list)
        glass_list_logs.grid(column=2, row=2)
        live_delete_logs = ttk.Button(self, text="Delete", command=self.click_live_delete)
        live_delete_logs.grid(column=1, row=3)
        live_list_logs = ttk.Button(self, text="List", command=self.click_live_list)
        live_list_logs.grid(column=2, row=3)

        # vdb_frame.grid(column=0, row=2, columnspan=3, pady=10, sticky=tk.W + tk.E)  # Pad is outer
        # vdb_frame.columnconfigure(0, weight=2)
