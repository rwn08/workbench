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

from ui.image_widgets import ImageLabel
from ui.tk_utils import TkUtils
from ui.ui_components import get_resource_path, get_photo_image_resource_modal


def hello(_):
    """
    Basic form
    """
    label1 = tk.Label(root, text='Hello World!', fg='green', font=('helvetica', 12, 'bold'))
    label1.pack()


if __name__ == '__main__':
    root = tk.Tk()
    root.title("Image Button Test")
    root.geometry("800x600")

    # Load an image
    img_path = get_resource_path("play_fill.png")
    image = tk.PhotoImage(file=img_path)

    button1 = ttk.Button(text='Click Me Button', command=hello, image=image, compound=tk.LEFT, padding=4)
    button1.pack()
    label1 = ttk.Label(root, image=image)
    label1.pack(pady=50)
    label1.bind("<Button-1>", hello)

    image_label = ImageLabel(root, image, text="Click ImageLabel", command=hello, compound=tk.CENTER)
    image_label.pack(pady=50)

    image_label1 = ImageLabel(root, text="Click ImageLabel1 - no image", command=hello)
    image_label1.pack(pady=10)
    image_label2 = ImageLabel(root, text="Click ImageLabel2 top", image=image, command=hello, compound=tk.TOP)
    image_label2.pack(pady=10)
    image_label3 = ImageLabel(root, image=image, text="Click ImageLabel3 right", compound=tk.RIGHT, command=hello)
    image_label3.pack(pady=10)

    image_label3 = ImageLabel(root, image=image, text="Click ImageLabel3 left", compound=tk.LEFT,
                              command=hello)
    image_label3.pack(pady=10)

    utils = TkUtils(root)

    image2 = get_photo_image_resource_modal("search14.png")
    image_label4 = ImageLabel(root, image=image2, text="Click ImageLabel4 dynamic resource right", compound=tk.RIGHT)
    image_label4.pack(pady=10)

    search_button = ttk.Button(root, text="Search", image=image2, command=hello,
                               compound=tk.LEFT, padding=8)
    search_button.pack(pady=10)

    root.mainloop()
