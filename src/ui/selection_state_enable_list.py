from tkinter import ttk


class SelectionStateEntry:
    """
    Describes condition where button is active based on the count of selected items in a list
    >1
    =1
    !1
    =2
    """
    def __init__(self, button: ttk.Button, rule: str = ">0"):
        self.button: ttk.Button = button
        self.op = rule[0]
        self.num = 0
        if len(rule) > 1:
            self.num = int(rule[1:])
            # print("Enable value " + str(self.num))

    def passes(self, count):
        result = False
        if self.op == '=':
            result = self.num == count
        elif self.op == '>':
            result = count > self.num
        elif self.op == '<':
            result = count < self.num
        elif self.op == '!':
            result = count != self.num
        return result


class SelectionStateEnableList:
    def __init__(self, parent_list=None):
        self.items = []
        self.parent_list = parent_list

    def set_button_enable(self, button, enable: bool = True):
        state = "disabled"
        if enable:
            state = "normal"
        # for b in buttons:
        button['state'] = state

    def auto_update_states(self):
        if self.parent_list:
            selections = self.parent_list.curselection()
            count = len(selections)
            print("List sel changed: " + str(count))
            self.update_states(count)
        else:
            print("auto_update_states requires a parent_list to read selections from")


    def update_states(self, selection_count):
        for item in self.items:  # type: SelectionStateEntry
            enable = item.passes(selection_count)
            self.set_button_enable(item.button, enable)

    def add(self, button: ttk.Button, rule: str):
        self.items.append(SelectionStateEntry(button, rule))
