from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (QWidget, QGridLayout, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton, QGroupBox,
                               QMenu)

from ui.property_sheet import PropertySheet, PropertyItem
from ui.ui_components import WbWindow, WbSplitter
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


class Table(QWidget):
    """
    A grid of editable cells (QLineEdit)
    """

    def __init__(self, root, columns, rows, data):
        super().__init__(root)
        self.columns = columns
        self.rows = rows
        self.on_right_click = None
        self.grid = QGridLayout(self)
        self.grid.setContentsMargins(0, 0, 0, 0)

        self.pack_to_size(columns=columns, rows=rows)

        for i in range(columns):
            for j in range(rows):
                text = get_2d_index(data, i, j)
                self.set_cell_text(i, j, "" if text is None else text)

    def _make_cell(self, column, row):
        item = QLineEdit()
        font = QFont(item.font())
        font.setPointSize(14)
        font.setBold(True)
        item.setFont(font)
        item.setMinimumWidth(120)
        item.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        item.customContextMenuRequested.connect(lambda pos, w=item: self._cell_menu(w, pos))
        self.grid.addWidget(item, row, column)
        return item

    def _cell_menu(self, widget, pos):
        if self.on_right_click:
            idx = self.grid.indexOf(widget)
            row, column, _, _ = self.grid.getItemPosition(idx)
            self.on_right_click(widget.mapToGlobal(pos), column, row)

    def pack_to_size(self, columns=None, rows=None):
        if columns:
            if columns > self.columns:
                self.columns = columns
        if rows:
            if rows > self.rows:
                self.rows = rows
        for i in range(self.columns):
            for j in range(self.rows):
                if not self.get_cell(i, j):
                    self._make_cell(i, j)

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

        for idx in range(self.grid.count() - 1, -1, -1):
            item = self.grid.itemAt(idx)
            row, column, _, _ = self.grid.getItemPosition(idx)
            if column >= self.columns or row >= self.rows:
                w = item.widget()
                self.grid.removeWidget(w)
                w.deleteLater()

    def resize(self, columns=None, rows=None):
        self.shrink_to_size(columns=columns, rows=rows)
        self.pack_to_size(columns=columns, rows=rows)

    def clear(self):
        for i in range(self.columns):
            for j in range(self.rows):
                self.set_cell_text(i, j, "")

    def get_cell(self, column, row):
        item = self.grid.itemAtPosition(row, column)
        return item.widget() if item else None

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
        if cell is not None:
            text = cell.text()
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
        if cell is not None:
            cell.setText(text)

    def populate_from_array(self, data):
        for i in range(self.columns):
            for j in range(self.rows):
                value = get_2d_index(data, i, j)
                if value is None:
                    value = ""
                self.set_cell_text(i, j, value)

    def to_text(self, use_header=False):
        data = [[self.get_cell_text(i, j, " ", expand=True) for i in range(self.columns)] for j in range(self.rows)]
        return array_2d_to_string(data, use_header)

    def dummy_cell_text(self):
        for i in range(self.columns):
            for j in range(self.rows):
                self.set_cell_text(column=i, row=j, text=str(i) + ", " + str(j))

    def move_cell_right(self, x, y):
        text = self.get_cell_text(x, y)
        self.set_cell_text(column=x + 1, row=y, text=text)

    def move_columns_right(self, col):
        for x in range(self.columns - 1, col - 1, -1):
            for y in range(self.rows):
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

    def text_changed(self):
        if self._updating_text:
            return
        array_2d = text_to_2d_array(self.text_table.get_text())
        height = len(array_2d)
        if height > 0:
            width = len(array_2d[0])
            self.table.pack_to_size(columns=width, rows=height)
        self.table.populate_from_array(array_2d)

    def update_text(self):
        self._updating_text = True
        self.text_table.set_text(self.table.to_text(use_header=True))
        self._updating_text = False

    def ux_clear(self):
        self.table.clear()

    def ux_columns_change(self, prop: PropertyItem):
        self.table.resize(columns=prop.get_value())

    def ux_rows_change(self, prop: PropertyItem):
        self.table.resize(rows=prop.get_value())

    def insert_column_before(self):
        self.table.insert_column(self.cell_column, before=True)

    def insert_column_after(self):
        self.table.insert_column(self.cell_column, before=False)

    def __init__(self, root, llama, win_id, **kwargs):
        super().__init__(root, llama=llama, win_id=win_id, **kwargs)

        self.title("Jira Table Editor")
        self.set_size(1180, 700)
        self._updating_text = False
        self.cell_column = 0
        self.cell_row = 0

        width = 3
        height = 2

        layout = QVBoxLayout(self)
        pane = WbSplitter(Qt.Orientation.Vertical)
        layout.addWidget(pane)

        frm_top = QWidget()
        top = QHBoxLayout(frm_top)
        self.text_table = WbScrolledText(self, height_lines=20)
        self.text_table.text_modified.connect(self.text_changed)
        top.addWidget(self.text_table, 1)
        self.properties = PropertySheet(frm_top)
        top.addWidget(self.properties)
        self.properties.add_spinbox("Columns", value=width, min_val=1, max_val=10, on_changed=self.ux_columns_change)
        self.properties.add_spinbox("Rows", value=height, min_val=1, max_val=10, on_changed=self.ux_rows_change)
        pane.add(frm_top, 1)

        frm_bottom = QWidget()
        bottom = QVBoxLayout(frm_bottom)
        self.update_button = QPushButton("Update text ⬆︎")
        self.update_button.clicked.connect(self.update_text)
        bottom.addWidget(self.update_button)

        data = [[str(i) + ", " + str(j) for i in range(width)] for j in range(height)]
        self.table = Table(frm_bottom, width, height, data)
        self.table.on_right_click = self.do_popup
        bottom.addWidget(self.table)

        frm_rule_edit = QGroupBox("Edit")
        row = QHBoxLayout(frm_rule_edit)
        self.name_prefix = QLineEdit("file")
        row.addWidget(self.name_prefix)
        button = QPushButton("Dummy")
        button.clicked.connect(self.table.dummy_cell_text)
        row.addWidget(button)
        button = QPushButton("Clear")
        button.clicked.connect(self.ux_clear)
        row.addWidget(button)
        bottom.addWidget(frm_rule_edit)
        bottom.addStretch(1)
        pane.add(frm_bottom, 1)

        m = QMenu(self)
        self.m = m
        m.addAction("Insert column before", self.insert_column_before)
        m.addAction("Insert column after", self.insert_column_after)
        m.addAction("Insert row before")
        m.addAction("Insert row after")
        m.addSeparator()
        m.addAction("Delete column")
        m.addAction("Delete row")

    def do_popup(self, global_pos, column, row):
        self.cell_column = column
        self.cell_row = row
        self.m.popup(global_pos)


if __name__ == '__main__':
    """
    Run in stand-alone mode.
    """
    import sys
    from PySide6.QtWidgets import QApplication
    from ui.ui_utils import UiUtils

    app = QApplication(sys.argv)
    UiUtils(app)
    view = JiraTableEditor(None, llama=None, win_id="Jira")
    view.show()
    sys.exit(app.exec())
