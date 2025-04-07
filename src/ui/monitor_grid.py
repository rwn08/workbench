import tkinter as tk

from log_monitor import LogMonitor, StateTrigger
from method_dictionary import MethodDictionary
from ui.iobserve import IObserver, IObservable
from ui.object_grid import ObjectGrid


class MonitorGrid(ObjectGrid, IObserver):
    """
    MonitorGrid is the table of test monitors in the Script Editor - it is an app specific component.
    """

    def __init__(self, *args, **kwargs):
        columns = ('#01', '#02', '#03', '#04', '#05')
        displaycolumns = ["#01", "#02", "#03", "#04", '#05']

        super().__init__(*args, columns=columns, displaycolumns=displaycolumns, **kwargs)
        IObserver.__init__(self)

        grid = self
        grid.column('#0', stretch=True, minwidth=120, width=150, anchor='w')
        grid.column('#01', stretch=False, anchor=tk.W, width=190)
        grid.column('#02', stretch=False, anchor='n', width=90)
        grid.column('#03', stretch=False, anchor=tk.W, width=75)
        grid.column('#04', stretch=False, anchor=tk.E, width=65)
        grid.column('#05', stretch=False, anchor=tk.E, width=65)

        self.show_monitor_headings()

        self.method_dict = MethodDictionary()
        self.method_dict.add_method(LogMonitor, self.show_monitor_headings)
        self.method_dict.add_method(StateTrigger, self.show_trigger_headings)

    def on_selection_update(self, obj):
        self.method_dict.invoke(obj)

    def show_monitor_headings(self, _monitor=None):
        grid = self
        grid.heading('#0', text='Monitor', anchor=tk.W)
        grid.heading('#01', text='File', anchor=tk.CENTER)
        grid.heading('#02', text='Label', anchor=tk.CENTER)
        grid.heading('#03', text='Is Cherry', anchor=tk.CENTER)
        grid.heading('#04', text='Valid', anchor=tk.CENTER)
        grid.heading('#05', text='Active', anchor=tk.CENTER)

    def show_trigger_headings(self, _trigger):
        grid = self
        grid.heading('#0', text='Monitor', anchor=tk.W)
        grid.heading('#01', text='Find', anchor=tk.CENTER)
        grid.heading('#02', text='Key', anchor=tk.CENTER)
        grid.heading('#03', text='Value', anchor=tk.CENTER)
        grid.heading('#04', text='Valid', anchor=tk.CENTER)
        grid.heading('#05', text='Found', anchor=tk.CENTER)

    def monitor_to_values(self, obj: LogMonitor):
        valid = "⚠️"
        if obj.is_valid():
            valid = "✓"
        active = "-"
        if obj.is_running(require_started=True):
            active = "✓"

        values = (obj.log_path, obj.label, str(obj.is_cherry), valid, active)
        return values

    def trigger_to_values(self, obj: StateTrigger):
        valid = "⚠️"
        if obj.is_valid():
            valid = "✓"

        match_text = "-"
        if obj.has_match():
            match_text = "✓"

        values = (obj.find, obj.state_key, obj.state_value, valid, match_text)
        return values

    def add_monitor(self, obj: LogMonitor, text):
        values = self.monitor_to_values(obj)
        iid = super().add_object(obj=obj, text=text, values=values)
        if len(obj.state_triggers):
            for sub_id, trigger in obj.state_triggers.items():
                self.add_trigger(iid, obj, trigger)
        obj.add_observer(self)
        return iid

    def on_observable_notify(self, observable: IObservable, state=None):
        self.update_object(observable)

    def add_trigger(self, iid, obj: LogMonitor, trigger):
        sub_values = self.trigger_to_values(trigger)
        child_iid = super().add_object(iid, obj=trigger, text="Trigger", values=sub_values)
        trigger.iid = child_iid
        self.open_children(iid)

    def update_object(self, obj):
        entry_id = self.find_object_id(obj)
        name = "Unknown"
        if type(obj) is LogMonitor:
            values = self.monitor_to_values(obj)
            name = obj.name
        else:
            # trigger
            values = self.trigger_to_values(obj)
            name = "Trigger"
        try:
            self.item(entry_id, text=name, values=values)  # Updates item in situ
        except tk.TclError:
            # Results when iid is NOT found - the item *could* have been deleted as the update kicked-in.
            print(f"Failed to update id:{entry_id} name:{name} value:{values}")
