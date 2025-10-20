import tkinter as tk
from enum import Enum
from functools import partial
from tkinter import StringVar, IntVar, ttk, Label, Entry

import string_utils
from ui.int_spinbox import IntSpinbox
from ui.tooltip import Tooltip
from ui.wbscrolledtext import WbScrolledText


class PropertyType(Enum):
    ENTRY = 0
    COMBO = 1
    CHECKBOX = 2
    SPINBOX = 3
    LABEL = 4


class IDescribableProperties:
    """
    An interface for classes to update a descriptor table with PropertyDescriptors appropriate for its attributes.
    """

    @classmethod
    def describe_properties(cls, property_table: "PropertyDescriptorTable"):
        ...


class PropertyDescriptor:
    """
    A descriptor for a specific property sheet attribute.
    """

    def __init__(self, attribute, force_type=None, hidden=False, prompt_text=None,
                 options_generator=None, options_filter=None, style=None, read_only=False, lines=1, tip_text=None,
                 annotation=None, annotation_color=None):
        self.attribute = attribute  # Name of object attribute we're describing
        self.force_type = force_type  # Force the control to be a particular type (e.g. bool). Useful for nullables.
        self.hidden = hidden  # Hide this attribute
        self.read_only = read_only
        self.prompt_text = prompt_text  # Prompt text for the attribute
        self.options_generator = options_generator
        self.options_filter = options_filter
        self.lines = lines
        self.tool_tip_text = tip_text
        self.annotation = annotation
        self.annotation_color = annotation_color

        # If property style is str (uses template) it will be expanded by the PropertyDescriptorTable upon adding.
        if style is None:
            style = PropertyStyle()
        self.style: str | PropertyStyle = style


class PropertyStyle:
    """
    A style for a property sheet entry (could be applied to any attribute)
    """

    def __init__(self, prompt_text_color=None, item_text_color=None):
        self.prompt_text_color = prompt_text_color
        self.item_text_color = item_text_color

    def update_style(self, new_style):
        attributes = ["prompt_text_color", "item_text_color"]
        for a in attributes:
            self.smart_update_attribute(a, new_style)

    def smart_update_attribute(self, attribute, new_style):
        """
        A copy of an attribute from new_style ONLY if the style defines it (non-None).
        @param attribute:
        @param new_style:
        @return:
        """
        if hasattr(new_style, attribute):
            val = getattr(new_style, attribute)
            if val is not None:
                setattr(self, attribute, val)


class PropertyDescriptorTable:
    def __init__(self):
        # dict key cls of dict key attribute of PropertyDescriptor
        self.descriptors = {}
        # dict key style_name of PropertyStyle
        self.style_templates = {}

    def populate_for_class(self, cls):
        cls_dict = self.descriptors.get(cls)
        if cls_dict:
            # Done already
            return
        if issubclass(cls, IDescribableProperties):
            cls.describe_properties(self)

    def expand_style(self, prop: PropertyDescriptor):
        if type(prop.style) is str:
            style_name = prop.style
            style_entry = self.style_templates.get(style_name)
            if style_entry:
                prop.style = PropertyStyle()
                prop.style.update_style(style_entry)
            else:
                print("property style template undefined: " + style_name)

    def add(self, cls, prop_descriptors):
        if type(prop_descriptors) is PropertyDescriptor:
            prop_descriptors = [prop_descriptors]

        cls_dict = self.get_or_create_class_descriptor(cls)

        for prop in prop_descriptors:  # type: PropertyDescriptor
            # add
            key = prop.attribute
            if key:
                self.expand_style(prop)
                cls_dict[key] = prop

    def add_style_template(self, style: str, template: PropertyStyle):
        self.style_templates[style] = template

    def get_or_create_class_descriptor(self, cls):
        cls_dict = self.descriptors.get(cls)
        if cls_dict is None:
            cls_dict = {}
            self.descriptors[cls] = cls_dict
        return cls_dict

    @staticmethod
    def safe_get_descriptor(descriptor: "PropertyDescriptorTable", cls, attribute) -> PropertyDescriptor | None:
        if descriptor:
            return descriptor.get_descriptor(cls, attribute)
        return None

    def get_descriptor(self, cls, attribute) -> PropertyDescriptor | None:
        result = None
        cls_dict = self.descriptors.get(cls)
        if cls_dict:
            result = cls_dict.get(attribute)
        return result

    def update(self, cls, attribute, style):
        cls_dict = self.get_or_create_class_descriptor(cls)
        prop = cls_dict.get(attribute)
        if not prop:
            print("No styling to update - creating: " + str(cls) + ", " + attribute)
            prop = PropertyDescriptor(attribute)
            cls_dict[attribute] = prop
        style_item = self.style_templates.get(style)
        if not style_item:
            print("No defined style: " + style)
            return
        prop.style.update_style(style_item)


