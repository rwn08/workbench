import tkinter as tk
from functools import partial
from tkinter import ttk, scrolledtext, Entry

from search_rules import SearchRule
from ui.property_sheet import PropertySheet, PropertyItem
from ui.ui_components import WbWindow
from ui.wbscrolledtext import WbScrolledText


def valid_2d_index(array2d, x, y) -> bool:
    """
    Check the bounds are in the array
    """
    return 0 <= y < len(array2d) and 0 <= x < len(array2d[y])


def get_2d_index(array2d, x, y):
    """
    Get the value with bounds checks
    """
    if not array2d:
        return None
    if valid_2d_index(array2d, x, y):
        return array2d[y][x]
    else:
        return None


def text_to_2d_array(text: str) -> list[list[str]]:
    result = []
    lines = text.splitlines()
    delimiter = '|'
    if len(lines) > 0:
        is_heading = lines[0].find("||") != -1
        if is_heading:
            delimiter = '||'
    for line in lines:
        trimmed_line = line.strip(delimiter)
        array_line = trimmed_line.split(delimiter)
        result.append(array_line)
        delimiter = '|'

    return result


def array_2d_to_string(array_2d: list[list[str]], use_header):
    result_array = []
    delimiter = '|'
    if use_header:
        delimiter = '||'

    for line_array in array_2d:
        line = delimiter + delimiter.join(line_array) + delimiter
        result_array.append(line)
        delimiter = '|'

    return '\n'.join(result_array)


class Table(ttk.Frame):
    """
    https://www.geeksforgeeks.org/create-table-using-tkinter/
    """

    def key_up(self, event):
        print("Key:\n " + str(event))

    def right_click(self, event):
        print("R-click:\n " + str(event))
        self.on_right_click_handler(event)

    def on_right_click_handler(self, event):
        if self.on_right_click:
            # Here retrieving the size of the parent
            # widget relative to master widget
            x = event.x_root - self.winfo_rootx()
            y = event.y_root - self.winfo_rooty()

            # Here grid_location() method is used to
            # retrieve the relative position on the
            # parent widget
            cell_pos = self.grid_location(x, y)

            print("Pos: ", str(cell_pos))
            self.on_right_click(event, cell_pos[0], cell_pos[1])

    def __init__(self, root, columns, rows, data):

        # code for creating table
        super().__init__(root)
        self.columns = columns
        self.rows = rows
        self.bind_all("<KeyRelease>", self.key_up)
        self.on_right_click = None

        self.pack_to_size(columns=columns, rows=rows)

        self.bind_all("<Button-2>", self.right_click)  # Middle
        self.bind_all("<Button-3>", self.right_click)  # Right

        for i in range(columns):
            for j in range(rows):
                cell = self.get_cell(column=i, row=j)
                if type(cell) is Entry:
                    # noinspection PyTypeChecker
                    item: Entry = cell

                    text = get_2d_index(data, i, j)
                    if text is None:
                        text = ""
                    item.insert(tk.END, text)

    def pack_to_size(self, columns=None, rows=None):
        if columns:
            if columns > self.columns:
                self.columns = columns
        if rows:
            if rows > self.rows:
                self.rows = rows
        for i in range(self.columns):
            for j in range(self.rows):
                item = self.get_cell(i, j)
                if not item:
                    item = Entry(self, width=20, fg='blue', font=('Arial', 16, 'bold'))
                    item.grid(column=i, row=j)

    def shrink_to_size(self, columns=None, rows=None):
        """
        Only shrinks - doesn't grow
        """
        if columns:
            if columns < self.columns:
                self.columns = columns
        if rows:
            if rows < self.rows:
                self.rows = rows

        width, height = self.grid_size()

        for col in range(self.columns, width):
            cells = self.grid_slaves(column=col)
            for cell in cells:
                cell.destroy()

        for row in range(self.rows, height):
            cells = self.grid_slaves(row=row)
            for cell in cells:
                cell.destroy()

    def resize(self, columns=None, rows=None):
        self.shrink_to_size(columns=columns, rows=rows)
        self.pack_to_size(columns=columns, rows=rows)

    def clear(self):
        for i in range(self.columns):
            for j in range(self.rows):
                self.set_cell_text(i, j, "")

    def get_cell(self, column, row):
        entries = self.grid_slaves(column=column, row=row)
        num = len(entries)
        if num > 0:
            if num > 1:
                print("Grid multi-slaves: " + str(num))
            return entries[0]
        return None

    expanded = {
        "/": "(/)",
        "x": "(x)",
        "*": "(*)",
        "+": "(+)",
        "i": "(i)",
        "!": "(!)",
        "-": "(-)",
        "?": "(?)"
    }

    def get_cell_text(self, column, row, pad="", expand=False):
        cell = self.get_cell(column, row)
        if type(cell) is Entry:
            # noinspection PyTypeChecker
            entry: Entry = cell
            text = entry.get()
            if text == "":
                text = pad
            if expand:
                val = Table.expanded.get(text)
                if val is not None:
                    text = val
            return text
        return ""

    def set_cell_text(self, column, row, text):
        cell = self.get_cell(column, row)
        if type(cell) is Entry:
            # noinspection PyTypeChecker
            entry: Entry = cell
            entry.delete(0, tk.END)
            entry.insert(tk.END, text)

    def populate_from_array(self, data):
        for i in range(self.columns):
            for j in range(self.rows):
                value = get_2d_index(data, i, j)
                if value is None:
                    value = ""
                self.set_cell_text(i, j, value)

    def to_text(self, use_header=False):
        data = [[self.get_cell_text(i, j, " ", expand=True) for i in range(self.columns)] for j in range(self.rows)]
        text = array_2d_to_string(data, use_header)
        print("As text\n" + text)
        return text

    def dummy_cell_text(self):
        width, height = self.grid_size()

        for i in range(width):
            for j in range(height):
                text = str(i) + ", " + str(j)
                self.set_cell_text(column=i, row=j, text=text)

    def move_cell_right(self, x, y):
        text = self.get_cell_text(x, y)
        self.set_cell_text(column=x + 1, row=y, text=text)

    def move_columns_right(self, col):
        columns = range(self.columns - 1, col - 1, -1)
        for x in columns:
            print(str(x))
            for y in range(self.rows):
                # print("  " + str(y))
                self.move_cell_right(x, y)
        for y in range(self.rows):
            self.set_cell_text(col, y, text="")

    def insert_column(self, col, before=True):
        self.pack_to_size(self.columns + 1, self.rows)
        if not before:
            col += 1
        self.move_columns_right(col)


