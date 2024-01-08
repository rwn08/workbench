"""
A variation on ListBox which contains objects rather than strings.
Actually the base Listbox HAS to use strings - we're maintaining a list of
objects to parallel the visible list of strings - patching insert/delete methods
to ensure that they stay in-step.
"""
import tkinter as tk
from tkinter import ttk


class ObjectListBox(tk.Listbox):
    """
    Maintains an internal list of objects in parallel with Listbox's strings.

    Existing methods in the Listbox for selection should all work.
    We just need to override and replace a few methods to ensure we can maintain
    a list of objects whose indices are kept in line with the Listbox's text
    entries.
    """

    def __init__(self, *args, vertical_scrollbar=True, **kwargs):
        super().__init__(*args, **kwargs)
        # print("Object listbox")
        self.object_store = []

        if vertical_scrollbar:
            ...
            # DRAT! We need to put this and the ListBox into a container - scrollbar collapses the ListBox
            # scrollbar = ttk.Scrollbar(self, orient='vertical')
            # scrollbar.pack(side=tk.RIGHT, fill=tk.BOTH)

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
        super().insert('end', name)

    def get_objects(self, first: str | int, last: str | int | None = None):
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
        raise RuntimeError("Use insert_object when using ObjectListBox")

    def insert_object(self, index: str | int | None, *elements: object) -> None:
        """
        This is intended as a straight replacement for the parent's "insert", but taking
        an object for each entry.
        """
        if index == 'end':
            index = self.size()
        for element in elements:
            super().insert(index, str(element))
            self.object_store.insert(index, element)
            index += 1

    def get_selected(self):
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
        if first == 'end':
            first = size - 1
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
            index = self.get(0, "end").index(text)
        except ValueError:
            pass
        return index
