import tkinter
import tkinter as tk
from tkinter import LabelFrame, ttk

from logtools.ui.path_widget import PathWidget


class LogsFrame(ttk.Frame):

    def click_glass_delete(self):
        print("Video tiles on")
        self.llama.logs_delete()

    def click_glass_list(self):
        print("Video tiles off")
        logs = self.llama.logs_list()
        logs = "".join(logs)
        self.text_output.delete(1.0, tk.END)
        self.text_output.insert(1.0, logs)

    def click_vdb_overlay_on(self):
        print("Video overlay on")
        self.llama.set_video_debug_overlay()

    def click_vdb_overlay_off(self):
        print("Video overlay off")
        self.llama.set_video_debug_overlay_off()

    def __init__(self, parent, llama):
        super().__init__(parent, borderwidth=1, padding=10)
        self.llama = llama

        self.text_path = PathWidget(self, "Logs path")
        self.text_path.grid(column=0, row=0, columnspan=2)

        self.text_output = tkinter.Text(self, height=20)
        self.text_output.grid(column=3, row=0, rowspan=3)

        ttk.Label(self, text="Glass").grid(column=0, row=2, sticky=tk.W)
        ttk.Label(self, text="Live").grid(column=0, row=3, sticky=tk.W)

        vdb_tiles_on = ttk.Button(self, text="Delete", command=self.click_glass_delete)
        vdb_tiles_on.grid(column=1, row=2)
        vdb_tiles_off = ttk.Button(self, text="List", command=self.click_glass_list)
        vdb_tiles_off.grid(column=2, row=2)
        vdb_overlay_on = ttk.Button(self, text="Delete.", command=self.click_vdb_overlay_on)
        vdb_overlay_on.grid(column=1, row=3)
        vdb_overlay_off = ttk.Button(self, text="Off.", command=self.click_vdb_overlay_off)
        vdb_overlay_off.grid(column=2, row=3)

        # vdb_frame.grid(column=0, row=2, columnspan=3, pady=10, sticky=tk.W + tk.E)  # Pad is outer
        # vdb_frame.columnconfigure(0, weight=2)
