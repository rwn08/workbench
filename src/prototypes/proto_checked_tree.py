import tkinter as tk
from tkinter import PhotoImage
from typing import Any

from PIL import ImageTk

import image_utils
from ui.checked_tree import ScrollingCheckedTree, CheckedTree
from ui.tk_utils import TkUtils


class Stuff:
    def __init__(self, text="Hello World!"):
        self.text = text


def item_clicked(iid):
    print(f"Item clicked: {iid}")
    check_list.toggle(iid)
    check_list.treeview.selection_set([iid])
    print(f"Selected:       {check_list.treeview.get_selected_items()}")
    print(f"Item checked:   {check_list.treeview.is_checked(iid)}")
    print(f"Checked:        {check_list.treeview.get_checked_items()}")

    print(f"Item text: {check_list.treeview.get_object_by_id(iid).text}")


def dummy_clicked(iid):
    print(f"****>>>> Item dummy clicked handler: {iid}")


def on_check_changed(iid, checked):
    print(f"****>>>> Item check changed handler: {iid} checked={checked}")


if __name__ == '__main__':
    items = [
        'Item',
        'Item.SubItem1',
        'Item.SubItem2',
        'Item.SubItem2.SubSubItem1',
        'Item.SubItem2.SubSubItem2',
        'Item.SubItem2.SubSubItem3',
        'Item.SubItem3',
        'Item.SubItem3.SubSubItem1',
        'Item.SubItem4'
    ]

    root = tk.Tk()
    root.title('Test')
    root.geometry('400x300')
    tkUtils = TkUtils(root)

    # selectmode="none" | "browse" | "extended"
    check_list = ScrollingCheckedTree(root, height=len(items) - 2, on_clicked=dummy_clicked,
                                      on_checked_changed=on_check_changed,
                                      checked="\u22A0",
                                      unchecked="📂",
                                      selectmode="none")

    img = TkUtils.image_from_cache("square_empty16.png")
    img2 = TkUtils.image_from_cache("square_tick16.png")
    img3 = TkUtils.image_from_cache("square_inset16.png")

    img = image_utils.add_padding(img, right=10, color="#fff0")
    img2 = image_utils.add_padding(img2, right=10, color="#fff0")
    img3 = image_utils.add_padding(img3, right=10, color="#fff0")
    img = ImageTk.PhotoImage(img)
    img2 = ImageTk.PhotoImage(img2)
    img3 = ImageTk.PhotoImage(img3)
    tree: CheckedTree = check_list.treeview
    tree.set_images(unchecked_image=img, checked_image=img2, semi_checked_image=img3)

    tree.insert(parent="", index="end", iid='root', text='Root Item', image=img, open=True)

    for item in items:
        check_list.add_item(item, Stuff("This is a test item: " + item))
    check_list.pack(fill=tk.BOTH, expand=True)

    check_list.treeview.bind('<<TreeviewSelect>>', lambda e: item_clicked)

    root.mainloop()
