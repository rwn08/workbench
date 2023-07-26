import tkinter
import tkinter as tk
from tkinter import ttk, filedialog


class PathWidget(ttk.Frame):

    def click_select_dir(self):

        folder_selected = filedialog.askdirectory(initialdir=self.path)
        self.text_path.delete(1.0, tk.END)
        self.text_path.insert(1.0, folder_selected)
        if self.on_changed is not None:
            self.on_changed(folder_selected)

    def get_folder(self):
        return self.text_path.get(1.0, tk.END)

    def __init__(self, parent, text="", path="", on_changed=None):
        super().__init__(parent)
        self.path = path
        self.on_changed = on_changed

        label_path = ttk.Label(self, text=text)
        label_path.pack(side=tk.LEFT)

        self.text_path = tkinter.Text(self, height=1, borderwidth=1)
        self.text_path.insert(1.0, path)
        self.text_path.pack(side=tk.LEFT, fill="x")

        button_dir = ttk.Button(self, text="...", command=self.click_select_dir)
        button_dir.pack(side=tk.LEFT)