class PropertyItem:
    """
    The model for an item in a property sheet.

    TODO: Add fonts
    TODO: Add validator (fn)
    TODO: Add icons?
    """

    def __init__(self, parent: "PropertySheet", name: str, *, value: str = "", int_value: int = 0, on_changed=None,
                 property_type: PropertyType = PropertyType.ENTRY, min_val: int = 0, max_val: int = 100, tag=None,
                 descriptor: PropertyDescriptor = None, mask=False):
        self.parent = parent
        self.name = name
        self.on_changed = on_changed  # fn(self) -> bool: True=Consumed (don't propagate to global handler)
        self.on_opening = None  # For combos as the dropdown is opened (can re-evaluate values for example).

        # Review: Type specific stuff - possible case for sub-classing
        self.type = property_type
        self.value = StringVar(value=value)
        self.int_value = IntVar(value=int_value)  # Value of Checkbox is Int (representing bool)
        self.choices = None  # Combo choices
        self.combo_editable = False  # Combo editable
        self.max_val = max_val
        self.min_val = min_val
        self.tag = tag  # Can be used for an ID or arbitrary object
        self.descriptor = descriptor
        self.mask = mask  # Entry mask (passwords etc)
        self.mask_char = "\u2022"  # bullet, "\u25CF"  # Black Circle

        self.label = None  # The label (prompt)
        self.edit = None  # The control (once instantiated)

        self.annotation_item: PropertyItem | None = None  # Annotation item (PropertyItem) (if any)

        # Low-tech thread safety:
        #   Set update_lock if you're going to change the value of the control
        #   The destructor asserts flag_to_destroy then checks update_lock
        self.update_lock = False
        self.flag_to_destroy = False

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

        # Call local on_changed if supplied - if it returns True (consumed) don't call the generic in the parent.
        result = False  # NOT consumed

        if self.on_changed:
            result = self.on_changed(self)

        if result is False:
            self.parent.on_changed_handler(self)

    def get_value(self) -> str | int:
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
            if value is None:
                value = 0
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

        if self.descriptor:
            if self.descriptor.options_generator:
                options = self.descriptor.options_generator(self)

                # If we have a filter which DOES NOT exactly match an option item - filter
                if self.descriptor.options_filter is True:
                    text = self.get_value().strip()
                    print(str(options))
                    print('[' + text + "]")
                    if text:
                        if text not in options:
                            options = [item for item in options if string_utils.is_match(item, text)]

                self.edit['values'] = options


