import math
import tkinter as tk
from tkinter import ttk

import oo_utils


class VerticalScrollFrame(ttk.Frame):
    def __init__(self, parent, **kwargs):
        ttk.Frame.__init__(self, parent, **kwargs)
        # The highlightthikness and relief="flat" are to remove the border around the canvas
        self.canvas = tk.Canvas(self, borderwidth=0,
                                highlightthickness=0, relief="flat")
        self.content_frame = ttk.Frame(self.canvas, borderwidth=0)
        self.vsb = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.vsb.set)

        self.vsb.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.canvas.create_window((4, 4), window=self.content_frame, anchor="nw",
                                  tags="self.frame")

        self.content_frame.bind("<Configure>", self.onFrameConfigure)
        self.canvas.bind('<Enter>', self._bind_to_mousewheel)
        self.canvas.bind('<Leave>', self._unbind_mousewheel)
        self._bind_to_mousewheel(None)

    def _bind_to_mousewheel(self, event):
        self.bind_all("<MouseWheel>", self._on_mousewheel)
        # print("Bound")

    def _unbind_mousewheel(self, event):
        self.unbind_all("<MouseWheel>")
        # print("Unbound")

    def destroy(self):
        self._unbind_mousewheel(None)
        super().destroy()

    @staticmethod
    def normalise_mouse_scroll(in_delta) -> int:
        # The stackoverflow page (https://stackoverflow.com/questions/17355902/tkinter-binding-mousewheel-to-scrollbar)
        # had a Windows solution involving event.delta/120...
        # This doesn't seem to work for Mac at least where delta is an int +/- (approx <6).
        # As there's an order-of-magnitude difference in these cases, we'll just assume 'pathological' (Mac) values
        # >=120 MUST be Win and scale down.

        # NOTE: copysign returns a float with the magnitude of the first param with the sign of the second
        sign = math.copysign(1, in_delta)
        mag = math.copysign(in_delta, 1)
        if mag >= 120:
            mag = mag / 120

        delta = math.copysign(mag, sign)
        return int(delta)

    def _on_mousewheel(self, event):
        delta = VerticalScrollFrame.normalise_mouse_scroll(event.delta) * -1
        # print(str(delta))

        # FIXME: Throws an exception. This is because the canvas is destroyed when the frame is destroyed. (AI text)
        """
        Traceback (most recent call last):
  File "/opt/homebrew/Cellar/python@3.11/3.11.10/Frameworks/Python.framework/Versions/3.11/lib/python3.11/tkinter/__init__.py", line 1967, in __call__
    return self.func(*args)
           ^^^^^^^^^^^^^^^^
  File "/Users/rwn08/dev/python_logtools/src/ui/vertical_scroll_frame.py", line 56, in _on_mousewheel
    self.canvas.yview_scroll(delta, "units")
  File "/opt/homebrew/Cellar/python@3.11/3.11.10/Frameworks/Python.framework/Versions/3.11/lib/python3.11/tkinter/__init__.py", line 2013, in yview_scroll
    self.tk.call(self._w, 'yview', 'scroll', number, what)
_tkinter.TclError: invalid command name ".!testrunview.!checkedfilelist.!checkboxlist.!canvas"
        """
        if self.canvas:
            self.canvas.yview_scroll(delta, "units")

    def onFrameConfigure(self, event):
        """Reset the scroll region to encompass the inner frame"""
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def get_content_frame(self):
        return self.content_frame

    def get_content_frame_children(self):
        return self.content_frame.winfo_children()


class ObjectCheckbox(ttk.Checkbutton):
    def __init__(self, parent, obj=None, on_toggle=None, **kwargs):
        super().__init__(parent, **kwargs, command=self._on_toggle)
        self.obj = obj
        self.int_var = kwargs.get('variable')
        self.on_toggle = on_toggle

    def __str__(self):
        return f"Checkbox, obj: {str(self.obj)} - checked {self.int_var.get()}"

    def _on_toggle(self):
        if self.on_toggle:
            self.on_toggle(self)

        # We wish to invoke the _on_checkbox_toggle method of the CheckboxList that contains this checkbox.
        # That is self.master.master.master - however, we allow arbitrary nesting to the first object that
        # implements _on_checkbox_toggle
        next_master = self.master
        while next_master and not oo_utils.has_method(next_master, "_on_checkbox_toggle"):
            next_master = next_master.master

        if next_master:
            next_master._on_checkbox_toggle(self)

    def check(self):
        self.int_var.set(1)

    def uncheck(self):
        self.int_var.set(0)


class CheckboxList(VerticalScrollFrame):
    def __init__(self, parent, *, on_checkbox_toggle=None, **kwargs):
        super().__init__(parent, **kwargs)
        self.check_boxes = []
        self.on_checkbox_toggle = on_checkbox_toggle

    def add_checkbox(self, text, obj=None, **options):
        var = tk.IntVar()
        if not text:
            text = str(obj)

        checkbox = ObjectCheckbox(self.content_frame, text=text, variable=var, **options)
        checkbox.pack(side=tk.TOP, padx=2, pady=2, anchor=tk.W)
        checkbox.obj = obj

        self.check_boxes.append(checkbox)

        return checkbox

    def add_label(self, text, obj=None, **options):
        # FIXME: Doesn't toggle state on click
        # var = tk.IntVar()
        if not text:
            text = str(obj)

        label = tk.Label(self.content_frame, text=text, **options)
        label.pack(side=tk.TOP, padx=2, pady=2, anchor=tk.W)
        label.obj = obj

        label.bind("<Button-1>", lambda e: self._on_label_toggle(label))

        # self.check_boxes.append(checkbox)

        return label

    def remove_checkbox(self, checkbox):
        self.check_boxes.remove(checkbox)
        checkbox.destroy()

    def get_checked_boxes(self):
        return [cb for cb in self.check_boxes if cb.int_var.get() == 1]

    def get_checked_objects(self):
        return [cb.obj for cb in self.check_boxes if cb.int_var.get() == 1]

    def count_checked(self):
        return len(self.get_checked_boxes())

    def _on_checkbox_toggle(self, checkbox):
        print("Toggled: " + str(checkbox))
        print("  Checked: " + str(self.count_checked()))

        if self.on_checkbox_toggle:
            self.on_checkbox_toggle(checkbox)

    def _on_label_toggle(self, label):
        # FIXME: Doesn't toggle state on click
        print("Toggled: " + str(label))
        print("  Checked: " + str(self.count_checked()))

        ink = label.cget("foreground")
        print(ink)
        if ink == "black":
            ink = "red"
        else:
            ink = "black"

        label.configure(foreground=ink)

        if self.on_checkbox_toggle:
            self.on_checkbox_toggle(label)

    def check_all(self):
        for cb in self.check_boxes:
            cb.int_var.set(1)

    def uncheck_all(self):
        for cb in self.check_boxes:
            cb.int_var.set(0)
