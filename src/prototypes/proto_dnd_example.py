"""
https://stackoverflow.com/questions/14267900/drag-and-drop-explorer-files-to-tkinter-entry-widget
"""

import tkinter as tk

from tkinterdnd2 import DND_FILES, TkinterDnD

if __name__ == "__main__":
    root = TkinterDnD.Tk()  # notice - use this instead of tk.Tk()

    lb = tk.Listbox(root)

    lb.insert(1, "drag files to here")

    # register the listbox as a drop target
    lb.drop_target_register(DND_FILES)
    lb.dnd_bind('<<Drop>>', lambda e: lb.insert(tk.END, e.data))

    lb.pack(expand=True, fill=tk.BOTH)
    root.mainloop()
