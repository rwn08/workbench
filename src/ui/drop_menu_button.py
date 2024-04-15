import tkinter as tk
from tkinter import ttk


class DropMenuButton(ttk.Button):
    """
    A button which opens a drop-down menu.
    """
    def __init__(self, parent, *, text: str = "▼", width: int = 2, pre_open_command=None, **kwargs):
        super().__init__(parent, text=text, width=width, **kwargs)

        self.on_pre_open = pre_open_command

        self.menu = tk.Menu(parent, tearoff=0)
        self.bind("<Button-1>", self.do_popup)

    def do_popup(self, event, iid=1):
        print("Do pop id=" + str(iid))

        if self.on_pre_open:
            self.on_pre_open(self)

        m = self.menu

        w: ttk.Button = event.widget
        x = event.x_root - event.x
        y = event.y_root - event.y + w.winfo_height()
        try:
            m.tk_popup(x, y)
        finally:
            m.grab_release()

    def get_menu(self):
        return self.menu
