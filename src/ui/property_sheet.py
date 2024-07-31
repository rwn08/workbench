import tkinter as tk
from enum import Enum
from functools import partial
from tkinter import StringVar, IntVar, ttk, Label, Entry

from ui.int_spinbox import IntSpinbox


class PropertyType(Enum):
    ENTRY = 0
    COMBO = 1
    CHECKBOX = 2
    SPINBOX = 3
    LABEL = 4


class PropertyItem:
    """
    The model for an item in a property sheet.

    TODO: Add fonts
    TODO: Add color
    TODO: Add option for populate list function (combos)
    TODO: Add description (for tool tip)
    TODO: Add validator (fn)
    TODO: Add icons?
    """

    def __init__(self, parent: "PropertySheet", name: str, *, value: str = "", int_value: int = 0, on_changed=None,
                 property_type: PropertyType = PropertyType.ENTRY, min_val: int = 0, max_val: int = 100, tag=None):
        self.parent = parent
        self.name = name
        self.on_changed = on_changed  # fn(self) -> bool: True=Consumed (don't propagate to global handler)
        self.on_opening = None  # For combos as the dropdown is opened (can re-evaluate values for example).

        # Review: Type specific stuff - possible case for sub-classing
        self.type = property_type
        self.value = StringVar(value=value)
        self.int_value = IntVar(value=int_value)  # Value of Checkbox is Int (representing bool)
        self.choices = None  # Combo choices
        self.editable = False  # Combo editable
        self.max_val = max_val
        self.min_val = min_val
        self.tag = tag  # Can be used for an ID or arbitrary object

        self.label = None  # The label (prompt)
        self.edit = None  # The control (once instantiated)

    def on_changed_int_handler(self, idx, val, op):
        """
        Calls the supplied "on_changed" member (if used).
        If there is None OR it returns False(=Not-consumed) the handler in the parent is called.
        @param idx: Internal variable name
        @param val:
        @param op: w - write
        """
        print("Changed int idx:" + str(idx) + " val:" + str(val) + " op:" + str(op))
        print(" " + str(self.int_value.get()))

        self._on_changed_bubble_up_handler()

    def on_changed_text_handler(self, idx, val, op):
        """
        Calls the supplied "on_changed" member (if used).
        If there is None OR it returns False(=Not-consumed) the handler in the parent is called.
        @param idx: Internal variable name
        @param val:
        @param op: w - write
        """
        print("Changed text idx:" + str(idx) + " val:" + str(val) + " op:" + str(op))
        if self.type is PropertyType.SPINBOX:
            # You CAN delete all text from SPINBOX OR put non-numeric text it it - we get exceptions
            #   It MUST be possible to delete text.
            value = self.value.get()

            try:
                result = int(value)
                # Note - this doesn't range check
            except ValueError:
                result = 0

            self.int_value.set(result)
            # Don't bubble-up here, changing the int will bubble the result
            return
        else:
            print(" " + str(self.value.get()))

        self._on_changed_bubble_up_handler()

    def _on_changed_bubble_up_handler(self):

        # Call local on_changed is supplied - if it returns True (consumed) don't call the generic in the parent.
        result = False  # NOT consumed

        if self.on_changed:
            result = self.on_changed(self)

        if result is False:
            self.parent.on_changed_handler(self)

    def get_value(self) -> str or int:
        """
        The control's value in most cases text, but CHECKBOX and SPINBOX return int
        @return:
        """
        if self.type is PropertyType.CHECKBOX:
            return self.int_value.get()
        if self.type is PropertyType.SPINBOX:
            return self.int_value.get()

        return self.value.get()

    def __str__(self):
        return self.name + ": " + self.value.get()

    def set_value(self, value):
        if self.type is PropertyType.CHECKBOX:
            self.int_value.set(value)
        elif self.type is PropertyType.SPINBOX:
            self.value.set(str(value))
        else:
            self.value.set(value)

    def set_on_changed(self, on_changed):
        self.on_changed = on_changed

    def set_on_opening(self, on_opening):
        self.on_opening = on_opening

    def call_on_opening(self):
        print("call_on_opening")
        if self.on_opening:
            self.on_opening()


