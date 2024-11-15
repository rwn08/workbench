import math
import tkinter as tk
from tkinter import ttk


class VerticalScrollFrame(ttk.Frame):
    def __init__(self, parent, **kwargs):
        ttk.Frame.__init__(self, parent, **kwargs)
        self.canvas = tk.Canvas(self, borderwidth=0)
        self.content_frame = ttk.Frame(self.canvas)
        self.vsb = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.vsb.set)

        self.vsb.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.canvas.create_window((4, 4), window=self.content_frame, anchor="nw",
                                  tags="self.frame")

        self.content_frame.bind("<Configure>", self.onFrameConfigure)
        self.canvas.bind('<Enter>', self._bind_to_mousewheel)
        self.canvas.bind('<Leave>', self._unbind_mousewheel)
        self._bind_to_mousewheel(None)

    def _bind_to_mousewheel(self, event):
        self.bind_all("<MouseWheel>", self._on_mousewheel)
        # print("Bound")

    def _unbind_mousewheel(self, event):
        self.unbind_all("<MouseWheel>")
        # print("Unbound")

    @staticmethod
    def normalise_mouse_scroll(in_delta) -> int:
        # The stackoverflow page (https://stackoverflow.com/questions/17355902/tkinter-binding-mousewheel-to-scrollbar)
        # had a Windows solution involving event.delta/120...
        # This doesn't seem to work for Mac at least where delta is an int +/- (approx <6).
        # As there's an order-of-magnitude difference in these cases, we'll just assume 'pathological' (Mac) values
        # >=120 MUST be Win and scale down.

        # NOTE: copysign returns a float with the magnitude of the first param with the sign of the second
        sign = math.copysign(1, in_delta)
        mag = math.copysign(in_delta, 1)
        if mag >= 120:
            mag = mag / 120

        delta = math.copysign(mag, sign)
        return int(delta)

    def _on_mousewheel(self, event):
        delta = VerticalScrollFrame.normalise_mouse_scroll(event.delta) * -1
        # print(str(delta))
        self.canvas.yview_scroll(delta, "units")

    def onFrameConfigure(self, event):
        """Reset the scroll region to encompass the inner frame"""
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def get_content_frame(self):
        return self.content_frame
