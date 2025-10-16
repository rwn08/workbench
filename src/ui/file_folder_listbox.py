import os
import tkinter as tk

from ui.object_listbox import ScrollingObjectListBox


class FileFolderListBox(ScrollingObjectListBox):
    def __init__(self, *args, path='.', show_folders=True, show_hidden=False, folder_color=None,
                 extensions: tuple[str] | None = None, **kwargs):
        super().__init__(*args, **kwargs)
        self.path = path
        self.show_folders = show_folders
        self.show_hidden = show_hidden
        self.folder_color = folder_color
        self.on_folder_changed = None
        self.extensions = extensions

        self.bind('<Double-1>', self.on_double_click)
        self.refresh_list()

    def set_on_folder_changed(self, on_folder_changed):
        self.on_folder_changed = on_folder_changed

    def color_last_folder(self):
        if self.folder_color:
            self.itemconfig(tk.END, foreground=self.folder_color)

    def refresh_list(self):
        self.empty()
        if self.show_folders and os.path.abspath(self.path) != os.path.abspath(os.path.join(self.path, os.pardir)):
            self.add_object(os.pardir, '[..]')
            self.color_last_folder()

        for root, folders, files in os.walk(self.path):
            folders.sort()
            files.sort()
            if self.show_folders:
                for folder in folders:
                    show = folder[0] != '.' or self.show_hidden
                    if show:
                        self.add_object(os.path.join(root, folder), f'[{folder}]')
                        self.color_last_folder()
            for file in files:
                show = file[0] != '.' or self.show_hidden
                if show and self.extensions:
                    show = file.lower().endswith(self.extensions)
                if show:
                    self.add_object(os.path.join(root, file), file)
            break

    def set_path(self, path, force_refresh=False):
        path = os.path.abspath(path)
        print(f"set_path: {path}")

        if not force_refresh and path == self.path:
            return

        if os.path.isdir(path):
            self.path = path
            self.refresh_list()
            if self.on_folder_changed:
                self.on_folder_changed(self.path)

    def on_double_click(self, event):
        selection = self.get_selected()
        if selection:
            selected_path = os.path.join(self.path, selection[0])
            self.set_path(selected_path)
