import tkinter as tk
from tkinter import ttk

from search_rules import SearchRule
from ui.object_listbox import ScrollingObjectListBox
from ui.ui_components import WbWindow


class SearchRulesView(WbWindow):
    TAG_NAME = "SearchRules"


    def selection_changed(self, event):
        print("rules selection changed: " + str(event))
        selection = self.list_rules.get_selected()

        if len(selection) == 1:
            name = selection[0]

            # file_path = os.path.join(path, name)
            try:
                ...
            except BaseException as err:
                print(err)
        else:
            ...
            # self.canvas.delete("all")

    def set_rules(self, rules):
        for item in rules:  # type: SearchRule
            prefix = "  "
            #  FIXME: Not group - need actual objects
            if item.is_regex:
                prefix = "⚠️ "
            self.list_rules.listbox.add_object(item, prefix + item.name)

    def __init__(self, root, llama, win_id, **kwargs):
        super().__init__(root, llama=llama, win_id=win_id, **kwargs)

        self.title("Search Rules")
        self.set_size(800, 640)

        pane = ttk.Panedwindow(self, orient=tk.HORIZONTAL)
        pane.pack(fill=tk.BOTH)

        frm_left = ttk.Frame(pane)
        frm_left.pack(side=tk.LEFT)
        pane.add(frm_left)

        self.list_rules = ScrollingObjectListBox(frm_left, width=50, height=20, exportselection=False, selectmode=tk.EXTENDED)
        self.list_rules.pack(side=tk.TOP, fill=tk.X, expand=True, padx=10, pady=10)
        self.list_rules.bind('<<ListboxSelect>>', self.selection_changed)

        frm_right = ttk.Frame(pane)
        frm_right.pack(side=tk.RIGHT)

        pane.add(frm_right)

        self.frm_rule_edit = ttk.LabelFrame(frm_right, text="Edit")
        self.frm_rule_edit.pack(side=tk.TOP, padx=(0, 10), pady=10)

        self.capture_prefix = tk.StringVar(value="file")
        self.name_prefix = ttk.Entry(self.frm_rule_edit, width=40, textvariable=self.capture_prefix)
        self.name_prefix.pack(side=tk.LEFT, padx=10)
