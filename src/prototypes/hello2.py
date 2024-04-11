#  #!/user/bin/env python3
#
#  Sky Logtools 2020.
#
#  Richard Wakelin

"""
UI test
"""
import tkinter as tk
from random import randrange
from tkinter import *


class Test(Frame):
    def mouseDown(self, event):
        # canvas x and y take the screen coords from the event and translate
        # them into the coordinate system of the canvas object
        self.startx = self.canvasObject.canvasx(event.x)
        self.starty = self.canvasObject.canvasy(event.y)
        print("Mouse down: x=" + str(self.startx) + " y=" + str(self.starty))

        w: Widget | None = event.widget
        if w and type(w) is not Button:
            x_offset = randrange(0, 100)
            y_offset = randrange(0, 100)
            w.place(x=x_offset, y=y_offset)

    def mouseMotion(self, event):
        # canvas x and y take the screen coords from the event and translate
        # them into the coordinate system of the canvas object
        x = self.canvasObject.canvasx(event.x)
        y = self.canvasObject.canvasy(event.y)

        print("Mouse move: x=" + str(x) + " y=" + str(y))
        if (self.startx != event.x) and (self.starty != event.y):
            self.canvasObject.delete(self.rubberbandBox)
            self.rubberbandBox = self.canvasObject.create_rectangle(
                self.startx, self.starty, x, y)
            # tk.Misc.lift(self.canvasObject.tag_raise(self.rubberbandBox)
            # tk.Misc.lift(self.rubberbandBox)
            # this flushes the output, making sure that
            # the rectangle makes it to the screen
            # before the next event is handled
            self.update_idletasks()

    def mouseUp(self, event):
        self.canvasObject.delete(self.rubberbandBox)

    def hello(self):
        """
        Basic form
        """
        y_offset = randrange(0, 100)
        label1 = tk.Label(self, text='Hello World!', fg='green', bg="yellow", font=('helvetica', 12, 'bold'))
        c = self.canvasObject.create_window(150, 140 + y_offset, window=label1)
        # label1.configure(background="")
        self.canvasObject.tag_raise(c)
        # tk.Misc.lift(c)

    def __init__(self, master=None):
        Frame.__init__(self, master)
        self.starty = -1
        self.startx = -1
        Pack.config(self)

        # this is a "tagOrId" for the rectangle we draw on the canvas
        self.rubberbandBox = None

        self.canvasObject = tk.Canvas(self, width=300, height=300, background="blue")
        self.canvasObject.pack(expand=True, fill=tk.BOTH)
        # self.canvasObject.create_rectangle(0, 0, 300, 300, fill="black")

        frm = tk.LabelFrame(text='Click Me', bg='brown', fg='red')
        self.form = frm
        button1 = tk.Button(frm, text='Click Me this is a really big button', command=self.hello, bg='brown', fg='red')
        button2 = tk.Button(frm, text='Click Me', command=self.hello, bg='blue', fg='red')
        button3 = tk.Button(frm, text='Click Me', command=self.hello, bg='brown', fg='red')
        button1.pack()
        button2.pack()
        button3.pack()
        self.canvasObject.create_window(150, 100, window=frm)

        overlay = tk.Canvas(button1, width=button1.winfo_width(), height=button1.winfo_height())
        # overlay.place(0, )

        tk.Widget.bind_all(self.canvasObject, "<Button-1>", self.mouseDown)
        tk.Widget.bind_all(self.canvasObject, "<Button1-Motion>", self.mouseMotion)
        tk.Widget.bind_all(self.canvasObject, "<Button1-ButtonRelease>", self.mouseUp)


if __name__ == '__main__':
    test = Test()
    test.mainloop()
