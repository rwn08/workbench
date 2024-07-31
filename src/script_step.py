"""
Classes for defining test script steps (see AsyncScript)
"""
import abc
import datetime
import time
from abc import abstractmethod

from dict_serialisable import DictSerialisable
from state_observer import StateObserver
from process_utils import Result
from state_validator import StateValidator
from validator_result import ValidatorResult


class ScriptStep(StateObserver, DictSerialisable):
    """
    Abstract base class for a single step of a script
    """

    def __init__(self, *, name=None, delay_ms=0, wait_ms=200, retries=0, confirm_fn=None, label=None, line_handler=None,
                 timeout: datetime.timedelta = None, validator: StateValidator = None, monitor_label = None):
        """
        @param delay_ms: Pre-delay before the command
        @param wait_ms: Post-delay after the command
        @param retries: TODO: NOT IMPLEMENTED
        @param confirm_fn: Function to confirm the Result - takes the step as parameter fn(self)
        """
        super().__init__()

        self.name = name
        if not name:
            self.name = str(self.__class__.__name__)
        self.delay_ms = delay_ms
        self.wait_ms = wait_ms
        self.retries = retries
        self.confirm_fn = confirm_fn
        self.label = label
        self.line_handler = line_handler
        self.parent = None
        self.result = None
        self.start_time = None
        self.time_taken = None
        self.monitor_label = monitor_label  # TODO: Tie the step to the monitor

        # Default timeout
        if not timeout:
            timeout = datetime.timedelta(seconds=1.0)
        self.timeout = timeout

        self.validator: StateValidator or None = validator

    def _play(self) -> Result:
        """
        The internal/private play step (calls sub-class play() implementations)
        @return:
        """
        self.result = None  # If we've looped we may have a previous result
        self.start_time = datetime.datetime.now()

        time.sleep(self.delay_ms / 1000)
        self.result = self.play()
        time.sleep(self.wait_ms / 1000)

        if self.confirm_fn:
            self.confirm_fn(self)

        if self.validator:
            self.reset_state_done()
            while not self.done:
                time_now = datetime.datetime.now()
                step_time_interval = time_now - self.start_time
                if step_time_interval > self.timeout:
                    # TODO: Set timeout result state
                    self.set_state_done(ValidatorResult(timeout=True))

        time_now = datetime.datetime.now()
        self.time_taken = time_now - self.start_time

        return self.result

    @abstractmethod
    def play(self) -> Result:
        """
        Sub-classes to implement
        """
        raise RuntimeError("Subclass MUST implement method: play(), " + self.name)

    def success(self) -> bool:
        """
        @return: True on success
        """
        if self.confirm_fn:
            return self.confirm_fn(self.result)
        return self.result.is_success()

    def __str__(self):
        """
        Friendly string version of the step
        """
        return self.name

    def on_state_change(self, key, value, context):
        """
        This will be invoked from the monitor thread
        @param key:
        @param value:
        @param context:
        @return:
        """
        print("State: " + key + " " + value)
        if self.validator:
            self.validator.validate(self, key, value)

    @staticmethod
    def serialise_dict():
        return {
            "name": None, "delay_ms": 0, "wait_ms": 200, "retries": 0, "label": None,
            "timeout": datetime.timedelta(seconds=1), "monitor_label": None
        }

    def is_valid(self):
        """
        Returns True if the step is well-formed in the sense that it could run (ScriptKey defined a keypress etc)
        Each Step type to override as needed.
        Subclasses to override
        @return: True if the step is well-formed
        """
        return True
