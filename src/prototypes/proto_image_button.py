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

from ui.ui_components import get_resource_path


def hello(_):
    """
    Basic form
    """
    label1 = tk.Label(root, text='Hello World!', fg='green', font=('helvetica', 12, 'bold'))
    label1.pack()


class ImageLabel(ttk.Label):
    def __init__(self, master, image=None, *, text=None, command=None, **kw):
        super().__init__(master, image=image, text=text, **kw)
        self.bind_id = None
        self.set_command(command)

    def set_command(self, command):
        self.unbind_command()
        if command:
            self.bind_id = self.bind("<Button-1>", command)

    def unbind_command(self):
        if self.bind_id:
            self.unbind("<Button-1>", self.bind_id)
            self.bind_id = None

    def __delete__(self, instance):
        self.unbind_command()


if __name__ == '__main__':
    root = tk.Tk()
    root.title("Image Button Test")
    root.geometry("800x600")

    # Load an image
    img_path = get_resource_path("play_fill.png")
    image = tk.PhotoImage(file=img_path)

    button1 = ttk.Button(text='Click Me', command=hello, image=image, compound=tk.LEFT, padding=4)
    button1.pack()
    label1 = ttk.Label(root, image=image)
    label1.pack(pady=50)
    label1.bind("<Button-1>", hello)

    image_label = ImageLabel(root, image, text="Click me1", command=hello)
    image_label.pack(pady=50)

    image_label1 = ImageLabel(root, text="Click me2", command=hello)
    image_label1.pack()
    image_label2 = ImageLabel(root, image, command=hello)
    image_label2.pack()
    image_label3 = ImageLabel(root, image=None, text="Click me3", compound=tk.RIGHT, command=hello)
    image_label3.pack()

    root.mainloop()
