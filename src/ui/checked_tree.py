import tkinter as tk
from tkinter import ttk

from ui.auto_scrollbar import AutoScrollbar

"""
☐   BALLOT BOX          Unicode: U+2610, UTF-8: E2 98 90
☒   BALLOT BOX WITH X   Unicode: U+2612, UTF-8: E2 98 92
"""
BALLOT_BOX = "\u2610"
BALLOT_BOX_WITH_X = "\u2612"


class CheckedTreeItemDescriptor:
    """
    A class to represent a checked tree item.
    It contains the text and the checked state.
    """

    def __init__(self, parent: "CheckedTree", text, checked=False, obj=None):
        self.parent = parent
        self.text = text
        self.checked = checked
        self.obj = obj

    def set_object(self, obj):
        """
        Set the object associated with this item.
        :param obj: The object to associate with this item.
        """
        self.obj = obj

    def get_object(self):
        """
        Get the object associated with this item.
        :return: The object associated with this item, or None if not set.
        """
        return self.obj


class CheckedTree(ttk.Treeview):
    def __init__(self, master=None, width=10, on_clicked=None, separator='.',
                 unchecked=BALLOT_BOX, checked=BALLOT_BOX_WITH_X, prefix_checks=True, **kwargs):
        """
        :param width: the width of the check list
        :param on_clicked: the optional function if a checkbox is on_clicked. Takes a
                        `iid` parameter.
        :param separator: the item separator (default is `'.'`)
        :param unchecked: the character for an unchecked box (default is
                          "\u2610")
        :param checked: the character for a checked box (default is "\u2612")
        :param prefix_checks: if True, the checkboxes are prefixed to the item text

        Other parameters are passed to the `TreeView`.
        """
        if "selectmode" not in kwargs:
            kwargs["selectmode"] = "none"
        if "show" not in kwargs:
            kwargs["show"] = "tree"
        ttk.Treeview.__init__(self, master, **kwargs)
        self._separator = separator
        self._unchecked = unchecked
        self._checked = checked
        self._clicked = self.toggle if on_clicked is None else on_clicked
        self._prefix_checks = prefix_checks
        self._descriptors = {}

        self.column('#0', width=width, stretch=tk.YES)
        self.bind("<Button-1>", self._item_click, True)

    def _item_click(self, event):
        assert event.widget == self
        x, y = event.x, event.y
        print(f"Clicked at x={x}, y={y}")
        element = self.identify("element", x, y)
        print(f"Element identified: {element}")
        # Choices seen are: "padding", "Treeitem.indicator", "text", ""
        ...
        if element == "tree":
            iid = self.identify_row(y)
            print(f"Identified row: {iid}")
        if element == "text":
            iid = self.identify_row(y)
            self._clicked(iid)

            depth = self.item_depth(iid)
            print(f"Item depth: {depth}")
            bbox = self.bbox(iid)
            print(f"Bounding box: {bbox}")
            text_x = depth * 20
            if (x - text_x) < 30:
                print(f"[X] {text_x} clicked at x={x}, y={y} for item {iid}")
            else:
                print(f"--- {text_x} at x={x}, y={y} for item {iid}")

    def add_item(self, item, obj=None):
        """
        Add an item to the checklist. The item is the list of nodes separated
        by dots: `Item.SubItem.SubSubItem`. **This item is used as `iid`  at
        the underlying `Treeview` level.**
        """
        try:
            parent_iid, text = item.rsplit(self._separator, maxsplit=1)
        except ValueError:
            parent_iid, text = "", item
        self.insert(parent_iid, index='end', iid=item,
                    text=self.generate_text(text, False), open=True)
        self._descriptors[item] = CheckedTreeItemDescriptor(self, text, checked=False, obj=obj)

    def item_depth(self, iid):
        """
        Get the depth of the item `iid` in the tree.
        :param iid: The item identifier.
        :return: The depth of the item.
        """
        return iid.count(self._separator)

    def toggle(self, iid):
        """
        Toggle the checkbox `iid`
        """
        state, text = self.get_state(iid)
        self.item(iid, text=self.generate_text(text, not state))

    def checked(self, iid) -> bool:
        """
        Return True if checkbox `iid` is checked
        """
        state, text = self.get_state(iid)
        return state

    def check(self, iid):
        """
        Check the checkbox `iid`
        """
        state, text = self.get_state(iid)
        self.item(iid, text=self.generate_text(text, True))

    def uncheck(self, iid):
        """
        Uncheck the checkbox `iid`
        """
        state, text = self.get_state(iid)
        self.item(iid, text=self.generate_text(text, False))

    def get_state(self, iid) -> (bool, str):
        """
        Get the state of the checkbox
        :return: a tuple (checked, text)
        """
        text = self.item(iid, "text")
        checked = False
        if self._prefix_checks:
            if text.startswith(self._unchecked):
                checked = False
                text = text[2:]
            elif text.startswith(self._checked):
                checked = True
                text = text[2:]
        else:
            if text[-1] == self._unchecked:
                checked = False
                text = text[:-2]
            elif text[-1] == self._checked:
                checked = True
                text = text[:-2]
        return checked, text

    def get_selected_items(self):
        """
        Get the selected items in the treeview.
        :return: a list of selected item iids
        """
        return self.selection()

    def generate_text(self, text, checked):
        """
        Generate the text for the checkbox `text` with the checkbox
        """
        if self._prefix_checks:
            if checked:
                result = self._checked + " " + text
            else:
                result = self._unchecked + " " + text

        else:
            return text[:-1] + " " + self._checked

        return result

    def get_descriptor_by_id(self, iid):
        """
        Get the descriptor associated with the item `iid`.
        :param iid: The item identifier.
        :return: The CheckedTreeItemDescriptor associated with the item, or None if not found.
        """
        return self._descriptors.get(iid, None)

    def get_object_by_id(self, iid):
        """
        Get the object associated with the item `iid`.
        :param iid: The item identifier.
        :return: The object associated with the item, or None if not found.
        """
        descriptor = self.get_descriptor_by_id(iid)
        if descriptor is not None:
            return descriptor.get_object()

        return None

    def delete(self, *items):
        """
        Delete the items with identifiers `items`.
        :param items: The item identifiers to delete.
        """
        for item in items:
            if item in self._descriptors:
                self._descriptors[item].set_object(None)  # type: ignore
                del self._descriptors[item]
            super().delete(item)

    def get_checked_items(self):
        """
        Get the checked items in the treeview.
        :return: a list of item iids that are checked
        """
        return [iid for iid, desc in self._descriptors.items() if desc.checked]


