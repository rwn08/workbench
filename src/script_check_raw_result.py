from json import loads

import json_utils
import string_utils
from script_step import ScriptStep
from process_utils import Result
from ui.property_sheet import PropertyDescriptorTable, PropertyDescriptor


class ScriptCheckRawResult(ScriptStep):
    """
    test
        =       - exact equality (this should be non-whitespace/line breaks)
        absent  - not found
        find    - found (anywhere)
    """

    def __init__(self, *, find_step_label="", value=None, test="=", **kwargs):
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
        Runs the command and returns the Result object.
        """
        script = self.parent
        self.result = Result()
        step, i = script.find_labelled_step_and_pc(self.find_step_label)
        if step and step.result:
            text = step.result.get_text()
            if text is not None:
                if self.value is not None:
                    value = self.value  # This is likely to be a string from the UI, but could be JSON int or bool

                    if self.test == "=":
                        if text.rstrip() != value.rstrip():
                            self.result.set_error(
                                text="Text not expected value. Expected: " + str(value) + ", actual: " + str(text))

                    else:
                        pos = text.find(value)
                        found = pos != -1

                        if found and self.test == "absent":
                            self.result.set_error(text="Text found - expected to be absent: " + str(value))

                        if not found and self.test == "find":
                            self.result.set_error(text="Text not found: " + str(value))
            else:
                self.result.set_error(text="Result with no text")
        else:
            self.result.set_error(text="Step not found or no Result")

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
        if self.find_step_label and self.value:
            return True
        return False

    @classmethod
    def generate_test_comparitors(cls, prop_item):
        return ["=", "find", "absent"]

    @classmethod
    def describe_properties(cls, property_table: PropertyDescriptorTable):
        super().describe_properties(property_table)
        props = [
            PropertyDescriptor("find_step_label", style="highlight", force_type=list,
                               options_generator=ScriptStep.generate_dest_labels, options_filter=True,
                               tip_text="The label of the step, whose result this will check."),
            PropertyDescriptor("value", style="highlight", force_type=str, tip_text="The value to test for."),
            PropertyDescriptor("test", style="highlight", force_type=list,
                               options_generator=cls.generate_test_comparitors, options_filter=True,
                               tip_text="The type of test to apply to the value. Types 'any' and 'absent' do not require a value.")
        ]
        property_table.add(cls, props)
