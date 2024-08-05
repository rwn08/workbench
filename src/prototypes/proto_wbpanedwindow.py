import tkinter as tk
import tkinter.ttk as ttk

STYLE_PANE = "custom.TPanedwindow"

def configure_styles(style):
    """
    Provides a standard set of styles to a tkInter style.
    @param style:

    See also
    https://wiki.tcl-lang.org/page/Changing+Widget+Colors
    """
    # We could define the style here, but the default 'aqua' looks native on Mac.
    # https://stackoverflow.com/questions/23750141/tkinter-ttk-widgets-ignoring-background-color
    style.theme_use('aqua')  # 'aqua' is Mac, 'default' or 'classic'
    # style.theme_use('clam')  # 'aqua' is Mac, 'default' or 'classic'
    print(style.theme_use())

    # On Mac default styling appears to have "invisible" splitter/sash in Panedwindow <sigh>.
    # Unless you use "clam" theme (which is horrible)
    style.configure(STYLE_PANE, background='red')
    style.configure('Sash', background="blue", relief='groove', gripcount=15, handlesize=50, sashthinkness=20, sashpad=10)

    # ttk styles are pretty poorly documented, some good supplementary documentation here:
    # https://ultrapythonic.com/ttk-and-ttk-style/

class wbPanedWindow(ttk.PanedWindow):
    def add(self, child, *, weight = ..., **kw):
        ...
        # Add's a 'container' with both the added element and a 1px frame hugging edge
        frame = ttk.Frame(self, padding=0)


class Application(tk.Frame):
    def __init__(self,master):
        #Set top window geomotry

        tk.Frame.__init__(self,master)

        pane = wbPanedWindow(self, style=STYLE_PANE)
        # pane.configure(sashwidth=10, sashrelief="groove")

        pane.pack(fill=tk.BOTH, expand=1)

        frame1 = ttk.Frame(pane, padding=0)
        frame2 = ttk.Frame(pane, padding=10)

        # test=tk.Label(pane, text='test', background="pink")
        test=ttk.Button(frame1, text='test')
        test.pack()
        # Separators are visible on Mac Aqua, but you have no control over the color
        s = ttk.Separator(frame1, orient=tk.HORIZONTAL)
        s.pack(side=tk.BOTTOM, fill=tk.X)
        pane.add(frame1)

        # test2 = tk.Label(pane, text="foo", background="blue")
        test2 = ttk.Button(frame2, text="foo")
        test2.pack(side=tk.TOP)
        # s2 = ttk.Separator(pane, orient=tk.HORIZONTAL)
        # s2.pack()
        pane.add(frame2)


if __name__ == '__main__':

    root = tk.Tk()
    root.geometry("800x600")
    root.title("Ttk Paned Window test")

    style = ttk.Style()
    configure_styles(style)

    app = Application(root)
    app.pack(fill="both", expand=True)
    tk.mainloop()
