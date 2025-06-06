"""
Classes for defining test script steps (see AsyncScript)

To create a script step:
- Inherit from this class and implement the play() method.
- Add to script types in script_framework.py
- Add to add_step_choices in script_view.py

"""
import datetime
import time
from abc import abstractmethod

import time_range
from dict_serialisable import DictSerialisable
from state_observer import StateObserver
from process_utils import Result
from state_validator import StateValidator
from stopwatch import Stopwatch
from timeout_delegate import ITimeoutDelegate
from ui.property_sheet import IDescribableProperties, PropertyDescriptorTable, PropertyDescriptor, PropertyItem
from validator_result import ValidatorResult


class ScriptStep(StateObserver, DictSerialisable, IDescribableProperties, ITimeoutDelegate):
    """
    Abstract base class for a single step of a script
    """

    def __init__(self, *, name=None, delay_ms=0, wait_ms=200, retries=0, confirm_fn=None, label=None, line_handler=None,
                 timeout: datetime.timedelta or str = None, validator: StateValidator = None, monitor_label=None,
                 disabled=False):
        """
        @param delay_ms: Pre-delay before the command
        @param wait_ms: Post-delay after the command
        @param retries: TODO: NOT IMPLEMENTED
        @param confirm_fn: Function to confirm the Result - takes the step as parameter fn(self)
        """
        super().__init__()

        self.name = name
        if not name:
            # Default name is class (removing 'Script')
            self.name = str(self.__class__.__name__).replace("Script", "")
        self.delay_ms = delay_ms
        self.wait_ms = wait_ms
        self.retries = retries
        self.confirm_fn = confirm_fn
        self.label = label
        self.line_handler = line_handler
        self.parent = None  # type "AsyncScript"
        self.result = None
        self.start_time = None  # Includes pre-delay the start of _play (note underscore)
        self.time_taken = None
        self.play_time: datetime.datetime | None = None  # Time the 'play' step starts - after any pre-delay
        self.monitor_label = monitor_label  # Ties the step to the monitor
        self.disabled = disabled  # Option to disable a step

        self.stopwatch = Stopwatch()

        self.timeout = None  # type: datetime.timedelta | None
        self.timeout_time = None  # type: datetime.datetime | None

        if type(timeout) is str:
            timeout = time_range.parse_duration(timeout)

        # Default timeout - 1sec - review
        if not timeout:
            timeout = datetime.timedelta(seconds=1.0)
        self.timeout: datetime.timedelta = timeout

        self.validators: [StateValidator] = []
        if validator:
            self.add_validator(validator)

        # MAY NOT be populated!!!
        self.framework = None  # type: "ScriptFramework"

    def add_validator(self, validator: StateValidator):
        self.validators.append(validator)

    def reset_validators(self):
        for validator in self.validators:  # type: StateValidator
            validator.reset()
            if self.parent:
                self.parent.on_validator_reset(validator)

    def on_validator(self, validator):
        """
        We're going to hard-wire into the Parent script's callback - which will in turn bubble-up to the framework's
        handler.
        We *could* add a handler here, but it's a bit too fine-grained - each step would need to be wired-in to the
        parent/framework. At present this is more than is required.
        @param validator:
        @return:
        """
        # if self.on_validator_callback:
        #     self.on_validator_callback(self, validator)
        # else:
        #     print("Step: on_validator - No validator callback!!!")

        if self.parent:
            from async_script import AsyncScript
            parent: AsyncScript = self.parent
            parent.on_validator(validator)
        else:
            print("Step: with no parent")

    def abandon_aware_pause(self, ms_pause) -> bool:
        """
        Pauses the step (blocking thread), but monitors the abandon state to allow other threads to stop it.
        @param ms_pause:
        @return: True IF parent was abandoned
        """
        result = False

        interval = datetime.timedelta(milliseconds=ms_pause)
        now = datetime.datetime.now()
        target = now + interval

        while now < target:
            time.sleep(0.05)
            if self.parent:
                if self.parent.is_abandoned():
                    result = True
                    break
            else:
                print("no parent")
            now = datetime.datetime.now()
        return result

    def reset(self):
        """
        Called prior to start/reset to clear all run-time data.
        @return:
        """
        self.result = None
        self.start_time = None
        self.time_taken = None
        self.play_time = None
        self.stopwatch.reset()
        self.reset_state_done(pending_state_resolution=False)
        self.reset_validators()

    def is_running(self):
        return self.stopwatch.is_running()

    def _play(self) -> Result:
        """
        The internal/private play step (calls sub-class play() implementations)
        @return:
        """
        self.result = None  # If we've looped we may have a previous result
        self.start_time = datetime.datetime.now()
        self.stopwatch.start()
        self.timeout_time = self.start_time + self.timeout

        if self.parent:
            self.parent.on_script_pre_step(self)
            # print(f"Script llama={self.parent.llama.ip}")

        if self.disabled:
            self.result = Result(0, text="Step disabled - skipped")
        else:
            if self.abandon_aware_pause(self.delay_ms):
                return Result(error_num=Result.ErrorNum.CANCELLED, text="Run abandoned")
            self.play_time = datetime.datetime.now()
            # This is the step ------------
            self.result = self.play()
            if self.abandon_aware_pause(self.wait_ms):
                return Result(error_num=Result.ErrorNum.CANCELLED, text="Run abandoned")

            if self.confirm_fn:
                self.confirm_fn(self)

            # Empty list is 'false'
            if self.validators:
                self.reset_state_done()
                self.reset_validators()
                # Validators may change the state of the step from the monitor thread.
                while not self.get_state_done():
                    if self.parent.is_abandoned():
                        self.result = Result(error_num=Result.ErrorNum.CANCELLED,
                                             text="Thread abandoned: This is often a user initiated stop.")
                        break
                    step_time_interval = self.calc_time_interval_from_start()

                    # for validator in self.validators:
                    # This doesn't vary by validator... We need to think about disabling the validator timeout.
                    if step_time_interval > self.timeout:
                        self.set_state_done(ValidatorResult(timeout=True))
                        self.result = Result(error_num=Result.ErrorNum.TIMEOUT, text="Validator timeout")
            else:
                self.set_state_done(validator_result=None)

        self.stopwatch.stop()
        self.time_taken = self.calc_time_interval_from_start()

        return self.result

    def calc_time_interval_from_start(self):
        """
        A 'safe' way of calculating the time since step start.
        It *IS* possible that the start_time gets reset - UI abandoning on other thread, so this is the 'safe' bit.
        @return: The time interval from start (if no start time, a 0s interval is given).
        """
        interval = None
        start_time = self.start_time
        if start_time:
            time_now = datetime.datetime.now()
            interval = time_now - start_time
        else:
            print("Step: time interval calc with None start_time - possible reset from UI")
            interval = datetime.timedelta(seconds=0)
        return interval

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

    def to_value(self):
        return ""

    def check_timeout(self) -> bool:
        """
        Checks if the step has timed-out
        @return: True if the step has timed-out
        """
        timed_out = False
        if self.timeout_time:
            timed_out = datetime.datetime.now() > self.timeout_time
            if timed_out:
                self.result = Result(error_num=Result.ErrorNum.TIMEOUT, text=f"Timeout {self.timeout} exceeded.")

        return timed_out

    def on_state_change(self, key, value, context):
        """
        This will be invoked from the monitor thread
        @param key:
        @param value:
        @param context:
        @return:
        """
        print("State: " + key + " " + value)
        if self.validators:
            for validator in self.validators:  # type: StateValidator
                validator_result = validator.validate(key, value)
                if validator_result:
                    self.on_validator(validator)
                    self.set_state_done(validator_result)

    @staticmethod
    def serialise_dict():
        return {
            "name": None, "delay_ms": 0, "wait_ms": 200, "retries": 0, "label": None,
            "timeout": datetime.timedelta(seconds=1), "monitor_label": None, "validators": [], "disabled": False
        }

    def is_valid(self):
        """
        Returns True if the step is well-formed in the sense that it could run (ScriptKey defined a keypress etc)
        Each Step type to override as needed.
        Subclasses to override
        @return: True if the step is well-formed
        """
        return True

    def to_log_line(self):
        result = ""
        disabled_warning = ""
        if self.disabled:
            disabled_warning = "*** STEP DISABLED ***"
        utc_time = ""
        if self.play_time:
            utc_time = self.play_time.astimezone(datetime.timezone.utc)
        time_str = str(utc_time).split('+', 2)[0]
        success = self.result.get_friendly_result()
        mod = "Script"
        level = "STEP"
        step_name = self.name
        value = self.to_value()
        result = f"{time_str} [mod={mod},lvl={level}] {disabled_warning} {step_name}: {value}: {success}\n"
        print(result)
        return result

    def to_summary(self):
        """
        Returns a summary of the step for reporting purposes
        @return: A summary string
        """
        result = []
        disabled_warning = ""
        if self.disabled:
            disabled_warning = "*** STEP DISABLED ***"
        utc_time = ""
        if self.play_time:
            utc_time = self.play_time.astimezone(datetime.timezone.utc)
        time_str = str(utc_time).split('+', 2)[0]
        success = Result.safe_get_friendly_result(self.result)
        step_name = self.name
        value = self.to_value()
        result.append(f"{time_str} {disabled_warning} {step_name}: {value}: {success}\n")
        if self.validators:
            for validator in self.validators:
                result.append(f"    {validator}")
        print(result)
        return "\n".join(result)

    # Generators =========================================
    destination_label_generator = None

    @classmethod
    def generate_dest_labels(cls, prop_item: PropertyItem):
        result = ["Empty"]

        if cls.destination_label_generator:
            result = cls.destination_label_generator()

        return result

    monitor_label_generator = None

    @classmethod
    def generator_get_monitor_labels(cls, prop_item: PropertyItem):
        result = ["Empty"]

        if cls.monitor_label_generator:
            result = cls.monitor_label_generator()

        return result

    @classmethod
    def describe_properties(cls, property_table: PropertyDescriptorTable):
        props = [
            PropertyDescriptor("name", tip_text="Any descriptive name you wish to give this step."),
            PropertyDescriptor("label", force_type=str,
                               tip_text="Some script steps (loop, check JSON result) refer to other script steps. Use a label to identify this step."),
            PropertyDescriptor("delay_ms", style="lowlight",
                               tip_text="Millisecond delay BEFORE this command is executed."),
            PropertyDescriptor("wait_ms", style="lowlight",
                               tip_text="Millisecond wait AFTER this command is executed before the next."),
            PropertyDescriptor("retries", hidden=True, style="lowlight", tip_text="*** NOT YET IN USE ***"),
            PropertyDescriptor("timeout",
                               tip_text="Timeout for any validator value to be detected in the (log) monitor.",
                               annotation="e.g. 5s, 1m 30s or h:mm:ss", force_type=datetime.timedelta),
            PropertyDescriptor("monitor_label", force_type=list, options_generator=cls.generator_get_monitor_labels,
                               tip_text="If you wish to validate this step, set this to the label of the 'Monitor' to use for validation."),
            PropertyDescriptor("validators", hidden=True),
            PropertyDescriptor("disabled", force_type=bool, style="lowlight",
                               tip_text="Check this to DISABLE the step. This may help you test scripts with long running steps.")
        ]
        property_table.add(cls, props)
        # property_table.update(cls, "x", style="lowlight")
