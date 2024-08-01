from json import loads

import json_utils
from script_step import ScriptStep
from process_utils import Result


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
                json = loads(text)
                node = json_utils.get_json_node(json, self.json_path)
                if node:
                    if self.test == "=":
                        if node != self.value:
                            self.result.set_error(
                                text="Node not expected value. Expected: " + str(self.value) + ", actual: " + str(node))
                    elif self.test == "not" or self.test == "!=":
                        if node == self.value:
                            self.result.set_error(text="Node equal to failure value: " + str(node))
                    elif self.test == "<":
                        if node >= self.value:
                            self.result.set_error(
                                text="Node > than failure value of: " + str(self.value) + ", actual: " + str(node))
                    elif self.test == ">":
                        if node <= self.value:
                            self.result.set_error(
                                text="Node < than failure value of: " + str(self.value) + ", actual: " + str(node))
                    elif self.test == "absent" or self.test == "!?":
                        self.result.set_error(text="Node found - expected to be absent: " + str(node))
                else:
                    if self.test == "any" or self.test == "?":
                        self.result.set_error(text="Node not found")
            except:
                self.result.set_error(text="Result not json")

        return self.result

    def is_valid(self):
        if self.find_step_label and self.json_path:
            return True
        return False
