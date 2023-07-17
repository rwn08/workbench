import tkinter as tk
from tkinter import LabelFrame, ttk


class VideoFrame(LabelFrame):

    def click_vdb_tiles_on(self):
        print("Video tiles on")
        self.llama.set_video_debug_tiles()

    def click_vdb_tiles_off(self):
        print("Video tiles off")
        self.llama.set_video_debug_tiles_off()

    def click_vdb_overlay_on(self):
        print("Video overlay on")
        self.llama.set_video_debug_overlay()

    def click_vdb_overlay_off(self):
        print("Video overlay off")
        self.llama.set_video_debug_overlay_off()

    def __init__(self, parent, llama):
        super().__init__(parent, text="Video", borderwidth=1, relief="solid", padx=10, pady=10)
        self.llama = llama
        ttk.Label(self, text="Tiles").grid(column=0, row=2, sticky=tk.W)
        ttk.Label(self, text="Overlay").grid(column=0, row=3, sticky=tk.W)

        vdb_tiles_on = ttk.Button(self, text="On", command=self.click_vdb_tiles_on)
        vdb_tiles_on.grid(column=1, row=2)
        vdb_tiles_off = ttk.Button(self, text="Off", command=self.click_vdb_tiles_off)
        vdb_tiles_off.grid(column=2, row=2)
        vdb_overlay_on = ttk.Button(self, text="On", command=self.click_vdb_overlay_on)
        vdb_overlay_on.grid(column=1, row=3)
        vdb_overlay_off = ttk.Button(self, text="Off", command=self.click_vdb_overlay_off)
        vdb_overlay_off.grid(column=2, row=3)

        # vdb_frame.grid(column=0, row=2, columnspan=3, pady=10, sticky=tk.W + tk.E)  # Pad is outer
        # vdb_frame.columnconfigure(0, weight=2)
