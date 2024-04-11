#  #!/user/bin/env python3
#
#  Sky Logtools 2020.
#
#  Richard Wakelin

"""
UI test
"""
import tkinter as tk


def hello():
    """
    Basic form
    """
    label1 = tk.Label(root, text='Hello World!', fg='green', font=('helvetica', 12, 'bold'))
    canvas1.create_window(150, 200, window=label1)


if __name__ == '__main__':
    root = tk.Tk()

    canvas1 = tk.Canvas(root, width=300, height=300)
    canvas1.pack()

    button1 = tk.Button(text='Click Me', command=hello, bg='brown', fg='red')
    canvas1.create_window(150, 150, window=button1)

    root.mainloop()
