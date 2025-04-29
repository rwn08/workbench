from tkinter import ttk


class ImageLabel(ttk.Label):
    """
    A label that can be clicked and has an image.
    """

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
