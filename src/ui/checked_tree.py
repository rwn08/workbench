from collections.abc import Callable

from PySide6.QtCore import Qt
from PySide6.QtGui import QBrush, QColor
from PySide6.QtWidgets import QTreeWidget, QTreeWidgetItem, QAbstractItemView, QWidget, QVBoxLayout


class CheckedTreeItemDescriptor:
    """
    The data held for a checked tree item (text + object).
    """

    def __init__(self, parent: "CheckedTree", text, obj=None):
        self.parent = parent
        self.text = text
        self.obj = obj

    def set_object(self, obj):
        self.obj = obj

    def get_object(self):
        return self.obj


class CheckedTree(QTreeWidget):
    """
    A tree with check boxes (tri-state parents). Items are identified by 'iid' strings - the item path, with nodes
    separated by the separator: `Item.SubItem.SubSubItem`.
    """

    def __init__(self, parent=None, *, on_clicked=None, on_checked_changed=None, separator='.', **_ignored):
        super().__init__(parent)
        self._separator = separator
        self._on_clicked = on_clicked
        self._on_checked_changed = on_checked_changed
        self._items: dict[str, QTreeWidgetItem] = {}
        self._descriptors: dict[str, CheckedTreeItemDescriptor] = {}
        self._tag_styles: dict[str, QColor] = {}
        self._suppress = False
        self._changed_by_click = False

        self.setHeaderHidden(True)
        self.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.itemChanged.connect(self._item_changed)
        self.itemClicked.connect(self._item_clicked)

    # --- events -----------------------------------------------------------
    def _iid_of(self, item):
        for iid, it in self._items.items():
            if it is item:
                return iid
        return None

    def _item_changed(self, item, column):
        if self._suppress:
            return
        self._changed_by_click = True
        if self._on_checked_changed:
            iid = self._iid_of(item)
            self._on_checked_changed(iid, checked=item.checkState(0) == Qt.CheckState.Checked)

    def _item_clicked(self, item, column):
        if self._changed_by_click:
            self._changed_by_click = False
            return
        if self._on_clicked:
            self._on_clicked(self._iid_of(item))

    # --- model ------------------------------------------------------------
    def add_item(self, item, obj=None):
        """
        Add an item. The item is the list of nodes separated by the separator: `Item.SubItem.SubSubItem`.
        This item is used as the iid.
        """
        try:
            parent_iid, text = item.rsplit(self._separator, maxsplit=1)
        except ValueError:
            parent_iid, text = "", item

        if item in self._items:
            print(f"Error inserting item '{item}': already exists")
            return

        tree_item = QTreeWidgetItem([text])
        tree_item.setFlags(tree_item.flags() | Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsAutoTristate)
        self._suppress = True
        tree_item.setCheckState(0, Qt.CheckState.Unchecked)
        parent = self._items.get(parent_iid)
        if parent is not None:
            parent.addChild(tree_item)
            parent.setExpanded(True)
        else:
            self.addTopLevelItem(tree_item)
        self._suppress = False
        self._items[item] = tree_item
        self._descriptors[item] = CheckedTreeItemDescriptor(self, text, obj=obj)

    def toggle(self, iid):
        self.set_checked_state(iid, not self.is_checked(iid))

    def is_checked(self, iid) -> bool:
        it = self._items.get(iid)
        return it is not None and it.checkState(0) == Qt.CheckState.Checked

    def check(self, iid):
        self.set_checked_state(iid, True)

    def uncheck(self, iid):
        self.set_checked_state(iid, False)

    def set_checked_state(self, iid, checked: bool | None):
        """ Set the state - children follow (and parents become checked/unchecked/partial automatically). """
        it = self._items.get(iid)
        if it is None:
            return
        state = Qt.CheckState.PartiallyChecked if checked is None else (
            Qt.CheckState.Checked if checked else Qt.CheckState.Unchecked)
        self._suppress = True
        it.setCheckState(0, state)
        self._suppress = False
        if self._on_checked_changed:
            self._on_checked_changed(iid, checked=checked)

    def get_selected_items(self):
        return []

    def get_children(self, iid=None):
        """ iids of the top-level items (or of the children of iid) """
        if iid is None:
            items = [self.topLevelItem(i) for i in range(self.topLevelItemCount())]
        else:
            parent = self._items[iid]
            items = [parent.child(i) for i in range(parent.childCount())]
        return [self._iid_of(i) for i in items]

    def parent_of(self, iid):
        p = self._items[iid].parent()
        return self._iid_of(p) if p else ""

    def get_descriptor_by_id(self, iid):
        return self._descriptors.get(iid, None)

    def get_object_by_id(self, iid):
        descriptor = self.get_descriptor_by_id(iid)
        if descriptor is not None:
            return descriptor.get_object()
        return None

    def delete(self, *iids):
        for iid in iids:
            it = self._items.pop(iid, None)
            self._descriptors.pop(iid, None)
            if it is None:
                continue
            # Forget children too
            for child_iid in [k for k in self._items if k.startswith(iid + self._separator)]:
                self._items.pop(child_iid, None)
                self._descriptors.pop(child_iid, None)
            parent = it.parent()
            if parent:
                parent.removeChild(it)
            else:
                self.takeTopLevelItem(self.indexOfTopLevelItem(it))

    def get_checked_items(self):
        """ iids of the (fully) checked items """
        return [iid for iid in self._items if self.is_checked(iid)]

    # --- styling ----------------------------------------------------------
    def tag_configure(self, name, foreground=None):
        self._tag_styles[name] = QColor(foreground) if foreground else None

    def set_item_tag(self, iid, tag):
        """ Colour the item text with the configured tag colour (None/'' clears) """
        it = self._items.get(iid)
        if it is None:
            return
        color = self._tag_styles.get(tag)
        it.setForeground(0, QBrush(color) if color else QBrush())


class ScrollingCheckedTree(QWidget):
    """
    A checked tree (Qt trees scroll natively). The underlying tree is available as .treeview
    """

    def __init__(self, parent=None, *, on_clicked=None,
                 on_checked_changed: Callable[[int, bool | None], None] | None = None, separator='.', **kwargs):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.treeview = CheckedTree(self, on_clicked=on_clicked, on_checked_changed=on_checked_changed,
                                    separator=separator)
        layout.addWidget(self.treeview)

    def add_item(self, item, obj=None):
        self.treeview.add_item(item, obj)

    def toggle(self, iid):
        self.treeview.toggle(iid)

    def get_tree(self):
        return self.treeview

    def get_object_by_id(self, iid):
        return self.treeview.get_object_by_id(iid)

    def delete(self, *iid):
        self.treeview.delete(*iid)

    def clear(self):
        self.delete(*self.treeview.get_children())

    def set_images(self, **_ignored):
        """ Compat - Qt draws native check boxes, so custom images are not needed. """
        pass
