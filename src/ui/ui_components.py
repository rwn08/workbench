import os
import tkinter as tk
from pathlib import Path


def _src_path():
    """
    NOTE: This is dependent on project structure - if folders are moved, this will need updating.
    @return: The full path of the <project>/src folder
    """
    source_path = Path(__file__).resolve()
    source_dir = source_path.parent
    return source_dir


def get_resource_folder_path():
    """
    NOTE: This is dependent on project structure - if folders are moved, this will need updating.
    @return: The full path of the <project>/res folder
    """
    return os.path.join(_src_path(), "../res")


def get_resource_path(resource_file_name):
    """
    NOTE: This is dependent on project structure - if folders are moved, this will need updating.
    @return: The full path of a resource file in <project>/res folder
    """
    return os.path.join(get_resource_folder_path(), resource_file_name)


class WbWindow(tk.Toplevel):
    """
    Workbench Window
    A window with an ID to allow the window to be found.
    """

    @staticmethod
    def find_window(root, tag_name):
        """
        Find any displayed remote window
        @param root:
        @param tag_name:
        @return: the window Toplevel
        """
        for top_name, top_obj in root.children.items():
            tag = getattr(top_obj, "tag", None)
            if tag and tag == tag_name:
                return top_obj
        return None

    def __init__(self, root, *, settings=None, llama=None, win_id=None, **kwargs):
        super().__init__(root, **kwargs)

        self.settings = settings
        self.llama = llama
        self.tag = win_id  # Add a tag to the window, so it can be identified later (ensure single instance)

    def set_size(self, width, height):
        """
        Sizes the window
        @param width:
        @param height:
        """
        self.geometry('{}x{}'.format(width, height))