class JiraTableEditor(WbWindow):
    TAG_NAME = "JiraTableEditor"

    def text_changed(self, event):
        print("Text changed: " + str(event))

        text = self.text_table.get(1.0, tk.END)
        array_2d = text_to_2d_array(text)
        height = len(array_2d)
        if height > 0:
            width = len(array_2d[0])
            self.table.pack_to_size(columns=width, rows=height)
        self.table.populate_from_array(array_2d)
        self.text_table.edit_modified(False)  # Reset the modified flag for text widget.

    def update_text(self):
        text = self.table.to_text(use_header=True)
        self.text_table.delete(1.0, tk.END)
        self.text_table.insert(tk.END, text)

    def ux_clear(self):
        self.table.clear()

    def ux_columns_change(self, prop: PropertyItem):
        value = prop.int_value.get()
        self.table.resize(columns=value)

    def ux_rows_change(self, prop: PropertyItem):
        value = prop.int_value.get()
        self.table.resize(rows=value)

    def insert_column_before(self, menu):
        column = menu.cell_column
        row = menu.cell_row
        self.table.insert_column(column, before=True)

    def insert_column_after(self, menu):
        column = menu.cell_column
        row = menu.cell_row
        self.table.insert_column(column, before=False)

    def __init__(self, root, llama, win_id, **kwargs):
        super().__init__(root, llama=llama, win_id=win_id, **kwargs)

        self.title("Jira Table Editor")
        self.set_size(1180, 700)

        width = 3
        height = 2

        pane = ttk.Panedwindow(self, orient=tk.VERTICAL)
        pane.pack(fill=tk.BOTH, expand=True)

        frm_top = ttk.Frame(pane)
        frm_top.pack(side=tk.LEFT)
        pane.add(frm_top)

        self.text_table = WbScrolledText(frm_top, width=50, height=20, exportselection=False)
        self.text_table.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.text_table.bind('<<Modified>>', self.text_changed)

        self.properties = PropertySheet(frm_top)
        self.properties.pack(side=tk.RIGHT)
        self.properties.add_spinbox("Columns", value=width, min_val=1, max_val=10, on_changed=self.ux_columns_change)
        self.properties.add_spinbox("Rows", value=height, min_val=1, max_val=10, on_changed=self.ux_rows_change)

        # Pane 2
        frm_bottom = ttk.Frame(pane)
        frm_bottom.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        pane.add(frm_bottom)

        frm = frm_bottom

        self.update_button = ttk.Button(frm, text="Update text ⬆︎", command=self.update_text)
        self.update_button.pack(side=tk.TOP)

        data = [[str(i) + ", " + str(j) for i in range(width)] for j in range(height)]
        self.table = Table(frm, width, height, data)
        self.table.pack(side=tk.TOP)
        self.table.on_right_click = self.do_popup

        self.frm_rule_edit = ttk.LabelFrame(frm, text="Edit")
        self.frm_rule_edit.pack(side=tk.TOP, padx=(0, 10), pady=10)

        frm = self.frm_rule_edit

        self.capture_prefix = tk.StringVar(value="file")
        self.name_prefix = ttk.Entry(frm, width=40, textvariable=self.capture_prefix)
        self.name_prefix.pack(side=tk.LEFT, padx=10)

        button = ttk.Button(frm, text="Dummy", command=self.table.dummy_cell_text)
        button.pack(side=tk.LEFT)
        button = ttk.Button(frm, text="Clear", command=self.ux_clear)
        button.pack(side=tk.LEFT)
        self.bt_pop = ttk.Button(frm, text="Pop")
        self.bt_pop.pack(side=tk.LEFT)

        m = tk.Menu(root, tearoff=0)
        self.m = m
        m.add_command(label="Insert column before", command=partial(self.insert_column_before, m))
        m.add_command(label="Insert column after", command=partial(self.insert_column_after, m))
        m.add_command(label="Insert row before")
        m.add_command(label="Insert row after")
        m.add_separator()
        m.add_command(label="Delete column")
        m.add_command(label="Delete row")

        # self.bt_pop.bind("<Button-2>", self.do_popup)

    def do_popup(self, event, column, row):
        print("Do pop")
        m = self.m
        m.cell_column = column
        m.cell_row = row
        try:
            m.tk_popup(event.x_root, event.y_root)
        finally:
            m.grab_release()


if __name__ == '__main__':
    """
    Run in stand-alone mode.
    """
    root = tk.Tk()

    view = JiraTableEditor(root, llama=None, win_id="Jira")

    root.mainloop()
