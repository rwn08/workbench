import os
import tkinter as tk
from tkinter import ttk

from src import FileSystemObject
from ui.path_widget import PathWidget
from ui.vertical_scroll_frame import CheckboxList, ObjectCheckbox


# XXX: Select all
# XXX: Deselect all
# XXX: Reorder scripts
# XXX: exclude list
# XXX: File mask

class CheckedFileList(ttk.Frame):
    def __init__(self, parent, settings=None, settings_key=None, path=None, exclude: str or [str] = None, **kwargs):
        ttk.Frame.__init__(self, parent, **kwargs)
        # self.files = []

        self.settings = settings
        self.settings_key = settings_key

        # Exclude is a list of file names to exclude
        self.exclude = []
        if exclude:
            self.exclude = exclude
            if isinstance(exclude, str):
                self.exclude = [exclude]

        self.path_entry = PathWidget(self, text="Test scripts path:", path=path,
                                     on_changed=self.on_path_changed)
        self.path_entry.pack(side=tk.TOP, fill='x')
        self.listbox = CheckboxList(self, relief="flat", borderwidth=0, height=4)
        self.listbox.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=0, pady=(10, 0))

    def on_path_changed(self, path):
        """
        Generic handler for UI Entry input changed for a path
        """
        if not path:
            return
        print("Changed: " + path)

        if self.settings and self.settings_key:
            self.settings.set(self.settings_key, path)

        self.refresh_files(path)

    def contains_path_checkbox(self, path):
        widgets = self.listbox.get_content_frame_children()
        for w in widgets:
            if isinstance(w, ObjectCheckbox):
                if w.obj.path == path:
                    return w
        return None

    def flag_all_missing(self):
        widgets = self.listbox.get_content_frame_children()
        for w in widgets:
            if isinstance(w, ObjectCheckbox):
                if w.obj:
                    w.obj.flag_missing()

    def remove_missing(self):
        widgets = self.listbox.get_content_frame_children()
        for w in widgets:
            if isinstance(w, ObjectCheckbox):
                if w.obj:
                    if w.obj.is_missing():
                        self.listbox.remove_checkbox(w)

    def refresh_files(self, path):
        self.flag_all_missing()

        if os.path.exists(path):
            files = os.listdir(path)
            files.sort()
            for file in files:
                if file in self.exclude:
                    continue

                if os.path.isfile(os.path.join(path, file)):
                    w = self.contains_path_checkbox(os.path.join(path, file))
                    if not w:
                        self.listbox.add_checkbox(file, obj=FileSystemObject(os.path.join(path, file)))
                    else:
                        print(f"Already contains {file}")
                        w.obj.set_present_flag(True)

        self.remove_missing()

    def get_checked_files(self):
        return self.listbox.get_checked_objects()

    def check_all(self):
        self.listbox.check_all()

    def uncheck_all(self):
        self.listbox.uncheck_all()
