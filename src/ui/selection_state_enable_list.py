class SelectionStateEntry:
    """
    Describes condition where a button is enabled based on the count of selected items in a list
    >1
    =1
    !1
    =2
    """

    def __init__(self, button, rule: str = ">0"):
        self.button = button
        self.op = rule[0]
        self.num = 0
        if len(rule) > 1:
            self.num = int(rule[1:])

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
        button.setEnabled(enable)

    def auto_update_states(self):
        if self.parent_list:
            self.update_states(len(self.parent_list.curselection()))
        else:
            print("auto_update_states requires a parent_list to read selections from")

    def update_states(self, selection_count):
        for item in self.items:  # type: SelectionStateEntry
            self.set_button_enable(item.button, item.passes(selection_count))

    def add(self, button, rule: str):
        self.items.append(SelectionStateEntry(button, rule))
