from abc import ABC, abstractmethod

from validator_result import ValidatorResult


class StateContext:
    """
    At the time that a StateChange fires a StateContext is provided.
    It maps the trigger (dict and key) to the observer (dict and key)
    """

    def __init__(self, trigger, trigger_dict, trigger_key, observer_dict, observer_key):
        self.trigger = trigger
        self.trigger_dict = trigger_dict
        self.trigger_key = trigger_key
        self.observer_key = observer_key
        self.observer_dict = observer_dict


class StateObserver(ABC):
    def __init__(self):
        self.state_done = False
        self.validator_result = None
        self.pending_state_resolution = False

    @abstractmethod
    def on_state_change(self, key, value, context):
        ...

    def set_state_done(self, validator_result: ValidatorResult or None):
        self.state_done = True
        self.validator_result = validator_result
        self.pending_state_resolution = False

    def reset_state_done(self, pending_state_resolution=True):
        self.state_done = False
        self.validator_result = None
        self.pending_state_resolution = pending_state_resolution

    def get_state_done(self):
        return self.state_done

    def get_pending_state_resolution(self):
        return self.pending_state_resolution
