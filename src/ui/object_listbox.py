"""
A variation on ListBox which contains objects rather than strings.
Actually the base Listbox HAS to use strings - we're maintaining a list of
objects to parallel the visible list of strings - patching insert/delete methods
to ensure that they stay in-step.
"""
import tkinter as tk
from tkinter import ttk

from json_utils import *


class ObjectListBox(tk.Listbox):
    """
    Maintains an internal list of objects in parallel with Listbox's strings.

    Existing methods in the Listbox for selection should all work.
    We just need to override and replace a few methods to ensure we can maintain
    a list of objects whose indices are kept in line with the Listbox's text
    entries.
    """

    def __init__(self, *args, debug=False, **kwargs):
        super().__init__(*args, **kwargs)
        # print("Object listbox")
        self.object_store = []
        self.debug = debug

    def add_object(self, obj, name=None):
        """
        Adds an object to the end of the list.
        You can optionally name the object to specify the name given to it in the
        list. If NOT specified the string representation of the object will be used.
        """
        self.consistency_check()

        if not name:
            name = str(obj)

        self.object_store.append(obj)
        super().insert(tk.END, name)

    def get(self, first: str | int | tuple, last: str | int | None = None, warning=True):
        """
        Maps to super().get() -> str or [str] or None.
        NOTE: Implementation change - this used to map onto get_objects, but that's a bit dangerous because of the
        change in contract - the return is [obj]. Could cause problems if ListBox internally invokes get.
        NOTE2: Porting client code from ListBox - ListBox can return None or a single string,
        whereas get_objects ALWAYS returns an array (even if empty).
        @param warning:
        @param first:
        @param last:
        @return:
        """
        if warning:
            print("Warning: Code ported from ListBox to ObjectListBox, using 'get' (-> str) you MAY wish to switch to "
                  "get_objects.")
        return super().get(first, last)

    def get_objects(self, first: str | int | tuple, last: str | int | None = None) -> []:
        """
        Gets object(s) by indices. First and last are inclusive.
        If ONLY first is specified the object is returned.
        If first AND LAST are specified an array is returned.

        Can throw IndexError on exceeding bounds.

        NOTE:
        Indices form an incremental 'range' and indices in the range follow the
        rules for Python array index look-up (ie. -'ves are permitted)
        ... if you define ranges with -'ve numbers, results could be unexpected.

        NOTE2:
        Apparently - there are other string values you can use in 'get' - we don't support these.
        Index tk.ACTIVE refers to the selected line. If the listbox allows multiple selections, it refers to the
        line that was last selected.
        An index string of the form '@x,y' refers to the line closest to coordinate (x,y) relative to the widget's
        upper left corner.
        https://anzeljg.github.io/rin2/book2/2405/docs/tkinter/listbox.html
        must be active, anchor, end, @x,y, or a number
        """
        if type(first) is tuple:
            sel = first
        else:
            if first == tk.END:  # 'end'
                first = self.size() - 1
            if not last:
                return self.object_store[first]
            if last == tk.END:
                last = self.size() - 1
            sel = range(first, last + 1)
        result = []
        for i in sel:
            result.append(self.object_store[i])
        return result

    def insert(self, index: str | int, *elements: str | float) -> None:
        """
        *** USE insert_object instead ***
        Override the default insert behaviour which we can no longer allow as the
        API is for strings and that would throw-out our object_store.
        """
        if self.debug:
            raise RuntimeError("Use insert_object when using ObjectListBox")
        else:
            self.insert_object(index, *elements)

    def insert_object(self, index: str | int | None, *elements: object) -> None:
        """
        This is intended as a straight replacement for the parent's "insert", but taking
        an object for each entry.
        """
        if index == tk.END:
            index = self.size()
        for element in elements:
            super().insert(index, str(element))
            self.object_store.insert(index, element)
            index += 1

    def get_selected(self) -> [] or None:
        """
        Return the array of selected objects.
        OR None if no selection.
        """
        self.consistency_check()

        sel = self.curselection()
        if sel is None:
            return None

        result = []
        for sel in self.curselection():
            result.append(self.object_store[sel])

        return result

    def delete(self, first: str | int, last: str | int | None = None) -> None:
        """
        Override the Listbox delete to ensure that our object_store is kept
        in step with the 'string' entries we display.
        """
        self.consistency_check()
        size = self.size()
        if size == 0:
            return
        if first == tk.END:
            first = size - 1
        if last == tk.END:
            last = size - 1

        if not last:
            last = first
        super().delete(first, last)
        r = range(first, last + 1)
        for i in reversed(r):
            self.object_store.pop(i)
        self.consistency_check()

    def delete_selected(self):
        """
        Deletes the selected indices
        """
        indices = self.curselection()
        for i in reversed(indices):
            self.delete(i)

    def consistency_check(self):
        """
        Debug - ensure that the internal list of objects is the same length as our
        string list of entries. It MAY be that we have to patch a few more methods in the
        base class to ensure we stay consistent. This is designed (in the short term)
        to catch when this may go wrong.
        """
        size = self.size()
        if size != len(self.object_store):
            print("consistency_check - fail [" + str(size) + ", " + str(len(self.object_store)) + "]")
            raise RuntimeError("ObjectListBox consistency_check failed")

    def empty(self):
        """
        Delete/clear all entries.
        """
        super().delete(0, tk.END)
        self.object_store.clear()

    def index_of_text(self, text):
        """
        Return index of text item:
        https://stackoverflow.com/questions/38459224/is-is-possible-to-search-a-listbox-and-return-an-index-location
        """
        index = -1
        try:
            index = super().get(0, "end").index(text)
        except ValueError:
            pass
        return index


