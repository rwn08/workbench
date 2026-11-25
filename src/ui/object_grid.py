from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QBrush, QColor
from PySide6.QtWidgets import QTreeWidget, QTreeWidgetItem, QAbstractItemView, QMenu, QHeaderView


class ObjectGrid(QTreeWidget):
    """
    A tree/grid which stores arbitrary objects with each entry. Also permits item reordering (drag/drop).

    Items (QTreeWidgetItem) are used as the 'iid' - pass them to get_object, parent, delete etc.
    Column 0 is the tree column ('#0' in the Tk version), values go in columns 1..n.
    """
    selection_changed = Signal()
    TAGS_ROLE = Qt.ItemDataRole.UserRole + 1

    def __init__(self, parent=None, *, columns=0, **_ignored):
        super().__init__(parent)
        self.i = 0  # The count of objects added
        self.on_moved = None
        self.objects = {}
        self._tag_styles: dict[str, dict] = {}
        self.drag_can_change_parentage = False

        self.setColumnCount(columns + 1)
        self.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)
        self.setDefaultDropAction(Qt.DropAction.MoveAction)
        self.setRootIsDecorated(True)
        self.header().setStretchLastSection(False)
        self.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)

        self.menu = QMenu(self)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self.do_popup)
        self.itemSelectionChanged.connect(self.selection_changed)

    # --- menu -------------------------------------------------------------
    def get_menu(self) -> QMenu:
        return self.menu

    def do_popup(self, pos):
        if not self.menu.isEmpty():
            self.menu.popup(self.viewport().mapToGlobal(pos))

    # --- columns ----------------------------------------------------------
    def set_headings(self, headings, aligns=None):
        """ headings: list of column titles starting with the tree column. aligns: optional list of Qt alignments. """
        self.setHeaderLabels(list(headings))
        if aligns:
            self._aligns = list(aligns)

    def set_column_widths(self, widths):
        for i, w in enumerate(widths):
            if i == 0:
                continue  # Column 0 stretches
            self.header().setSectionResizeMode(i, QHeaderView.ResizeMode.Interactive)
            self.setColumnWidth(i, w)

    _aligns = None

    # --- items ------------------------------------------------------------
    def empty(self):
        self.clear()
        self.objects.clear()

    def set_on_moved(self, on_moved):
        self.on_moved = on_moved

    def _fill(self, item, text, values):
        item.setText(0, str(text))
        for i, v in enumerate(values):
            item.setText(i + 1, "" if v is None else str(v))
            if self._aligns and i + 1 < len(self._aligns) and self._aligns[i + 1] is not None:
                item.setTextAlignment(i + 1, self._aligns[i + 1])

    def add_object(self, parent=None, *, obj="None", text="", values=()):
        self.i += 1
        item = QTreeWidgetItem()
        item.setFlags(item.flags() | Qt.ItemFlag.ItemIsDragEnabled | Qt.ItemFlag.ItemIsDropEnabled)
        if parent:
            parent.addChild(item)
        else:
            self.addTopLevelItem(item)
        self._fill(item, text, values)
        self.objects[item] = obj
        return item

    def update_item(self, iid, text=None, values=None):
        if text is not None:
            iid.setText(0, str(text))
        if values is not None:
            self._fill(iid, iid.text(0), values)

    def open_children(self, iid):
        self.expandItem(iid)

    def selection(self):
        return self.selectedItems()

    def get_children(self, parent=None):
        if parent is None:
            return [self.topLevelItem(i) for i in range(self.topLevelItemCount())]
        return [parent.child(i) for i in range(parent.childCount())]

    def parent_of(self, iid):
        return iid.parent()

    def delete(self, iid):
        self._forget(iid)
        parent = iid.parent()
        if parent:
            parent.removeChild(iid)
        else:
            self.takeTopLevelItem(self.indexOfTopLevelItem(iid))

    def _forget(self, iid):
        self.objects.pop(iid, None)
        for i in range(iid.childCount()):
            self._forget(iid.child(i))

    def get_selected_objects(self):
        """
        @return: A list of the selected objects (not the grid items - that's selection())
        """
        result = []
        for item in self.selectedItems():
            obj = self.objects.get(item)
            if obj:
                result.append(obj)
        return result

    def find_object_id(self, obj):
        for key, value in self.objects.items():
            if value is obj or value == obj:
                return key
        return None

    def get_object(self, iid):
        return self.objects.get(iid)

    # --- styling ----------------------------------------------------------
    def tag_configure(self, name, background=None, foreground=None):
        self._tag_styles[name] = {"background": background, "foreground": foreground}

    def item_tags(self, iid) -> tuple:
        return tuple(iid.data(0, self.TAGS_ROLE) or ())

    def _apply_tags(self, iid, tags):
        iid.setData(0, self.TAGS_ROLE, tuple(tags))
        bg = fg = None
        for name in self._tag_styles:  # Later-configured tags take priority
            if name in tags:
                style = self._tag_styles[name]
                bg = style["background"] or bg
                fg = style["foreground"] or fg
        for col in range(self.columnCount()):
            iid.setBackground(col, QBrush(QColor(bg)) if bg else QBrush())
            iid.setForeground(col, QBrush(QColor(fg)) if fg else QBrush())

    def style_grid_item(self, obj, *, tags=None, modify_tags=None):
        # Add None safety
        if not obj:
            return
        iid = self.find_object_id(obj)
        # Items can be removed from grid - so check
        if iid:
            try:
                if modify_tags:
                    tags = create_modify_tags(self.item_tags(iid), modify_tags)
                self._apply_tags(iid, tags or ())
            except RuntimeError:
                print(f"Exception in style_grid_item - item deleted {iid}")

    def on_selection_update(self, item):
        """
        Client code can optionally call this when the selection changes. This provides a common hook for the client to
        perform updates (column headings, etc) based on the selection.
        """
        pass

    # --- drag/drop reordering --------------------------------------------
    def dropEvent(self, event):
        target = self.itemAt(event.position().toPoint())
        pos = self.dropIndicatorPosition()
        P = QAbstractItemView.DropIndicatorPosition
        if pos == P.OnItem:
            new_parent = target
        elif pos in (P.AboveItem, P.BelowItem):
            new_parent = target.parent() if target else None
        else:
            new_parent = None
        if not self.drag_can_change_parentage:
            for item in self.selectedItems():
                if item.parent() is not new_parent:
                    event.ignore()
                    return
        super().dropEvent(event)
        if self.on_moved:
            self.on_moved()


def create_modify_tags(orig_tags, tags):
    """
    Take the existing tags and remove tags prefixed '-' and add tags NOT '-' prefixed.
    @param tags: list of tags
    @return: tuple of tags
    """
    if not tags:
        if orig_tags is None:
            return None
        return tuple(orig_tags)
    if type(tags) is str:
        tags = [tags]

    result = []
    for tag in orig_tags or ():
        if '-' + tag not in tags:
            result.append(tag)

    for tag in tags:
        if tag[0:1] != '-':
            if tag not in result:
                result.append(tag)

    return tuple(result)
