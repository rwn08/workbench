import os
import tkinter as tk
from pathlib import Path
from tkinter import ttk

from glassuisettings import GlassUiSettings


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

    def on_size_changed(self, event):
        """
        Called when the window size changes
        @param event:
        """
        size = (event.width, event.height)
        # print(f"Size changed {size}")

    def __init__(self, root, *, settings=None, llama=None, win_id=None, **kwargs):
        super().__init__(root, **kwargs)
        self.root = root  # Looks like the parent doesn't store this
        self.settings: GlassUiSettings or None = settings
        self.llama = llama
        self.tag = win_id  # Add a tag to the window, so it can be identified later (ensure single instance)

        # On size changed
        self.bind("<Configure>", self.on_size_changed)

    def set_size(self, width, height):
        """
        Sizes the window
        @param width:
        @param height:
        """
        self.geometry('{}x{}'.format(width, height))


# ONLY enable one of these classes - when I fix the Mac splitter visibility issue I'll decide which to use.

class WbPanedWindow_DISABLED(tk.PanedWindow):
    """
    Workbench PanedWindow - with the intent of making the splitter visible.

    https://stackoverflow.com/questions/64998721/paned-window-resizing-issues
    """

    def __init__(self, root, sashwidth=8, sashrelief="flat", bg="#202020", bd=0, **kwargs):
        super().__init__(root, bg=bg, bd=bd, **kwargs)

        self.configure(sashwidth=sashwidth, sashrelief=sashrelief)

    def add(self, fm, weight=1, **kwargs):
        super().add(fm, stretch="middle", **kwargs)


class WbPanedWindow(ttk.Panedwindow):
    """
    Workbench PanedWindow - with the intent of making the splitter visible.

    https://stackoverflow.com/questions/64998721/paned-window-resizing-issues
    """

    def __init__(self, root, sashwidth=8, sashrelief="flat", bg="#202020", bd=0, **kwargs):
        super().__init__(root, **kwargs)

        # self.configure(sashwidth=sashwidth, sashrelief=sashrelief)

    def add(self, fm, weight=1, **kwargs):
        super().add(fm, weight=weight, **kwargs)


class WbCollapseFrame_GRID_DOESNT_WORK(ttk.LabelFrame):
    """
    """

    def __init__(self, root, text="", expanded=True, **kwargs):
        self.text = text
        self.expanded = expanded

        title = "▼ " + text

        super().__init__(root, text=title, **kwargs)

        self.content = tk.Frame(self)
        self.refresh_state()

        self.bind("<Button-1>", self.toggle_expanded)

    def toggle_expanded(self, dummy):
        print("Toggle " + str(self.expanded))
        self.expanded = not self.expanded
        self.refresh_state()

    def refresh_state(self):
        if self.expanded:
            title = "▼ " + self.text
            self.config(text=title)
            self.content.grid(column=0, row=0)
        else:
            title = "▶︎ " + self.text
            self.config(text=title, height=0)
            # self.pack(fill=tk.X, expand=False)
            # self.content.pack(fill=tk.X, expand=False)
            self.content.config(height=0)
            # self.content.pack_configure(expand=False, fill=tk.X)
            # self.pack_configure(expand=False, fill=tk.X)

            # for c in self.content.children.values():
            #     c.pack_forget()
            #     c.destroy()

            self.content.grid_forget()
            i = self.pack_info()
            ...

        self.content.update()
        self.update()
        self.master.update()


class WbCollapseFrame(ttk.LabelFrame):
    """
    FIXME: Not currently shrinking content
    """

    def __init__(self, root, text="", expanded=True, **kwargs):
        self.text = text
        self.expanded = expanded

        title = "▼ " + text

        super().__init__(root, text=title, **kwargs)

        self.content = ttk.Frame(self)
        self.refresh_state()

        self.bind("<Button-1>", self.toggle_expanded)

    def toggle_expanded(self, dummy):
        print("Toggle " + str(self.expanded))
        self.expanded = not self.expanded
        self.refresh_state()

    def refresh_state(self):
        if self.expanded:
            title = "▼ " + self.text
            self.config(text=title)
            self.content.pack(side=tk.TOP, fill=tk.X)
        else:
            title = "▶︎ " + self.text
            self.config(text=title, height=0)
            self.pack(fill=tk.X, expand=False)
            self.content.pack(fill=tk.X, expand=False)
            self.content.config(height=0)
            self.content.pack_configure(expand=False, fill=tk.X)
            self.pack_configure(expand=False, fill=tk.X)

            # for c in self.content.children.values():
            #     c.pack_forget()
            #     c.destroy()
            while len(self.content.children) > 1:
                next(iter(self.content.children.values())).destroy()
                # self.content.children.keys().[0].destroy()

            self.content.pack_forget()

            # b = tk.Button(self.content, text=".")
            # b.pack()

            i = self.pack_info()
            ...

        self.content.update()
        self.content.pack_propagate(flag=True)
        self.content.update_idletasks()
        self.pack_propagate(flag=True)
        self.update()
        self.update_idletasks()
        self.master.pack_propagate(flag=True)
        self.master.update()
        self.master.update_idletasks()


if __name__ == '__main__':
    root = tk.Tk()
    root.title("Collapse frame test")
    root.geometry("800x600")

    m = WbCollapseFrame(root, text="Container", padding=10)
    m.pack(side=tk.TOP, padx=10, fill=tk.X)

    b = tk.Button(m.content, text="Hello")
    b.pack()
    b = tk.Button(m.content, text="Hello")
    b.pack()
    b = tk.Button(m.content, text="Hello")
    b.pack()

    root.mainloop()
