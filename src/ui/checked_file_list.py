import os
import tkinter as tk
from tkinter import ttk

from file_utils import FileSystemObject
from ui.path_widget import PathWidget
from ui.vertical_scroll_frame import CheckboxList, ObjectCheckbox


# FEATURE: Reorder scripts

class CheckedFileList(ttk.Frame):
    def __init__(self, parent, path=None, on_path_changed=None, exclude: str or list[str] = None,
                 extensions: str or list[str] = None, fs_cls=None, **kwargs):
        """
        A list of files with checkboxes to select them. There is a path entry field to set the path to the files.
        @param parent:
        @param path:
        @param on_path_changed:
        @param exclude: file names to exclude (str or list of str)
        @param extensions: extensions to include (str or list of str) ".json"
        @param fs_cls: The class to use for the file system object. If None, FileSystemObject is used. (Factory)
        @param kwargs:
        """
        ttk.Frame.__init__(self, parent, **kwargs)

        self.on_path_changed = on_path_changed
        self.fs_cls = fs_cls if fs_cls else FileSystemObject

        # Exclude is a list of file names to exclude
        self.exclude = []
        if exclude:
            self.exclude = exclude
            if isinstance(exclude, str):
                self.exclude = [exclude]

        self.extensions = None  # Extensions to include (either None or a list of strings)
        if extensions:
            self.extensions = extensions
            if isinstance(extensions, str):
                self.extensions = [extensions]

        self.path_entry = PathWidget(self, text="Test scripts path:", path=path,
                                     on_changed=self._on_path_changed)
        self.path_entry.pack(side=tk.TOP, fill='x')
        self.listbox = CheckboxList(self, relief="flat", borderwidth=0, height=4)
        self.listbox.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=0, pady=(10, 0))

    def _on_path_changed(self, path):
        """
        Generic handler for UI Entry input changed for a path
        """
        if not path:
            return
        print("Changed: " + path)

        self.refresh_files(path)

        if self.on_path_changed:
            self.on_path_changed(path)

    def get_path_checkbox(self, path):
        """
        Get the checkbox for a given path or None if not found.
        @param path:
        @return: ObjectCheckbox or None
        """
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
        print(f"Refreshing files: {path}")
        self.flag_all_missing()
        check_extensions = self.extensions is not None

        if os.path.exists(path):
            files = os.listdir(path)
            files.sort()
            for file in files:
                if check_extensions:
                    _, ext = os.path.splitext(file)
                    if ext not in self.extensions:
                        continue

                if file in self.exclude:
                    continue

                if os.path.isfile(os.path.join(path, file)):
                    w = self.get_path_checkbox(os.path.join(path, file))
                    if not w:
                        self.listbox.add_checkbox(file, obj=self.fs_cls(os.path.join(path, file)))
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

    def get_path(self):
        return self.path_entry.get_folder()
