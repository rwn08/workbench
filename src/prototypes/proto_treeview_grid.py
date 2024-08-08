
import tkinter.ttk as ttk
import tkinter as tk

from ui.wbtreeview import WbTreeView


# https://stackoverflow.com/questions/69921759/how-to-change-the-background-color-of-tkinter-ttk-panedwindow-widget


class WbTreeViewProto(ttk.Treeview):
    """
    Raw implementation
    Better one uses 'auto scrollbar'
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        scroll = ttk.Scrollbar(self)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.configure(yscrollcommand=scroll.set)

        # tree.pack(side=LEFT, fill=BOTH)
        scroll.config(command=self.yview)


def create_treeview(parent):
    # Create Treeview
    Cols = ('#01', '#02', '#03', '#04', '#05', '#06')
    tv = WbTreeView(parent, columns=Cols, height=2,
                    displaycolumn=['#05', '#06', '#01',
                                     '#02', '#03', '#04'],
                    style='my.Treeview',
                    selectmode='extended', takefocus=True)
    # Setup column & it's headings
    tv.column('#0', stretch=0, minwidth=100, width=100, anchor='w')
    tv.column('#01', stretch=0, anchor='n', width=70)
    tv.column('#02', stretch=0, anchor='n', width=80)
    tv.column('#03', stretch=0, anchor='n', width=75)
    tv.column('#04', stretch=0, anchor='w')
    tv.column('#05', stretch=0, anchor='e', width=80)
    tv.column('#06', stretch=0, anchor='n', width=70)
    tv.heading('#0', text=' Directory ', anchor='w')
    tv.heading('#01', text='#01', anchor='center')
    tv.heading('#02', text='#02', anchor='center')
    tv.heading('#03', text='#03', anchor='center')
    tv.heading('#04', text='#04', anchor='w')
    tv.heading('#05', text='#05', anchor='center')
    tv.heading('#06', text='#06', anchor='center')
    # #0, #01, #02 denotes the 0, 1st, 2nd columns
    return tv


if __name__ == '__main__':
    root = tk.Tk()
    root['background'] = 'pink'
    root.geometry('1200x400+0+100')
    # root.rowconfigure(0, weight=1)
    # root.columnconfigure(0, weight=1)

    style = ttk.Style()
    style.configure('my.TPanedwindow', background='black')
    style.configure('my.Treeview', background='orange', foreground='grey')
    style.configure('my.Treeview.Heading', background='blue', foreground='red')
    style.configure('my.Treeview.field', fieldbackground='green')

    style.configure('Treeview', background='orange', foreground='grey', fieldbackground='orange')
    # style.configure('my.Treeview', background='orange', foreground='grey', fieldbackground='green') and style.theme_use('default')

    pw = ttk.PanedWindow(root, cursor='sb_h_double_arrow',
                         orient=tk.HORIZONTAL,
                         style='my.TPanedwindow',
                         width=1000, height=200)
    pw.grid(row=0, column=0, sticky='nsew')

    b = ttk.Button(pw, text='Test ttk.PanedWindow')
    pw.add(b)

    tv = create_treeview(pw)
    pw.add(tv, weight=1)
    v0 = ('', '', '', '', 'xxx', str('home'), '', '')
    for i in range(15):
        tv.insert('', 'end', iid='home' + str(i),
                  text='Hello',
                  open=True,
                  tag='dir',
                  values=v0
                  )

    root.mainloop()