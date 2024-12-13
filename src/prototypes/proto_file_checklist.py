# https://stackoverflow.com/questions/3085696/adding-a-scrollbar-to-a-group-of-widgets-in-tkinter/3092341#3092341
import os
import tkinter as tk

import file_utils
from ui.checked_file_list import CheckedFileList
from ui.vertical_scroll_frame import VerticalScrollFrame, CheckboxList


class dummmy:
    def __init__(self, name):
        self.name = name

    def __str__(self):
        return self.name


def populate3(frame):
    """Put in some fake data"""
    script_path = os.path.join(file_utils.get_project_root(), "test_scripts")
    paths = file_utils.create_file_path_list(script_path, pattern="*.json", exclusion_list=[".git", ".idea", "venv"])
    paths.sort()
    for path in paths:
        check = example.listbox.add_checkbox(path, obj=file_utils.FileSystemObject(path))


if __name__ == "__main__":
    root = tk.Tk()
    example = CheckedFileList(root, relief="flat", borderwidth=0,
                              path=os.path.join(file_utils.get_project_root(), "test_scripts"))
    example.pack(side="top", fill="both", expand=True, padx=10, pady=10)
    example.on_checkbox_toggle = lambda x: print(x)
    # fm = example.get_content_frame()
    # populate3(example)

    root.mainloop()
