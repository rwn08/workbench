from json import loads

import json_utils
import string_utils
from script_step import ScriptStep
from process_utils import Result
from ui.property_sheet import PropertyDescriptorTable, PropertyDescriptor


class ScriptCheckMonitorState(ScriptStep):
    """
    test
        =       - exact equality (this should be non-whitespace/line breaks)
        absent  - not found
        find    - found (anywhere)
    """

    def __init__(self, *, key=None, value=None, test="=", **kwargs):
        """
        @param kwargs:
        """
        super().__init__(**kwargs)
        self.key = key
        self.value = value
        self.test = test

    def to_value(self):
        return f"{self.monitor_label}: {self.key} {self.test} {self.value}"

    def play(self) -> Result:
        """
        Runs the command and returns the Result object.
        """
        from async_script import AsyncScript

        script: AsyncScript = self.parent
        self.result = Result()

        # FIXME: !!!!!! This is developed from src/script_check_raw_result.py -- check it's working

        if self.monitor_label and self.framework:
            from log_monitor import LogMonitor
            monitor: LogMonitor = self.framework.find_monitor_with_label(self.monitor_label)
            if monitor:

                states = monitor.states
                print(f"States: {states}")

                text = states.get(self.key)
                if text is not None:
                    result_text = text
                    trigger = monitor.states_set_by_trigger.get(self.key)
                    if trigger:
                        result_text += f"\n  Checked for: {trigger.find}\n  Matched: {trigger.matched_text})"
                    self.result.set_text("Text found: " + result_text)

                    if self.value is not None:
                        value = self.value  # This is likely to be a string from the UI, but could be JSON int or bool

                        if self.test == "=":
                            if text.rstrip() != value.rstrip():
                                self.result.set_error(
                                    text="Text not expected value. Expected: " + str(value) + ", actual: " + str(text))
                        elif self.test == "any":
                            # Any value is a pass
                            ...
                        else:
                            pos = text.find(value)
                            found = pos != -1

                            if found and self.test == "absent":
                                self.result.set_error(text="Text found - expected to be absent: " + str(value))

                            if not found and self.test == "find":
                                self.result.set_error(text="Text not found: " + str(value))
                else:
                    if self.test != "absent":
                        # Absent is a pass, so everything else is a fail

                        # FIXME: Can't get to a trigger that didn't fire)
                        # result_text = text
                        # trigger = monitor.states_set_by_trigger.get(self.key)
                        # if trigger:
                        #     result_text += f"\n  Checked for: {trigger.find}\n  Matched: {trigger.matched_text})"

                        self.result.set_error(text="No text match for key: " + str(self.key))
            else:
                self.result.set_error(text="Monitor not found")

        return self.result

    # def on_state_change(self, key, value, context):
    #     super().on_state_change(key, value, context)
    #
    #     print(f"### state_change: {key} = {value}")

    @staticmethod
    def serialise_dict():
        """
        Returns a dictionary of attributes with the (constructor) default attributes.
        @return:
        """
        # We want the name to head the list, but we over-write the default delay - so 2 updates.
        result = {
            "key": "",
            "value": "",
            "test": ""
        }
        result.update(ScriptStep.serialise_dict())
        return result

    def is_valid(self):
        if self.monitor_label and self.key:
            return True
        return False

    @classmethod
    def generate_test_comparitors(cls, prop_item):
        return ["=", "find", "absent", "any"]

    @classmethod
    def describe_properties(cls, property_table: PropertyDescriptorTable):
        super().describe_properties(property_table)

        # FIXME: Add an option to update an existing descriptor - "monitor_label", style="highlight"
        props = [
            PropertyDescriptor("key", style="highlight", force_type=str, tip_text="The monitor key to test for."),
            PropertyDescriptor("value", style="highlight", force_type=str, tip_text="The value to test for."),
            PropertyDescriptor("test", style="highlight", force_type=list,
                               options_generator=cls.generate_test_comparitors, options_filter=True,
                               tip_text="The type of test to apply to the value. Types 'any' and 'absent' do not require a value.")
        ]
        property_table.add(cls, props)
