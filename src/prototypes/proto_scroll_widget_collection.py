# https://stackoverflow.com/questions/3085696/adding-a-scrollbar-to-a-group-of-widgets-in-tkinter/3092341#3092341
import tkinter as tk

from ui.vertical_scroll_frame import VerticalScrollFrame


def populate(frame):
    """Put in some fake data"""
    for row in range(100):
        tk.Label(frame, text="%s" % row, width=3, borderwidth="1",
                 relief="solid").grid(row=row, column=0)
        t = "this is the second column for row %s" % row
        tk.Label(frame, text=t).grid(row=row, column=1)


def populate2(frame):
    """Put in some fake data"""
    vars = []
    for i in range(100):
        var = tk.IntVar()
        vars.append(var)
        checkbutton = tk.Checkbutton(frame, text=i, variable=var)
        checkbutton.pack(side=tk.TOP, padx=2, fill=tk.X, expand=True)


if __name__ == "__main__":
    root = tk.Tk()
    example = VerticalScrollFrame(root)
    example.pack(side="top", fill="both", expand=True)

    fm = example.get_content_frame()
    populate2(fm)

    root.mainloop()
