import tkinter as tk

from ui.checked_tree import ScrollingCheckedTree


class Stuff:
    def __init__(self, text="Hello World!"):
        self.text = text


def item_clicked(iid):
    print(f"Item clicked: {iid}")
    check_list.toggle(iid)
    check_list.treeview.selection_set([iid])
    print(check_list.treeview.get_selected_items())

    print(f"Item text: {check_list.treeview._objects.get(iid, None).text}")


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

    check_list = ScrollingCheckedTree(root, height=len(items) - 2, clicked=item_clicked, checked="📁")

    for item in items:
        check_list.add_item(item, Stuff("This is a test item: " + item))
    check_list.pack(fill=tk.BOTH, expand=True)

    check_list.treeview.bind('<<TreeviewSelect>>', lambda e: item_clicked)

    root.mainloop()
