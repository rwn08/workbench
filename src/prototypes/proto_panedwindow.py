import tkinter as tk
import tkinter.ttk as ttk

class Application(tk.Frame):
    def __init__(self,master):
        #Set top window geomotry

        tk.Frame.__init__(self,master)

        pane = tk.PanedWindow(self, sashwidth=5, bg="#202020", bd=0)
        # pane.configure(sashwidth=10, sashrelief="groove")
        # pane.configure(sashwidth=6, sashrelief="raised")
        # pane.configure(sashwidth=6, sashrelief="sunken")
        # pane.configure(sashwidth=6, sashrelief="ridge")
        pane.configure(sashwidth=4, sashrelief="flat")
        pane.pack(fill=tk.BOTH, expand=1)

        # tk.PanedWindow(root, orient="vertical", width=600, sashwidth=5, bg="#FF0000", bd=0)

        # test=tk.Label(pane, text='test', background="pink")
        test=tk.Label(pane, text='test')
        pane.add(test)

        # test2 = tk.Label(pane, text="foo", background="blue")
        test2 = tk.Label(pane, text="foo")
        pane.add(test2)


if __name__ == '__main__':

    root = tk.Tk()
    root.geometry("800x600")
    root.title("Paned Window test")
    app = Application(root)
    app.pack(fill="both", expand=True)
    tk.mainloop()
