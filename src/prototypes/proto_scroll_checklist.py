# https://stackoverflow.com/questions/3085696/adding-a-scrollbar-to-a-group-of-widgets-in-tkinter/3092341#3092341
import os
import tkinter as tk

import file_utils
from ui.vertical_scroll_frame import VerticalScrollFrame, CheckboxList


class dummmy:
    def __init__(self, name):
        self.name = name

    def __str__(self):
        return self.name


def populate2(frame):
    """Put in some fake data"""
    for i in range(100):
        check = example.add_checkbox("Check %d" % i, obj=dummmy("Dummy %d" % i))


def populate3(frame):
    """Put in some fake data"""
    script_path = os.path.join(file_utils.get_project_root(), "test_scripts")
    paths = file_utils.create_file_path_list(script_path, pattern="*.json", exclusion_list=[".git", ".idea", "venv"])
    paths.sort()
    for path in paths:
        check = example.add_checkbox(path, obj=file_utils.FileSystemObject(path))


def populate4(frame):
    """Put in some fake data"""
    script_path = os.path.join(file_utils.get_project_root(), "test_scripts")
    paths = file_utils.create_file_path_list(script_path, pattern="*.json", exclusion_list=[".git", ".idea", "venv"])
    paths.sort()
    for path in paths:
        check = example.add_label(path, obj=file_utils.FileSystemObject(path))


if __name__ == "__main__":
    root = tk.Tk()
    example = CheckboxList(root, relief="flat", borderwidth=0)
    example.pack(side="top", fill="both", expand=True)
    example.on_checkbox_toggle = lambda x: print(x)
    fm = example.get_content_frame()
    populate4(fm)

    root.mainloop()
