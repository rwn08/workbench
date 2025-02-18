import os
import tkinter as tk
from tkinter import filedialog, Listbox, Label
from PIL import Image, ImageTk


class ImageFileViewer:
    def __init__(self, root):
        self.root = root
        self.root.title("Image File Viewer")

        self.folder_path = ""

        # Create UI elements
        self.label = Label(root, text="Select a folder to view image files")
        self.label.pack(pady=10)

        self.browse_button = tk.Button(root, text="Browse Folder", command=self.browse_folder)
        self.browse_button.pack(pady=5)

        self.file_listbox = Listbox(root, width=50)
        self.file_listbox.pack(pady=10)
        self.file_listbox.bind('<<ListboxSelect>>', self.show_image_preview)

        self.image_label = Label(root)
        self.image_label.pack(pady=10)

    def browse_folder(self):
        self.folder_path = filedialog.askdirectory()
        if self.folder_path:
            self.list_image_files()

    def list_image_files(self):
        image_extensions = ('.png', '.jpg', '.jpeg', '.gif', '.bmp')
        files = [f for f in os.listdir(self.folder_path) if f.lower().endswith(image_extensions)]

        self.file_listbox.delete(0, tk.END)
        for file in files:
            self.file_listbox.insert(tk.END, file)

    def show_image_preview(self, event):
        selected_file = self.file_listbox.get(self.file_listbox.curselection())
        image_path = os.path.join(self.folder_path, selected_file)

        image = Image.open(image_path)
        image.thumbnail((400, 400))
        photo = ImageTk.PhotoImage(image)

        self.image_label.config(image=photo)
        self.image_label.image = photo


if __name__ == "__main__":
    root = tk.Tk()
    viewer = ImageFileViewer(root)
    root.mainloop()
