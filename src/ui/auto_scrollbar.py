import tkinter as tk
from tkinter import ttk


class AutoScrollbar(ttk.Scrollbar):
    # a scrollbar that hides itself if it's not needed.  only
    # works if you use the pack geometry manager.

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def set(self, lo, hi):
        # print(f"AutoScrollbar set: {lo}, {hi}")
        if float(lo) <= 0.0 and float(hi) >= 1.0:
            # print("AutoScrollbar set: pack_forget")
            self.pack_forget()
        else:
            if self.cget("orient") == tk.HORIZONTAL:
                self.pack(fill=tk.X, side=tk.BOTTOM)  # added side option
            else:
                self.pack(fill=tk.Y, side=tk.RIGHT)  # added side option

        super().set(lo, hi)

    def grid(self, **kw):
        raise (tk.TclError, "cannot use grid with this widget")

    def place(self, **kw):
        raise (tk.TclError, "cannot use place with this widget")
