import re

from dict_serialisable import DictSerialisable
from flash_worker import FlashWorker
from id_dict import IdDict
from state_observer import StateObserver, StateContext


class StateTrigger(DictSerialisable):
    """
    A state trigger is a search term (the find string) which is fed lines of test to see if it is a match.
    Upon matching it stores the match. The owner of the trigger should then propagate a state change.
    """
    def __init__(self, find="", state_key="", state_value="", is_regex: bool = False):
        self.find = find
        self.is_regex = is_regex
        self.state_key = state_key
        self.state_value = state_value
        self.force_quit = False
        self.id = -1  # id in logmonitor dict
        self.matched_text = None

        self.iid = None  # Tag for ui (treeentry)

    def set_id(self, id_val):
        """is is the id in the monitor's dict"""
        self.id = id_val

    def set_iid(self, iid_val):
        """ iid is the id in tree """
        self.iid = iid_val

    def is_match(self, text):
        result = False
        if self.is_regex:
            found = re.search(self.find, text)
            if found:
                result = True
        else:
            if text.find(self.find) != -1:
                result = True

        # If we have a match - store it
        if result:
            self.matched_text = text
        else:
            self.matched_text = None

        return result

    def get_matched_text(self):
        """
        The text from the last match that returned True. This is reset on further Failed tests, so you cannot rely on
        it after the on_state_changed handler has fired.
        @return: str
        """
        return self.matched_text

    @staticmethod
    def serialise_dict():
        """
        Returns a dictionary of attributes with the (constructor) default attributes.
        @return:
        """
        result = {
            "find": "",
            "state_key": None,
            "state_value": None,
            "is_regex": False
        }
        return result

    def is_valid(self):
        if self.find and self.state_key and self.state_value:
            return True
        return False


class LogMonitor(FlashWorker, DictSerialisable):
    """
    A thread to monitor a log file.
    You can add arbitrary numbers of 'triggers' and 'observers'. triggers respond to log lines by changing a state.
    Observers listen for state changes.
    """

    def __init__(self, log_path="/opt/logs/sky-messages.log", is_cherry=False, label=None, **kwargs):
        super().__init__(**kwargs)
        self.log_path = log_path
        self.is_cherry = is_cherry
        self.states = {}  # A dictionary of states that triggers populate and observers get told about.

        # A label so that steps can reference this monitor (if not given the 'name' is used as a default)
        self.label = label
        if not self.label:
            self.label = self.name

        self.state_triggers = IdDict(self)
        self.state_observers = IdDict(self)

        self.on_hit_callback = None

    def add_state_trigger(self, trigger: StateTrigger):
        key = self.state_triggers.add_item(trigger)
        trigger.set_id(key)
        return key


    def delete_state_trigger(self, trigger: StateTrigger):
        self.state_triggers.delete_matching_value(trigger)

    def set_state(self, key, value, trigger=None, trigger_key=0, notify=False):
        self.states[key] = value
        if notify:
            for ob_key, observer in self.state_observers.items():  # type: int, StateObserver
                observer.on_state_change(key, value, StateContext(trigger, trigger_dict=self.state_triggers,
                                                                  trigger_key=trigger_key,
                                                                  observer_dict=self.state_observers,
                                                                  observer_key=ob_key))

    def add_state_observer(self, observer: StateObserver):
        key = self.state_observers.add_item(observer, no_dupes=True)
        return key

    def on_hit(self, trigger):
        if self.on_hit_callback:
            self.on_hit_callback(self, trigger)

    def set_on_hit_callback(self, on_hit_callback):
        self.on_hit_callback = on_hit_callback

    def handle_line(self, text):
        self.async_line_update(text)

        for key, trigger in self.state_triggers.items():  # type: int, StateTrigger
            found = trigger.is_match(text)
            if found:
                # print("Trigger HIT")
                self.set_state(trigger.state_key, trigger.state_value, trigger=trigger, trigger_key=key, notify=True)
                self.on_hit(trigger)
                if trigger.force_quit:
                    self.abandon()

        return

    def work(self):
        """
        Does the work - required by WorkerThread.
        Premature 'return' may be used in the event of 'abandonment'.
        """
        self.clear_output_window()
        self.async_line_update("Monitoring: " + self.image_name + '\n')

        print("Monitoring...")

        # This won't terminate!
        # tail -n0 -f  -> follows the file output only from new output -n0 is the count of 'back' lines to include.
        if self.is_cherry:
            result = self.llama.post_local_command("adb shell tail -n0 -f " + self.log_path,
                                                   line_handler=self.handle_line)
        else:
            result = self.llama.post_ssh_command_line_callback("tail -n0 -f " + self.log_path,
                                                               line_handler=self.handle_line)

        self.progress_bar['value'] = 100

        return

    def to_json_data(self):
        return super().to_json_data()

    @staticmethod
    def serialise_dict():
        """
        Returns a dictionary of attributes with the (constructor) default attributes.
        This facilitates object serialisation/de-serialisation (via class constructor to populate defaults).
        Defaults are provided so they can be omitted for simpler/minimal serialisation.
        @return:
        """
        result = FlashWorker.serialise_dict()
        del result["image_dir"]
        del result["image_name"]
        # NOTE: NO state_observers - they are populated dynamically by linking with the step monitor_label
        result.update({
            "log_path": "",
            "is_cherry": False,
            "label": None,
            "state_triggers": []
        })
        return result

    def is_valid(self):
        if self.log_path and self.label:
            return True
        return False
