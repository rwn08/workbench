"""
RW: Copied from tkinter source:
/opt/homebrew/Cellar/python@3.11/3.11.9/Frameworks/Python.framework/Versions/3.11/lib/python3.11/tkinter/scrolledtext.py
But replacing frame and scrollbar with tkinter.ttk versions.

Original headers =========

A ScrolledText widget feels like a text widget but also has a
vertical scroll bar on its right.  (Later, options may be added to
add a horizontal bar as well, to make the bars disappear
automatically when not needed, to move them to the other side of the
window, etc.)

Configuration options are passed to the Text widget.
A Frame widget is inserted between the master and the text, to hold
the Scrollbar widget.
Most methods calls are inherited from the Text widget; Pack, Grid and
Place methods are redirected to the Frame widget however.
"""

from tkinter import ttk, Text, Pack, Grid, Place
from tkinter.constants import RIGHT, LEFT, Y, BOTH

from ui.edit_text import EditText


# __all__ = ['ScrolledText']


# class WbScrolledText(Text):
class WbScrolledText(EditText):

    def __init__(self, master=None, padding=0, text=None, **kw):
        self.frame = ttk.Frame(master, padding=padding)
        self.vbar = ttk.Scrollbar(self.frame)
        self.vbar.pack(side=RIGHT, fill=Y)

        kw.update({'yscrollcommand': self.vbar.set})
        EditText.__init__(self, self.frame, **kw)
        self.pack(side=LEFT, fill=BOTH, expand=True)
        self.vbar['command'] = self.yview

        # Copy geometry methods of self.frame without overriding Text
        # methods -- hacky technique!
        text_meths = vars(Text).keys()
        methods = vars(Pack).keys() | vars(Grid).keys() | vars(Place).keys()
        methods = methods.difference(text_meths)

        for m in methods:
            if m[0] != '_' and m != 'config' and m != 'configure':
                setattr(self, m, getattr(self.frame, m))

        if text is not None:
            self.set_text(text)

    def __str__(self):
        return str(self.frame)


class TestWbScrolledText:
    def on_test_text_changed(self, event):
        text = event.widget.get_text()
        print(text)

    def run(self):
        from tkinter.constants import END

        # stext = WbScrolledText(bg='white', height=10)
        self.stext = WbScrolledText(height=10)
        stext = self.stext
        # stext.insert(END, __doc__)
        stext.insert(END, "Hello")
        stext.pack(fill=BOTH, side=LEFT, expand=True)
        stext.focus_set()
        stext.bind("<<TextModified>>", self.on_test_text_changed)

        stext.mainloop()


if __name__ == "__main__":
    TestWbScrolledText().run()
