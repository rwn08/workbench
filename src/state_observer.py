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
        self.done = False
        self.validator_result = None

    @abstractmethod
    def on_state_change(self, key, value, context):
        ...

    # def on_

    def set_state_done(self, validator_result: ValidatorResult):
        self.done = True
        self.validator_result = validator_result

    def reset_state_done(self):
        self.done = False
        self.validator_result = None
