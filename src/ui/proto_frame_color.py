import sys
import tkinter as tk
import tkinter.ttk as ttk

frame = None
frame2 = None


# Adapted from:
# https://stackoverflow.com/questions/67416409/get-rgb-values-from-tkinter-color-names


def createGreenFrame(style):
    if "Green.border" not in style.element_names():
        style.element_create("Green.border", "from", "default")
        style.layout("Green.TFrame", [
            ("Green.border", {'sticky': 'nswe'})
        ])
        style.configure("Green.TFrame", background="green")


def switchTheme(ev, style):
    style.theme_use(ev.widget.get())
    createGreenFrame(style)

    print("Theme switched to: ", ev.widget.get())
    print(f"Style map: {style.map('TFrame')}")
    color = ttk.Style().lookup("TFrame", "background", default="white")
    print(f"Background color: {color}")
    rgb = tuple((c // 256 for c in root.winfo_rgb(color)))  # ghostwhite is a default color
    print(f"RGB: {rgb}")

    global frame2
    frame2.config(background="systemWindowBackgroundColor1")


def main():
    createGreenFrame(style)

    base = ttk.Frame(root)

    label = ttk.Label(base, text="Themes: ")
    themes = ttk.Combobox(base, values=style.theme_names())
    themes.set(style.theme_use())
    themes.bind('<<ComboboxSelected>>', lambda ev: switchTheme(ev, style))

    global frame, frame2
    frame = ttk.Frame(base, width=100, height=100, style="Green.TFrame")
    # See list of tcl preset colors: https://docs.activestate.com/activetcl/8.6/tcl/TkCmd/colors.html
    frame2 = tk.Frame(base, width=100, height=100, background="systemWindowBackgroundColor1")

    label.grid(row=0, column=0, sticky="nw", padx=2, pady=2)
    themes.grid(row=0, column=1, sticky="nwe", padx=2, pady=2)
    frame.grid(row=1, column=0, columnspan=2)
    frame2.grid(row=2, column=0, columnspan=2)

    base.grid_rowconfigure(1, weight=1)
    base.grid_columnconfigure(1, weight=1)

    base.place(relwidth=1.0, relheight=1.0)
    root.mainloop()


if __name__ == '__main__':
    root = tk.Tk()
    style = ttk.Style()
    sys.exit(main())
