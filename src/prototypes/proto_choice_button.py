#  #!/user/bin/env python3
#
#  Sky Logtools 2020.
#
#  Richard Wakelin

"""
UI test
"""
import tkinter as tk
from tkinter import ttk

from color_utils import is_dark_theme
from ui.choice_button import ChoiceButton
from ui.style_utils import UiPalette, configure_styles


def choice1():
    print("Choice 1")


def choice2():
    print("Choice 2")


if __name__ == '__main__':
    root = tk.Tk()
    root.title("Choice button test")
    root.geometry("250x600")

    """
    Experiment with second window
    """
    root2 = tk.Toplevel()
    root2.title("Choice button test2")
    root2.geometry("350x400")

    style = ttk.Style()
    pal = UiPalette(is_dark_mode=is_dark_theme(root, style))

    configure_styles(style, pal)

    entries = {"Choice 1": choice1, "Choice 2": choice2}

    prop = ChoiceButton(root, prompt="Export as: ", entries=entries, button_prompt="Export")
    prop.pack(side=tk.TOP, fill=tk.BOTH)

    prop2 = ChoiceButton(root2, prompt="Export as: ", entries=entries, button_prompt="Export")
    prop2.pack(side=tk.TOP, fill=tk.BOTH)

    root.mainloop()
