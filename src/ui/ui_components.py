import os
import tkinter as tk
from enum import IntEnum
from pathlib import Path
from tkinter import ttk

from PIL import Image, ImageTk

from glassuisettings import GlassUiSettings
from ui.tk_utils import TkUtils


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
    return os.path.abspath(os.path.join(_src_path(), "../res"))


def get_resource_path(resource_file_name):
    """
    NOTE: This is dependent on project structure - if folders are moved, this will need updating.
    @return: The full path of a resource file in <project>/res folder
    """
    return os.path.join(get_resource_folder_path(), resource_file_name)


def get_photo_image_resource_modal(resource_file_name, modal=True):
    """
    Gets the PhotoImage resource suitable for the ui light/dark mode.
    Requires the resource to be in the form <name>_dark.<ext> for the dark version.
    @param resource_file_name:
    @param modal: If True then check if the UI is dark mode and use the dark version of the resource.
    @return: image or None
    """
    result = None

    image = get_image_resource_modal(resource_file_name, modal=modal)
    if image:
        # Convert the PIL image to a PhotoImage
        result = ImageTk.PhotoImage(image)

    return result


def get_image_resource_modal(resource_file_name, modal=True):
    """
    Gets the image resource suitable for the ui light/dark mode.
    Requires the resource to be in the form <name>_dark.<ext> for the dark version.
    @param resource_file_name:
    @param modal: If True then check if the UI is dark mode and use the dark version of the resource.
    @return: image or None
    """
    result = None

    if modal:
        # See if we need the dark version of a resource (light ui -> dark resource)
        is_dark = TkUtils.is_ui_dark_mode()
        # print(f"UI dark mode: {is_dark}")
        if not is_dark:
            dark_file_name = resource_file_name.replace(".", "_dark.")
            result = get_image_resource(dark_file_name)

            if result:
                return result

    return get_image_resource(resource_file_name)


def get_image_resource(resource_file_name):
    """
    NOTE: This is dependent on project structure - if folders are moved, this will need updating.
    @return: The image from <project>/res folder
    """
    result = None
    resource_path = get_resource_path(resource_file_name)
    if os.path.isfile(resource_path):
        result = Image.open(resource_path)
    else:
        print(f"Image resource NOT found: {resource_path}")

    return result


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
        self.settings: GlassUiSettings | None = settings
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


class DialogResultCode(IntEnum):
    OK = 1
    CANCEL = 0
    YES = 2
    NO = 3
    ABORT = 4
    RETRY = 5
    IGNORE = 6
    YES_TO_ALL = 7
    NO_TO_ALL = 8
    SKIP = 9
    TRY_AGAIN = 10
    CONTINUE = 11
    CLOSED = 12


class DialogResult:

    def is_ok(self):
        return self.code == DialogResultCode.OK

    def is_cancel(self):
        return self.code == DialogResultCode.CANCEL

    def is_closed(self):
        return self.code == DialogResultCode.CLOSED

    def is_yes(self):
        return self.code == DialogResultCode.YES

    def is_no(self):
        return self.code == DialogResultCode.NO

    def is_abort(self):
        return self.code == DialogResultCode.ABORT

    def is_retry(self):
        return self.code == DialogResultCode.RETRY

    def is_ignore(self):
        return self.code == DialogResultCode.IGNORE

    def is_yes_to_all(self):
        return self.code == DialogResultCode.YES_TO_ALL

    def is_no_to_all(self):
        return self.code == DialogResultCode.NO_TO_ALL

    def is_skip(self):
        return self.code == DialogResultCode.SKIP

    def is_try_again(self):
        return self.code == DialogResultCode.TRY_AGAIN

    def is_continue(self):
        return self.code == DialogResultCode.CONTINUE

    def __init__(self, code: DialogResultCode = DialogResultCode.OK, value=None):
        self.code = code
        self.value = value
