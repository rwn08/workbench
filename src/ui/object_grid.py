import _tkinter
from tkinter import ttk
import tkinter as tk
from ui.wbtreeview import WbTreeView


class ObjectGrid(WbTreeView):
    """
    A tree/grid which stores arbitrary objects with each entry.
    Also permits item reordering.

    Based on:
    https://stackoverflow.com/questions/11570786/tkinter-treeview-drag-and-drop
    """

    def __init__(self, *args, **kwargs):
        kwargs.pop("padding", None)  # Remove any padding args
        super().__init__(*args, **kwargs, padding=(0, 0, 16, 0))
        self.i = 0  # The count of objects added
        self.on_moved = None
        self.objects = {}

        self.drag_can_change_parentage = False

        self.bind("<ButtonPress-1>", self.bDown)
        self.bind("<ButtonRelease-1>", self.bUp, add='+')
        self.bind("<B1-Motion>", self.bMove, add='+')

        self.menu = tk.Menu(self, tearoff=0)
        self.bind("<Button-2>", self.do_popup)

    def get_menu(self):
        return self.menu

    def do_popup(self, event, iid=1):
        print("Do pop id=" + str(iid))

        # if self.on_pre_open:
        #     self.on_pre_open(self)

        m = self.menu
        widget: ttk.Widget = event.widget
        x1 = widget.winfo_x()
        y1 = widget.winfo_y()

        print(f"Event root: {event.x_root}x{event.y_root}   - in root?")
        print(f"Event x,y: {event.x}x{event.y}              - in widget")
        print(f"Widget info x,y: {x1}x{y1}                  - widget in parent")

        try:
            m.tk_popup(event.x_root, event.y_root)
        finally:
            m.grab_release()

    def empty(self):
        self.delete(*self.get_children())
        self.objects.clear()

    def set_on_moved(self, on_moved):
        self.on_moved = on_moved

    def add_object(self, parent='', *, obj="None", text="", values=()):
        self.i += 1
        i = self.i

        ii = self.insert(parent, 'end', iid='line%i' % i, text=text, values=values)
        print(str(ii))

        self.objects[ii] = obj
        return ii

    def get_selected_objects(self):
        """
        @return: A list of the selected objects (not the grid items - that's selection())
        """
        result = []

        ids = self.selection()
        for id in ids:
            obj = self.objects.get(id)
            if obj:
                result.append(obj)

        return result

    def bDown_Shift(self, event):
        tv = event.widget
        select = [tv.index(s) for s in tv.selection()]
        select.append(tv.index(tv.identify_row(event.y)))
        select.sort()
        for i in range(select[0], select[-1] + 1, 1):
            tv.selection_add(tv.get_children()[i])

    def bDown(self, event):
        tv = event.widget
        if tv.identify_row(event.y) not in tv.selection():
            tv.selection_set(tv.identify_row(event.y))

    def bUp(self, event):
        tv = event.widget
        if tv.identify_row(event.y) in tv.selection():
            tv.selection_set(tv.identify_row(event.y))

    def bUp_Shift(self, event):
        pass

    def bMove(self, event):
        tv = event.widget
        row_iid = tv.identify_row(event.y)
        target_parent = tv.parent(row_iid)
        moveto_idx = tv.index(row_iid)
        # print("M " + "[" + row_iid + "] " + str(moveto_idx) + " " + str(tv.selection()))
        for s in tv.selection():
            if s is not moveto_idx:
                parent = tv.parent(s)
                if self.drag_can_change_parentage or parent == target_parent:
                    tv.move(s, target_parent, moveto_idx)

        if self.on_moved:
            self.on_moved()

    def find_object_id(self, obj):
        for key, value in self.objects.items():
            if value == obj:
                return key
        return None

    def get_object(self, iid):
        return self.objects.get(iid)

    def style_grid_item(self, obj, *, tags=None, modify_tags=None):
        # Add None safety
        if not obj:
            return
        iid = self.find_object_id(obj)
        # Items can be removed from grid - so check
        if iid:
            try:
                if modify_tags:
                    tags = self.item(iid, "tags")
                    tags = create_modify_tags(tags, modify_tags)
                self.item(iid, tags=tags)
            except _tkinter.TclError:
                # Results when iid is NOT found - the item *could* have been deleted as the update kicked-in.
                print(f"Exception TclError in style_grid_item - often iid not found {iid}")
                ...

    def on_selection_update(self, item):
        """
        Client code can optionally call this when the selection changes. This provides a common hook for the client to
        perform updates (column headings, etc) based on the selection.
        """
        pass


def create_modify_tags(orig_tags, tags):
    """
    Take the existing (tkinter) tags and remove tags prefixed '-' and add tags NOT '-' prefixed.
    To get orig_tags:
        orig_tags = self.item(iid, "tags")
    @param iid:
    @param tags: list of tags
    @return: [tags]
    """
    if not tags:
        if orig_tags is None:
            return None
        return tuple(orig_tags)
    if type(tags) is str:
        tags = [tags]

    result = []
    for tag in orig_tags:
        if '-' + tag not in tags:
            result.append(tag)

    for tag in tags:
        if tag[0:1] != '-':
            if tag not in result:
                result.append(tag)

    return tuple(result)
