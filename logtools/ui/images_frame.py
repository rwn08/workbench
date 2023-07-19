import tkinter
import tkinter as tk
from tkinter import LabelFrame, ttk, filedialog


class ImagesFrame(ttk.Frame):

    def click_select_dir(self):
        folder_selected = filedialog.askdirectory()
        self.text_path.delete(1.0, tk.END)
        self.text_path.insert(1.0, folder_selected)

    def __init__(self, parent, llama, settings):
        super().__init__(parent, borderwidth=1, padding=10)
        self.llama = llama
        self.settings = settings

        cherry_path = settings.get

        label_path = ttk.Label(self, text="Llama images path:")
        label_path.pack(side=tk.LEFT)

        self.text_path = tkinter.Text(self, height=1, borderwidth=1)
        self.text_path.pack(side=tk.LEFT, fill="x")

        button_dir = ttk.Button(self, text="...", command=self.click_select_dir)
        button_dir.pack(side=tk.LEFT)

        self.text_output = tkinter.Text(self, height=20)
        self.text_output.pack(side=tk.TOP)

        label_glass = ttk.Label(self, text="Glass")
        label_glass.pack(side=tk.TOP)
        label_cherry = ttk.Label(self, text="Live")
        label_cherry.pack(side=tk.TOP)


        # vdb_frame.grid(column=0, row=2, columnspan=3, pady=10, sticky=tk.W + tk.E)  # Pad is outer
        # vdb_frame.columnconfigure(0, weight=2)
