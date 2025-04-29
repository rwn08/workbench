#  #!/user/bin/env python3
#
#  Sky Logtools 2020.
#
#  Richard Wakelin

"""
UI test
"""
import tkinter as tk
from functools import partial
from tkinter import ttk

from color_utils import is_dark_theme
from ui.drop_menu_button import DropMenuButton
from ui.style_utils import UiPalette, configure_styles


def choice1():
    print("Choice 1")


def choice2():
    print("Choice 2")


def choiceN(n):
    print("Choice " + str(n))


if __name__ == '__main__':
    root = tk.Tk()
    root.title("Menu button test")
    root.geometry("250x600")

    style = ttk.Style()
    pal = UiPalette(is_dark_mode=is_dark_theme(root, style))

    configure_styles(style, pal)

    m = DropMenuButton(root)
    m.pack(side=tk.TOP)

    menu = m.get_menu()

    # m.add_item(label="New...", command=None)
    # m.add_item(label="Edit presets...")
    # m.add_separator()
    # m.add_item(label="Delete column")
    # m.add_item(label="Delete row")

    menu.add_command(label="New...", command=choice1)
    menu.add_command(label="Edit presets...", command=choice2)
    menu.add_separator()
    menu.add_command(label="Delete column", command=partial(choiceN, 3))
    menu.add_command(label="Delete row", command=partial(choiceN, 4))

    # -----

    m2 = DropMenuButton(root, direction="U")
    m2.pack(side=tk.RIGHT)

    menu = m2.get_menu()

    menu.add_command(label="Record", command=choice1)
    menu.add_command(label="Stop", command=choice2)
    menu.add_separator()
    menu.add_command(label="Save...", command=partial(choiceN, 3))

    # ------

    m3 = DropMenuButton(root, text="≡", style='Toolbutton', direction="U")
    m3.pack(side=tk.BOTTOM)

    style = ttk.Style(m3)
    style.configure('Toolbutton', font=('Helvetica', 20))

    menu = m3.get_menu()

    menu.add_command(label="New", command=choice1)
    menu.add_command(label="Clear", command=choice2)
    menu.add_separator()
    menu.add_command(label="Save...", command=partial(choiceN, 3))

    root.mainloop()
