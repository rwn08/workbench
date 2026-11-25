from PySide6.QtCore import Qt
from PySide6.QtWidgets import QVBoxLayout, QGroupBox, QLineEdit, QWidget

from search_rules import SearchRule
from ui.object_listbox import ObjectListBox
from ui.ui_components import WbWindow, WbSplitter


class SearchRulesView(WbWindow):
    TAG_NAME = "SearchRules"

    def selection_changed(self):
        selection = self.list_rules.get_selected()
        if len(selection) == 1:
            ...

    def set_rules(self, rules):
        for item in rules:  # type: SearchRule
            prefix = "  "
            #  FIXME: Not group - need actual objects
            if item.is_regex:
                prefix = "⚠️ "
            self.list_rules.add_object(item, prefix + item.name)

    def __init__(self, root, llama, win_id, **kwargs):
        super().__init__(root, llama=llama, win_id=win_id, **kwargs)

        self.title("Search Rules")
        self.set_size(800, 640)

        layout = QVBoxLayout(self)
        pane = WbSplitter(Qt.Orientation.Horizontal)
        layout.addWidget(pane)

        self.list_rules = ObjectListBox(multi_select=True)
        self.list_rules.itemSelectionChanged.connect(self.selection_changed)
        pane.add(self.list_rules)

        frm_right = QWidget()
        rl = QVBoxLayout(frm_right)
        frm_rule_edit = QGroupBox("Edit")
        el = QVBoxLayout(frm_rule_edit)
        self.name_prefix = QLineEdit("file")
        el.addWidget(self.name_prefix)
        rl.addWidget(frm_rule_edit)
        rl.addStretch(1)
        pane.add(frm_right)