class PropertySheet(ttk.Frame):
    """
    A property sheet (after MS .NET property sheet). A 2 column grid of NV pairs, where the values can be typed.
    """

    def __init__(self, parent, entries: [str] or None = None, on_changed=None, **kwargs):
        super().__init__(parent, **kwargs)

        self.on_changed = on_changed
        self.entries: [PropertyItem] = []

        # This forces the right column to expand
        self.grid_columnconfigure(1, weight=1)

        if entries:
            for item in entries:
                self.add_entry(item)

    def on_changed_handler(self, property_item):
        print("Default on_changed handler: " + str(property_item))
        if self.on_changed:
            self.on_changed(property_item)

    def add_entry(self, name, value: str = "", on_changed=None, tag=None, v_space=2):
        item = PropertyItem(self, name, value=value, on_changed=on_changed, tag=tag)
        return self.add_item(item, v_space=v_space)

    def add_combo(self, name, value: str = "", choices: [str] or None = None, on_changed=None, editable=False,
                  v_space=2):
        item = PropertyItem(self, name, value=value, on_changed=on_changed, property_type=PropertyType.COMBO)
        item.choices = choices
        item.editable = editable
        return self.add_item(item, v_space=v_space)

    def add_check(self, name, value: int = 0, on_changed=None, v_space=2):
        item = PropertyItem(self, name, int_value=value, on_changed=on_changed, property_type=PropertyType.CHECKBOX)
        return self.add_item(item, v_space=v_space)

    def add_spinbox(self, name, value: int = 0, on_changed=None, min_val: int = 0, max_val: int = 100, v_space=2):
        item = PropertyItem(self, name, int_value=value, on_changed=on_changed, property_type=PropertyType.SPINBOX,
                            min_val=min_val, max_val=max_val)
        return self.add_item(item, v_space=v_space)

    def add_label(self, name, value: str = "", v_space=2):
        """
        A label has NAME and VALUE - so it can act as column headings
        @param name:
        @param value:
        @param v_space:
        @return:
        """
        item = PropertyItem(self, name, value=value, property_type=PropertyType.LABEL)
        return self.add_item(item, v_space=v_space)

    def add_item(self, item, v_space=2):
        self.entries.append(item)

        i = len(self.entries) - 1

        item.label = ttk.Label(self, text=item.name)

        match item.type:
            case PropertyType.ENTRY:
                item.edit = Entry(self, textvariable=item.value, width=5)
            case PropertyType.COMBO:
                state = "readonly"
                if item.editable:
                    state = "normal"
                item.edit = ttk.Combobox(self, values=item.choices, textvariable=item.value, state=state,
                                         postcommand=item.call_on_opening)
            case PropertyType.CHECKBOX:
                item.edit = ttk.Checkbutton(self, variable=item.int_value)
            case PropertyType.LABEL:
                item.edit = ttk.Label(self, textvariable=item.value)
            case _:
                item.edit = IntSpinbox(self, textvariable=item.int_value, from_=item.min_val, to=item.max_val)

        pad_y = (v_space, 0)

        item.label.grid(column=0, row=i, sticky=tk.W, padx=(2, 0), pady=pad_y)
        item.edit.grid(column=1, row=i, sticky=tk.EW, padx=(0, 2), pady=pad_y)

        # Trace writes to BOTH string and int values (although only one will be changing)
        item.value.trace('w', item.on_changed_text_handler)
        item.int_value.trace('w', item.on_changed_int_handler)

        return item

    def remove_item(self, item):
        try:
            self.entries.remove(item)
            item.label.destroy()
            item.edit.destroy()
        except ValueError:
            ...

    def empty(self):
        while len(self.entries):
            self.remove_item(self.entries[0])

    def set_on_changed(self, on_changed):
        self.on_changed = on_changed
