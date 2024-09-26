from tkinter import *
from tkinter import ttk

root = Tk()
root.grid_anchor('center')
style = ttk.Style()
style.theme_create("newtheme")
style.theme_settings("newtheme", {
    "TButton": {
        "configure": {
            "padding": 20, "font": "Arial 20 bold", "relief": "solid", "radius": 8
        },
        "map": {
            "background": [("pressed", "orange"), ("active", "red"), ("pressed", "orange"), ("!disabled", "yellow")],
            "foreground": [("pressed", "green"), ("active", "white"), ("pressed", "green"), ("!disabled", "red")]
        }
    }
})

if __name__ == '__main__':
    style.theme_use('newtheme')

    btn = ttk.Button(root, text="newtheme Button")
    btn.grid()

    root.mainloop()