class AutoScrollbar(ttk.Scrollbar):
    # a scrollbar that hides itself if it's not needed.  only
    # works if you use the pack geometry manager.

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def set(self, lo, hi):
        # print(f"AutoScrollbar set: {lo}, {hi}")
        if float(lo) <= 0.0 and float(hi) >= 1.0:
            # print("AutoScrollbar set: pack_forget")
            self.pack_forget()
        else:
            if self.cget("orient") == tk.HORIZONTAL:
                self.pack(fill=tk.X, side=tk.BOTTOM)  # added side option
            else:
                self.pack(fill=tk.Y, side=tk.RIGHT)  # added side option

        super().set(lo, hi)

    def grid(self, **kw):
        raise (tk.TclError, "cannot use grid with this widget")

    def place(self, **kw):
        raise (tk.TclError, "cannot use place with this widget")


class ScrollingObjectListBox(tk.Frame):
    """
    An ObjectListBox with a scrollbar.
    Alas, we can't just add a scrollbar to ObjectListbox - both ObjectListBox and Scrollbar
    are objects which must be in a frame together. We therefore inherit from Frame and
    jump through a couple of hoops to pass-through appropriate kwargs and method calls to
    the composite objects.
    https://stackoverflow.com/questions/74870453/how-to-make-a-scrollable-listbox-tkinter-python

    NOTE: Take care of width if you are using expand=True and fill=BOTH - the autoscrollbar can be pushed off the
    edge of the container. Use width=1 to ensure the scrollbar ONLY disappears at the narrowest width.
    """

    # noinspection SpellCheckingInspection
    def __init__(self, *args, **kwargs):
        # Pass through args applicable to the Frame
        frame_valid = ["width", "height"]
        frame_kw = {k: v for (k, v) in kwargs.items() if k in frame_valid}

        super().__init__(*args, **frame_kw)

        self.scrollbar = AutoScrollbar(self, orient=tk.VERTICAL)

        """
        ListBox options/args 
        background, bd, bg, borderwidth, cursor, exportselection, fg, font, foreground, 
        height, highlightbackground, highlightcolor, highlightthickness, relief, selectbackground, selectborderwidth, 
        selectforeground, selectmode, setgrid, takefocus, width, xscrollcommand, yscrollcommand, listvariable.
        """
        lb_valid = ["background", "bd", "bg", "borderwidth", "cursor", "exportselection", "fg", "font", "foreground",
                    "height", "highlightbackground", "highlightcolor", "highlightthickness", "relief",
                    "selectbackground",
                    "selectborderwidth", "selectforeground", "selectmode", "setgrid", "takefocus", "xscrollcommand",
                    "listvariable", "width"]

        lb_kw = {n: v for (n, v) in kwargs.items() if n in lb_valid}

        self.listbox = ObjectListBox(self, yscrollcommand=self.scrollbar.set, **lb_kw)

        self.scrollbar.config(command=self.listbox.yview)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)  # removed pady=20

        self.listbox.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)  # added side=LEFT and removed pady=20

        # Interesting it would be possible to traverse all ListBox members and promote them to our __dict__
        # but you would pick up a lot of junk...
        # stuff = inspect.getmembers(self.listbox, predicate=inspect.ismethod)

        # Wire-in (inherit) methods from the ObjectListBox, so you can call these and let ObjectListBox do the work
        # This is quite neat and efficient (you don't have to produce glue-code and is robust to signature changes),
        # BUT it is run-time and hides these methods from code-completion.
        # self.__dict__["add_object"] = self.listbox.add_object
        self.__dict__["delete"] = self.listbox.delete
        self.__dict__["delete_selected"] = self.listbox.delete_selected
        self.__dict__["empty"] = self.listbox.empty
        self.__dict__["get_objects"] = self.listbox.get_objects
        self.__dict__["get_selected"] = self.listbox.get_selected
        self.__dict__["index_of_text"] = self.listbox.index_of_text
        self.__dict__["insert"] = self.listbox.insert
        self.__dict__["insert_object"] = self.listbox.insert_object
        # self.__dict__["select_set"] = self.listbox.select_set
        # self.__dict__["select_clear"] = self.listbox.select_clear
        # self.__dict__["curselection"] = self.listbox.curselection
        self.__dict__["size"] = self.listbox.size
        # self.__dict__["get"] = self.listbox.get  # Would bypass the debug warning (could be an init option)

        # This could be tricky depending on what you want to bind (assumed selections), but could be resize
        self.__dict__["bind"] = self.listbox.bind

    def add_object(self, obj, name=None):
        self.listbox.add_object(obj, name)

    def curselection(self):
        return self.listbox.curselection()

    def itemconfig(self, index, **kwargs):
        self.listbox.itemconfig(index, **kwargs)

    def selection_clear(self, **kw):
        self.listbox.selection_clear(**kw)

    def selection_set(self, **kw):
        self.listbox.selection_set(**kw)


import os


class FileFolderListBox(ScrollingObjectListBox):
    def __init__(self, *args, path='.', show_folders=True, show_hidden=False, folder_color=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.path = path
        self.show_folders = show_folders
        self.show_hidden = show_hidden
        self.folder_color = folder_color
        self.on_folder_changed = None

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
                if show:
                    self.add_object(os.path.join(root, file), file)
            break

    def set_path(self, path):
        path = os.path.abspath(path)
        print(f"set_path: {path}")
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
