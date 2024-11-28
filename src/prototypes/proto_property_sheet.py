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

from ui.property_adaptor import PropertyAdaptor
from ui.property_sheet import PropertySheet, PropertyDescriptorTable, IDescribableProperties, \
    PropertyDescriptor, PropertyStyle, PropertyItem
from ui.tk_ui_utils import tk_set_text


class Test(IDescribableProperties):
    @classmethod
    def describe_properties(cls, property_table: "PropertyDescriptorTable"):
        props = [
            PropertyDescriptor("name", style="highlight"),
            PropertyDescriptor("other", style="highlight", annotation="An annotation", annotation_color="grey"),
            PropertyDescriptor("text", style="highlight", lines=5, read_only=True)
        ]
        property_table.add(cls, props)
        property_table.update(cls, "x", style="lowlight")

    def __init__(self):
        self.x = 10
        self.name = "Freddy"
        self.value = ""
        self.value_options = ["Yes", "No", "Maybe"]
        self.enabled = True
        self.text = "Some longer,\nmultiline text that could go on and on..."
        self.other = "Some other text"

    def __setattr__(self, key, value):
        print(key + " = " + str(value))
        super().__setattr__(key, value)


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
    root.geometry("250x700")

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

    props_table = PropertyDescriptorTable()
    props_table.add_style_template("highlight", PropertyStyle(prompt_text_color="yellow"))
    props_table.add_style_template("lowlight", PropertyStyle(prompt_text_color="gray", item_text_color="gray"))
    props_table.populate_for_class(Test)
    props_table.add(Test, PropertyDescriptor("x", read_only=True))
    test = Test()
    adaptor = PropertyAdaptor(test, prop,
                              [("X", "x"), ("Name", "name", builtins.str),
                               ("Value", "value", builtins.list), ("Enabled", "enabled", builtins.bool),
                               ("Text", "text"), ("Other", "other")],
                              descriptor_table=props_table)
    adaptor.bind()

    # Hard coded!!!
    other = adaptor.get_entry_by_attribute_name("other")
    other.property_item.set_value("Updated property")
    other.property_item.annotation_item.set_value("Updated annotation")

    dict = {"item1": "value1", "item2": "value2", "item3": "value3"}
    adaptor2 = PropertyAdaptor(dict, prop, dict.keys())
    adaptor2.bind()

    root.mainloop()
