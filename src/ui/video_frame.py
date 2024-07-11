import tkinter as tk
from tkinter import LabelFrame, ttk


class VideoFrame(ttk.LabelFrame):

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

    def pick_video_color(self, dummy):
        color = self.combo_video_color.get()
        if color == "red":
            self.llama.set_video_bk_red()
        elif color == "magenta":
            self.llama.set_video_bk_magenta()
        else:
            self.llama.set_video_bk()

    def __init__(self, parent, llama):
        super().__init__(parent, text="Video", borderwidth=1, relief="solid", padding=10)
        self.llama = llama
        ttk.Label(self, text="Tiles").grid(column=0, row=2, sticky=tk.W)
        ttk.Label(self, text="Overlay").grid(column=0, row=3, sticky=tk.W)

        self.columnconfigure(0, weight=1)
        self.columnconfigure(4, weight=2)

        vdb_tiles_on = ttk.Button(self, text="On", command=self.click_vdb_tiles_on)
        vdb_tiles_on.grid(column=1, row=2)
        vdb_tiles_off = ttk.Button(self, text="Off", command=self.click_vdb_tiles_off)
        vdb_tiles_off.grid(column=2, row=2)
        vdb_overlay_on = ttk.Button(self, text="On", command=self.click_vdb_overlay_on)
        vdb_overlay_on.grid(column=1, row=3)
        vdb_overlay_off = ttk.Button(self, text="Off", command=self.click_vdb_overlay_off)
        vdb_overlay_off.grid(column=2, row=3)

        # vdb_frame.grid(column=0, row=2, columnspan=3, pady=10, sticky=tk.EW)  # Pad is outer
        # vdb_frame.columnconfigure(0, weight=2)

        ttk.Label(self, text="Transparent video").grid(column=4, row=2, sticky=tk.E, padx=(20, 5))

        combo_video_color_list = list(["black", "red", "magenta"])
        self.combo_video_color = ttk.Combobox(self, values=combo_video_color_list, state="readonly", width=12)
        self.combo_video_color.bind("<<ComboboxSelected>>", self.pick_video_color)
        self.combo_video_color.grid(column=5, row=2)
