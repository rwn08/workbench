from json import loads

import json_utils
import string_utils
from script_step import ScriptStep
from process_utils import Result
from ui.property_sheet import PropertyDescriptorTable, PropertyDescriptor


class ScriptCheckJsonResult(ScriptStep):
    """
    test
        =
        not or !=
        absent or !?
        any or ?
        <
        >
    """

    def __init__(self, *, find_step_label="", json_path="", value=None, test="=", **kwargs):
        """
        @param kwargs:
        """
        super().__init__(**kwargs)
        self.find_step_label = find_step_label
        self.json_path = json_path
        self.value = value
        self.test = test

    def to_value(self):
        return f"{self.find_step_label}: {self.json_path} {self.test} {self.value}"

    def play(self) -> Result:
        """
        Runs the command over SSH and returns the Result object.
        """
        script = self.parent
        self.result = Result()
        step, i = script.find_labelled_step_and_pc(self.find_step_label)
        if step and step.result:
            text = step.result.get_text()
            try:
                # json = loads(text)
                json = step.result.get_json(raise_on_error=True)

                # Path in comma, slash delimited or dot notation
                # result.memory
                # result/
                path = self.json_path
                node = json_utils.get_json_node(json, path, strip_strings=True)
                if node is not None:
                    value = self.value  # This is likely to be a string from the UI, but could be JSON int or bool

                    # If we created this step in the editor the value will be 'str' so we'll convert the value (if possible)
                    if type(node) is bool:
                        # See if the text IS bool
                        value = string_utils.str_to_bool(self.value, None)
                    elif self.value and type(self.value) is str:
                        # Anything else (ints), well ensure the node value is a string
                        node = str(node)
                        # Provisionally set the result text
                        self.result.set_text(f"Found node: {node}, testing: {self.test} {value}")

                        # BUT... if the <> comparators are being used we assume numeric values
                        int_val = string_utils.to_int(value)
                        int_node = string_utils.to_int(node)
                        if int_val is not None and int_node is not None:
                            value = int_val
                            node = int_node

                    if self.test == "=":
                        if node != value:
                            self.result.set_error(
                                text="Node not expected value. Expected: " + str(value) + ", actual: " + str(node))
                    elif self.test == "not" or self.test == "!=":
                        if node == value:
                            self.result.set_error(text="Node equal to failure value: " + str(node))
                    elif self.test == "<":
                        if node >= value:
                            self.result.set_error(
                                text="Node > than failure value of: " + str(value) + ", actual: " + str(node))
                    elif self.test == ">":
                        if node <= value:
                            self.result.set_error(
                                text="Node < than failure value of: " + str(value) + ", actual: " + str(node))
                    elif self.test == "absent" or self.test == "!?":
                        self.result.set_error(text="Node found - expected to be absent: " + str(node))
                else:
                    # Node missing - but we only care if we're looking for it
                    if self.test in ["any", "?", "=", "not", "!=", "<", ">"]:
                        self.result.set_error(text=f"Node not found for path: {self.json_path}")
            except:
                self.result.set_error(text="Result not json")  # This is the error text
                # TODO: We get the text from the step - so isn't this already set?
                self.result.set_text(text)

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
            "json_path": "",
            "value": "",
            "test": ""
        }
        result.update(ScriptStep.serialise_dict())
        return result

    def is_valid(self):
        if self.find_step_label and self.json_path:
            return True
        return False

    @classmethod
    def generate_test_comparitors(cls, prop_item):
        return ["=", "!=", "<", ">", "absent", "any"]

    @classmethod
    def describe_properties(cls, property_table: PropertyDescriptorTable):
        super().describe_properties(property_table)
        props = [
            PropertyDescriptor("find_step_label", style="highlight", force_type=list,
                               options_generator=ScriptStep.generate_dest_labels, options_filter=True,
                               tip_text="The label of the step, whose result this will check."),
            PropertyDescriptor("json_path", style="highlight",
                               tip_text="The path from JSON root of the node to test, dot or comma separated e.g. result, success"),
            PropertyDescriptor("value", style="highlight", force_type=str, tip_text="The value to test for."),
            PropertyDescriptor("test", style="highlight", force_type=list,
                               options_generator=cls.generate_test_comparitors, options_filter=True,
                               tip_text="The type of test to apply to the node and value. Types 'any' and 'absent' do not require a value.")
        ]
        property_table.add(cls, props)
