"""
A list box which contains objects (displayed by a name string) rather than just strings.
Built on QListWidget - the object is stored on each item, so it can never get out of step with the text.
"""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QListWidget, QListWidgetItem, QAbstractItemView


class ObjectListBox(QListWidget):
    """
    API follows the old Tk ObjectListBox: add_object, insert_object, get_objects, get_selected,
    delete, delete_selected, empty, curselection, select_set, select_clear, size, index_of_text, itemconfig.
    Use the 'selection_changed' (itemSelectionChanged) signal in place of <<ListboxSelect>>.
    """

    def __init__(self, parent=None, *, multi_select=True, **_ignored):
        super().__init__(parent)
        self.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection if multi_select
                              else QAbstractItemView.SelectionMode.SingleSelection)

    @property
    def listbox(self):
        """ Compat - the scrolling wrapper used to expose its inner listbox. """
        return self

    @property
    def selection_changed(self):
        return self.itemSelectionChanged

    def size(self) -> int:
        return self.count()

    def add_object(self, obj, name=None):
        """
        Adds an object to the end of the list. The (optional) name is what is displayed, otherwise str(obj).
        """
        item = QListWidgetItem(name if name else str(obj))
        item.setData(Qt.ItemDataRole.UserRole, obj)
        self.addItem(item)

    def insert_object(self, index, *elements):
        if index is None or index == "end" or index == -1:
            index = self.count()
        for element in elements:
            item = QListWidgetItem(str(element))
            item.setData(Qt.ItemDataRole.UserRole, element)
            self.insertItem(index, item)
            index += 1

    def _obj(self, i):
        return self.item(i).data(Qt.ItemDataRole.UserRole)

    def get_objects(self, first, last=None):
        """
        Gets object(s) by indices. If ONLY first is specified the object is returned.
        If first AND last (inclusive) are specified (or first is a tuple/list) a list is returned.
        """
        if isinstance(first, (tuple, list)):
            return [self._obj(i) for i in first]
        if last is None:
            return self._obj(first)
        return [self._obj(i) for i in range(first, last + 1)]

    def get_all_objects(self):
        return [self._obj(i) for i in range(self.count())]

    def curselection(self) -> tuple:
        return tuple(sorted(self.row(i) for i in self.selectedItems()))

    def get_selected(self) -> list:
        """ Return the list of selected objects (empty if none). """
        return [self._obj(i) for i in self.curselection()]

    def delete(self, first, last=None):
        if last is None:
            last = first
        for i in range(last, first - 1, -1):
            self.takeItem(i)

    def delete_selected(self):
        for i in reversed(self.curselection()):
            self.takeItem(i)

    def empty(self):
        self.clear()

    def select_set(self, first, last=None):
        if last is None:
            last = first
        for i in range(first, last + 1):
            if 0 <= i < self.count():
                self.item(i).setSelected(True)

    selection_set = select_set

    def select_clear(self, first=0, last=None):
        if last is None or last == "end":
            last = self.count() - 1
        for i in range(first, last + 1):
            if 0 <= i < self.count():
                self.item(i).setSelected(False)

    selection_clear = select_clear

    def index_of_text(self, text) -> int:
        for i in range(self.count()):
            if self.item(i).text() == text:
                return i
        return -1

    def itemconfig(self, index, foreground=None, background=None, **_ignored):
        from PySide6.QtGui import QColor
        it = self.item(index)
        if it:
            if foreground:
                it.setForeground(QColor(foreground))
            if background:
                it.setBackground(QColor(background))


# The Qt list scrolls natively - same class serves as the "scrolling" variety.
ScrollingObjectListBox = ObjectListBox
