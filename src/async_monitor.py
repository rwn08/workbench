import re

from flash_worker import FlashWorker
from state_observer import StateObserver


class StateTrigger:
    """
    A state listener is a search term (the find string) which is fed lines of test to see if it is a match.
    Upon triggers a state change
    """
    def __init__(self, find, is_regex, state_key, state_value):
        self.find = find
        self.is_regx = is_regex
        self.state_key = state_key
        self.state_value = state_value
        self.force_quit = False
        self.id = -1
        self.matched_text = None

    def set_id(self, id_val):
        self.id = id_val

    def is_match(self, text):
        result = False
        if self.is_regx:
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


class IdDict(dict):
    """
    A dict which acts as a list (auto generating a unique ID for new entries). Adding returns the ID of the obj
    allowing the dict to be manipulated (e.g. remove obj)
    """
    def __init__(self):
        super().__init__()
        self.id_count = 0

    def add_item(self, obj) -> int:
        self.id_count += 1
        self[self.id_count] = obj
        return self.id_count


class AsyncMonitor(FlashWorker):
    """
    A thread to monitor a log file.
    You can add arbitrary numbers of 'triggers' and 'observers'. triggers respond to log lines by changing a state.
    Observers listen for state changes.
    """

    def __init__(self, log_path="/opt/logs/sky-messages.log", is_cherry=False, **kwargs):
        super().__init__(**kwargs)
        self.log_path = log_path
        self.is_cherry = is_cherry
        self.states = {}

        self.state_triggers = IdDict()
        self.state_observers = IdDict()

    def add_state_trigger(self, listener: StateTrigger):
        key = self.state_triggers.add_item(listener)
        listener.set_id(key)
        return key

    def set_state(self, key, value, trigger=None, notify=False):
        self.states[key] = value
        if notify:
            for ob_key, observer in self.state_observers.items():  # type: int, StateObserver
                observer.on_state_change(key, value, trigger)

    def add_state_observer(self, listener: StateObserver):
        key = self.state_observers.add_item(listener)
        # XXX: Fixme
        # listener.set_id(key)
        return key

    def handle_line(self, text):
        self.async_line_update(text)

        for key, trigger in self.state_triggers.items():  # type: int, StateTrigger
            found = trigger.is_match(text)
            if found is not None:
                print("Trigger HIT")
                self.set_state(trigger.state_key, trigger.state_value, trigger=trigger, notify=True)
                # self.states[trigger.state_key] = trigger.state_value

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
        if self.is_cherry:
            result = self.llama.post_local_command("adb shell tail -f " + self.log_path,
                                                   line_handler=self.handle_line)
        else:
            result = self.llama.post_ssh_command_line_callback("tail -f " + self.log_path,
                                                               line_handler=self.handle_line)

        self.progress_bar['value'] = 100

        return
