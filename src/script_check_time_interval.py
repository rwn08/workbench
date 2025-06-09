from json import loads

import json_utils
import string_utils
from script_step import ScriptStep
from process_utils import Result
from time_range import parse_duration, encode_duration
from ui.property_sheet import PropertyDescriptorTable, PropertyDescriptor


class ScriptCheckTimeInterval(ScriptStep):
    """
    Compares the start_time of a labelled step with this steps start_time
    test
        <
        >
    """

    def __init__(self, *, find_step_label="", value=None, test="<", **kwargs):
        """
        @param kwargs:
        """
        super().__init__(**kwargs)
        self.find_step_label = find_step_label
        self.value = value
        self.test = test

    def to_value(self):
        return f"{self.find_step_label}: {self.test} {self.value}"

    def play(self) -> Result:
        """
        Runs the command comparing the start_time of a labelled step with this start_time returns the Result object.
        """
        script = self.parent
        self.result = Result()
        step, i = script.find_labelled_step_and_pc(self.find_step_label)
        if step and step.result:
            step_time = step.start_time

            value = self.value

            # If we created this step in the editor the value will be 'str' so we'll convert the value (if possible)
            target_interval = parse_duration(value)
            measured_interval = self.start_time - step_time

            self.result.set_text("Measured interval: " + encode_duration(measured_interval) +
                                 ", target interval: " + encode_duration(target_interval))

            if self.test == "<":
                if measured_interval >= target_interval:
                    self.result.set_error(
                        text="Time > than failure value of: " + str(value) + ", actual: " + encode_duration(
                            measured_interval))
            elif self.test == ">":
                if measured_interval <= target_interval:
                    self.result.set_error(
                        text="Time < than failure value of: " + str(value) + ", actual: " + encode_duration(
                            measured_interval))

        return self.result

    @staticmethod
    def serialise_dict():
        """
        Returns a dictionary of attributes with the (constructor) default attributes.
        @return:
        """
        # We want the name to head the list, but we over-write the default delay - so 2 updates.
        result = {
            "find_step_label": "",
            "value": "",
            "test": ""
        }
        result.update(ScriptStep.serialise_dict())
        return result

    def is_valid(self):
        if self.find_step_label and self.value and self.test:
            return True
        return False

    @classmethod
    def generate_test_comparitors(cls, prop_item):
        return ["<", ">"]

    @classmethod
    def describe_properties(cls, property_table: PropertyDescriptorTable):
        super().describe_properties(property_table)
        props = [
            PropertyDescriptor("find_step_label", style="highlight", force_type=list,
                               options_generator=ScriptStep.generate_dest_labels, options_filter=True,
                               tip_text="The label of the step, whose result this will check."),
            PropertyDescriptor("value", style="highlight", force_type=str,
                               tip_text="The time interval value to test for. (30s, 1m, 2h, etc.)"),
            PropertyDescriptor("test", style="highlight", force_type=list,
                               options_generator=cls.generate_test_comparitors, options_filter=True,
                               tip_text="The type of test to apply to the node and value.")
        ]
        property_table.add(cls, props)
