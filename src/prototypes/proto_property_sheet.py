#  #!/user/bin/env python3
#
#  Sky Logtools 2020.
#
#  Richard Wakelin

"""
UI test
"""
import builtins
import tkinter as tk

from ui.property_sheet import PropertySheet, PropertyItem


class Test:
    def __init__(self):
        self.x = 10
        self.name = "Freddy"
        self.value = ""
        self.value_options = ["Yes", "No", "Maybe"]
        self.enabled = True


    def __setattr__(self, key, value):
        print(key + " = " + str(value))
        super().__setattr__(key, value)

class PropertyAdaptorEntry:
    def __init__(self, obj, attr_name):
        self.obj = obj
        self.attr_name = attr_name
        self.property_item: PropertyItem or None = None

    def bind_entry(self, property_item: PropertyItem):
        self.property_item = property_item
        property_item.set_on_changed(self.on_changed)
        property_item.tag = self  # Add self to the property item's tag (will be visible in the callback)

    def on_changed(self, property_item: PropertyItem):
        setattr(self.obj, self.attr_name, property_item.get_value())
        return False

class PropertyAdaptor:
    """
    Populates a property sheet with fields from an object and bind changing values in property sheet to the
    bound object.
    """
    def __init__(self, obj, property_sheet, named_fields):
        """

        @param obj:
        @param property_sheet:
        @param named_fields: Tuple of ("Field property name", "field", [optional] type)
        """
        self.obj = obj
        self.property_sheet = property_sheet
        self.named_fields = named_fields
        self.entries: [PropertyAdaptorEntry] = []

    def bind(self):
        property_sheet = self.property_sheet

        for name, attr_name, *extras in self.named_fields:
            attr_val = getattr(self.obj, attr_name)

            attr_type = None
            if len(extras) > 0:
                attr_type = extras[0]

            # If the attribute type isn't specified in the tuple
            if not attr_type:
                attr_type = type(attr_val)

            adaptor_entry = PropertyAdaptorEntry(self.obj, attr_name)

            entry = None
            match attr_type:
                case builtins.str:
                    entry = property_sheet.add_entry(name, attr_val)
                case builtins.int:
                    entry = property_sheet.add_spinbox(name, attr_val)
                case builtins.list:
                    # FIXME: populate dynamically
                    entry = property_sheet.add_combo(name, attr_val, choices=["ABC", "DEF"], editable=True)
                case builtins.bool:
                    entry = property_sheet.add_check(name, attr_val)
                case _:
                    print("Unknown type for prop sheet: " + name + " type: " + str(attr_type))
                    # FIXME: Review - fall back to text
                    entry = property_sheet.add_entry(name, attr_val)
            if entry:
                adaptor_entry.bind_entry(entry)

            # Store
            self.entries.append(adaptor_entry)

    def unbind(self):
        property_sheet = self.property_sheet
        for entry in self.entries:  # type: PropertyAdaptorEntry
            property_sheet.remove_item(entry.property_item)

def on_click_remove():
    adaptor.unbind()

def on_click_empty():
    prop.empty()
    prop.add_entry("Oscar", "Is here")
    prop.add_entry("Oscar", "Is here")

def on_combo(dummy):
    print("On Combo" + str(dummy))

if __name__ == '__main__':
    root = tk.Tk()
    root.title("Property sheet test")
    root.geometry("250x600")

    prop = PropertySheet(root, ["Abc", "Def", "Def2", "A longer one"])
    prop.pack(side=tk.TOP, fill=tk.BOTH)

    prop.add_entry("Rich", "Was here")
    prop.add_entry("Oscar", "Is here")
    prop.add_combo("Zoe", "Could be here", ["Or here", "Or there", "Or anywhere"])
    combo = prop.add_combo("Zoe--->>>", "Could be here", ["Or here", "Or there", "Or anywhere"],
                           editable=True)
    combo.edit.bind("<<ComboboxSelected>>", on_combo)
    combo.edit.bind("<<FocusIn>>", on_combo)
    prop.add_check("Yes")
    check = prop.add_check("Hello", value=-1)
    prop.add_check("True", value=1)
    spin = prop.add_spinbox("Spin", value=0)
    prop.add_spinbox("Spin2", value=0, min_val=-200, max_val=10)
    label = prop.add_label("Label", "Non-editable text")

    combo.set_value("Updated")
    check.set_value(1)
    spin.set_value(99)
    label.set_value("Updated")

    button = tk.Button(root, text="Remove object", command=on_click_remove)
    button.pack()
    button = tk.Button(root, text="Remove All", command=on_click_empty)
    button.pack()

    val = spin.get_value()
    print(str(val))

    prop.add_label("Object heading")

    test = Test()
    adaptor = PropertyAdaptor(test, prop, [("X", "x"), ("Name", "name", builtins.str), ("Value", "value", builtins.list), ("Enabled", "enabled", builtins.bool)])
    adaptor.bind()

    root.mainloop()