class PropertySheet(ttk.Frame):
    """
    A property sheet (after MS .NET property sheet). A 2 column grid of NV pairs, where the values can be typed.
    """

    def __init__(self, parent, entries: list[str] | None = None, on_changed=None, tag=None, **kwargs):
        super().__init__(parent, **kwargs)

        self.on_changed = on_changed
        self.entries: list[PropertyItem] = []
        self.tag = tag

        # This forces the right column to expand
        self.grid_columnconfigure(1, weight=1)
        self.left_column_pad = (0, 2)

        if entries:
            for item in entries:
                self.add_entry(item)

    def on_changed_handler(self, property_item):
        print("Default on_changed handler: " + str(property_item))
        if self.on_changed:
            self.on_changed(property_item)

    def add_entry(self, name, value: str = "", on_changed=None, tag=None, v_space=2, descriptor=None, mask=False):
        item = PropertyItem(self, name, value=value, on_changed=on_changed, tag=tag, descriptor=descriptor, mask=mask)
        return self.add_item(item, v_space=v_space)

    def add_combo(self, name, value: str = "", choices: list[str] | None = None, on_changed=None, editable=False,
                  v_space=2, descriptor=None):
        item = PropertyItem(self, name, value=value, on_changed=on_changed, property_type=PropertyType.COMBO,
                            descriptor=descriptor)
        item.choices = choices
        item.combo_editable = editable
        return self.add_item(item, v_space=v_space)

    def add_check(self, name, value: int = 0, on_changed=None, tag=None, v_space=2, descriptor=None):
        item = PropertyItem(self, name, int_value=value, on_changed=on_changed, tag=tag,
                            property_type=PropertyType.CHECKBOX,
                            descriptor=descriptor)
        return self.add_item(item, v_space=v_space)

    def add_spinbox(self, name, value: int = 0, on_changed=None, min_val: int = 0, max_val: int = 100, v_space=2,
                    descriptor=None):
        item = PropertyItem(self, name, int_value=value, on_changed=on_changed, property_type=PropertyType.SPINBOX,
                            min_val=min_val, max_val=max_val, descriptor=descriptor)
        return self.add_item(item, v_space=v_space)

    def add_label(self, name, value: str = "", v_space=2, descriptor=None):
        """
        A label has NAME and VALUE - so it can act as column headings
        @param descriptor:
        @param name:
        @param value:
        @param v_space:
        @return:
        """
        item = PropertyItem(self, name, value=value, property_type=PropertyType.LABEL, descriptor=descriptor)
        return self.add_item(item, v_space=v_space)

    def add_item(self, item: PropertyItem, v_space=2) -> PropertyItem:
        """
        Adds an item (model) to the property sheet UI.
        @param item:
        @param v_space:
        @return: PropertyItem
        """
        self.entries.append(item)

        i = len(self.entries) - 1

        foreground = None
        item_foreground = None
        lines = 1
        state = "normal"
        label_sticky = tk.W
        pad_y_trim = 0
        pad_x_trim = 0
        tip_text = None
        annotation = None
        annotation_color = None

        if item.descriptor:
            if isinstance(item.descriptor.style, str):
                # Expand the style where we have a string - this has bypassed the PropertyDescriptorTable/templates
                print("Expanding style from string: " + item.descriptor.style)
                item.descriptor.style = PropertyStyle(prompt_text_color=item.descriptor.style,
                                                      item_text_color=item.descriptor.style)
            foreground = item.descriptor.style.prompt_text_color
            item_foreground = item.descriptor.style.item_text_color
            lines = item.descriptor.lines
            tip_text = item.descriptor.tool_tip_text
            annotation = item.descriptor.annotation
            annotation_color = item.descriptor.annotation_color
            if item.descriptor.read_only:
                state = "disabled"
        item.label = ttk.Label(self, text=item.name, foreground=foreground)
        if tip_text:
            Tooltip(item.label, text=tip_text)

        match item.type:
            case PropertyType.ENTRY:
                if lines == 1:
                    # TODO: Review read_only -> disabled state - that means no copy and greyed-out text
                    item.edit = ttk.Entry(self, textvariable=item.value, width=5, state=state)
                    if item.mask:
                        item.edit.config(show=item.mask_char)
                else:
                    label_sticky = tk.NW
                    pad_y_trim = 4
                    # FIXME: wire-in textvariable - editing currently doesn't work
                    #  see: https://stackoverflow.com/questions/21507178/tkinter-text-binding-a-variable-to-widget-text-contents?rq=3
                    item.edit = WbScrolledText(self, wrap="word", height=lines, state=state)
                    item.edit.set_text(item.value.get())
            case PropertyType.COMBO:
                state = "readonly"
                if item.combo_editable:
                    state = "normal"
                item.edit = ttk.Combobox(self, values=item.choices, textvariable=item.value, state=state,
                                         postcommand=item.call_on_opening)
            case PropertyType.CHECKBOX:
                item.edit = ttk.Checkbutton(self, variable=item.int_value)
                pad_x_trim = 2
            case PropertyType.LABEL:
                item.edit = ttk.Label(self, textvariable=item.value, foreground=item_foreground)
            case _:
                item.edit = IntSpinbox(self, textvariable=item.int_value, from_=item.min_val, to=item.max_val)

        pad_y_label = (v_space + pad_y_trim, 0)
        pad_y_edit = (v_space, 0)

        # FIXME: We MAY have a problem here with the remove_item being called on another thread
        item.label.grid(column=0, row=i, sticky=label_sticky, padx=self.left_column_pad, pady=pad_y_label)
        item.edit.grid(column=1, row=i, sticky=tk.EW, padx=(pad_x_trim, 2), pady=pad_y_edit)

        # Trace writes to BOTH string and int values (although only one will be changing)
        item.value.trace_add('write', item.on_changed_text_handler)
        item.int_value.trace_add('write', item.on_changed_int_handler)

        if annotation:
            # Wire-in Description annotation_color
            # TODO: This is NOT nice
            #  - We fudge a temp descriptor outside of the table
            #  - The color needs to be explicit - what about light/dark modes?
            # We *could* add:
            #   Parent table to descriptor
            #   Look-up if we have attr_annotate Descriptor in table
            descriptor = PropertyDescriptor(attribute="annotate", style=PropertyStyle(item_text_color=annotation_color))
            item.annotation_item = self.add_label("", annotation, v_space=0, descriptor=descriptor)

        return item

    def remove_item(self, item):
        try:
            if item.annotation_item:
                self.remove_item(item.annotation_item)
                item.annotation_item = None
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
