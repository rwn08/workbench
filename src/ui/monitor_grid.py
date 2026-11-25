from PySide6.QtCore import Qt

from log_monitor import LogMonitor, StateTrigger
from method_dictionary import MethodDictionary
from ui.iobserve import IObserver, IObservable
from ui.object_grid import ObjectGrid


class MonitorGrid(ObjectGrid, IObserver):
    """
    MonitorGrid is the table of test monitors in the Script Editor - it is an app specific component.
    """
    E = Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
    C = Qt.AlignmentFlag.AlignCenter

    def __init__(self, *args, **kwargs):
        super().__init__(*args, columns=5, **kwargs)
        IObserver.__init__(self)

        self.set_column_widths([150, 190, 90, 75, 65, 65])
        self.show_monitor_headings()

        self.method_dict = MethodDictionary()
        self.method_dict.add_method(LogMonitor, self.show_monitor_headings)
        self.method_dict.add_method(StateTrigger, self.show_trigger_headings)

    def on_selection_update(self, obj):
        self.method_dict.invoke(obj)

    def show_monitor_headings(self, _monitor=None):
        self.set_headings(['Monitor', 'File', 'Label', 'Is Cherry', 'Valid', 'Active'],
                          [None, None, self.C, self.C, self.C, self.C])

    def show_trigger_headings(self, _trigger):
        self.set_headings(['Monitor', 'Find', 'Key', 'Value', 'Valid', 'Found'],
                          [None, None, self.C, self.C, self.C, self.C])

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
        # Observables can notify from worker threads - queue onto the GUI thread.
        from ui.gui_thread import call_in_gui
        call_in_gui(self.update_object, observable)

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
        if entry_id is None:
            return
        try:
            self.update_item(entry_id, text=name, values=values)  # Updates item in situ
        except RuntimeError:
            # Results when iid is NOT found - the item *could* have been deleted as the update kicked-in.
            print(f"Failed to update id:{entry_id} name:{name} value:{values}")
