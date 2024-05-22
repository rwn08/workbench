#  #!/user/bin/env python3
#
#  Sky Logtools 2020.
#
#  Richard Wakelin

"""
UI test
"""
import tkinter as tk

from ui.property_sheet import PropertySheet

if __name__ == '__main__':
    root = tk.Tk()
    root.title("Property sheet test")
    root.geometry("250x600")

    prop = PropertySheet(root, ["Abc", "Def", "Def2", "A longer one"])
    prop.pack(side=tk.TOP, fill=tk.BOTH)

    prop.add_entry("Rich", "Was here")
    prop.add_entry("Oscar", "Is here")
    prop.add_combo("Zoe", "Could be here", ["Or here", "Or there", "Or anywhere"])
    combo = prop.add_combo("Zoe", "Could be here", ["Or here", "Or there", "Or anywhere"], editable=True)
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

    val = spin.get_value()
    print(str(val))

    root.mainloop()
