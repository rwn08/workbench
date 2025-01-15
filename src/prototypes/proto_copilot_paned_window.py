import tkinter as tk
from tkinter import ttk


class CustomPanedWindow(tk.PanedWindow):
    def __init__(self, master=None, **kwargs):
        super().__init__(master, **kwargs)
        self.config(sashwidth=4)

    def create_divider(self):
        divider = tk.Frame(self, width=2, bg="#F02020")
        return divider

    def add_pane(self, pane, **kwargs):
        if self.panes():
            self.add(self.create_divider())
            div_pane = self.panes()[-1]
            # Set the minimum and maximum size of the panes to fix their width
            paned_window.paneconfig(div_pane, minsize=20, width=20)
        self.add(pane, **kwargs)


if __name__ == "__main__":
    # Example usage
    root = tk.Tk()
    root.geometry("400x300")

    style = ttk.Style()
    style.configure("Divider.TFrame", background="red")

    paned_window = CustomPanedWindow(root, orient=tk.HORIZONTAL)
    paned_window.pack(fill=tk.BOTH, expand=True)

    frame1 = ttk.Frame(paned_window, width=100, height=300, relief=tk.SUNKEN)
    frame2 = ttk.Frame(paned_window, width=100, height=300, relief=tk.SUNKEN)

    paned_window.add_pane(frame1)
    paned_window.add_pane(frame2)

    root.mainloop()