class ScrollingCheckedTree(ttk.Frame):
    """
    A scrolling checked tree
    """

    def __init__(self, *args, width=10, on_clicked=None, separator='.',
                 unchecked=BALLOT_BOX, checked=BALLOT_BOX_WITH_X, prefix_checks=True, **kwargs):
        # Pass through args applicable to the Frame
        frame_valid = ["width", "height"]
        frame_kw = {k: v for (k, v) in kwargs.items() if k in frame_valid}

        super().__init__(*args, **frame_kw)

        self.scrollbar = AutoScrollbar(self, orient=tk.VERTICAL)

        """
        Treeview options/args 
        """
        tree_valid = ["columns", "cursor", "displaycolumns", "height", "name", "padding", "selectmode",
                      "show", "style", "takefocus", "xscrollcommand",
                      "width"]

        tree_kw = {n: v for (n, v) in kwargs.items() if n in tree_valid}

        ttk.Treeview()
        self.treeview = CheckedTree(self, yscrollcommand=self.scrollbar.set,
                                    width=width, on_clicked=on_clicked, separator=separator,
                                    unchecked=unchecked, checked=checked, prefix_checks=prefix_checks, **tree_kw)

        self.scrollbar.config(command=self.treeview.yview)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)  # removed pady=20

        self.treeview.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)  # added side=LEFT and removed pady=20

    def add_item(self, item, obj=None):
        """
        Add an item to the checklist. The item is the list of nodes separated
        by dots: `Item.SubItem.SubSubItem`. **This item is used as `iid`  at
        the underlying `Treeview` level.**
        """
        self.treeview.add_item(item, obj)

    def toggle(self, iid):
        """
        Toggle the checkbox `iid`
        :param iid: The item identifier to toggle.
        """
        self.treeview.toggle(iid)

    def get_tree(self):
        """
        Get the underlying treeview.
        :return: The CheckedTree instance.
        """
        return self.treeview

    def get_object_by_id(self, iid):
        """
        Get the object associated with the item `iid`.
        :param iid: The item identifier.
        :return: The object associated with the item, or None if not found.
        """
        return self.treeview.get_object_by_id(iid)

    def delete(self, *iid):
        """
        Delete the item with identifier `iid`.
        :param iid: The item identifier to delete.
        """
        self.treeview.delete(*iid)

    def clear(self):
        """
        Clear all items from the treeview.
        """
        self.delete(*self.treeview.get_children())
