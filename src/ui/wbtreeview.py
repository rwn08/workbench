import tkinter as tk
from tkinter import ttk as ttk

from ui.object_listbox import AutoScrollbar


class WbTreeView(ttk.Treeview):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.scrollbar = AutoScrollbar(self, orient=tk.VERTICAL)

        self.scrollbar.config(command=self.yview)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.configure(yscrollcommand=self.scrollbar.set)
