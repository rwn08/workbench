from script_step import ScriptStep
from process_utils import Result
from llama_device import LlamaDevice
from ui.property_sheet import PropertyDescriptorTable, PropertyDescriptor


class ScriptAdbCommand(ScriptStep):
    """
    Runs a command over adb connection to the Llama.
    """

    def __init__(self, call: str = "", **kwargs):
        """
        @param call: The shell command
        @param kwargs:
        """
        # REVIEW: We *could* have a setting for if the output is JSON - I think this is rare with ADB commands though.
        super().__init__(**kwargs)
        self.call = call

    def play(self) -> Result:
        """
        Runs the command over SSH and returns the Result object.
        """
        llama: LlamaDevice = self.parent.llama
        self.result = llama.run_command(self.call, cmd_type="adb", line_handler=self.line_handler, output_is_json=False)
        return self.result

    @staticmethod
    def serialise_dict():
        result = {"call": None}
        result.update(ScriptStep.serialise_dict())
        return result

    def is_valid(self):
        if self.call:
            return True
        return False

    @classmethod
    def describe_properties(cls, property_table: PropertyDescriptorTable):
        super().describe_properties(property_table)
        props = [
            PropertyDescriptor("call", style="highlight", lines=1)
        ]
        property_table.add(cls, props)
