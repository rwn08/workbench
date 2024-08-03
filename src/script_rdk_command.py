from glass_commands import generate_curl_rpc
from script_step import ScriptStep
from process_utils import Result
from llama_device import LlamaDevice
from ui.property_sheet import IDescribableProperties, PropertyDescriptorTable, PropertyDescriptor


class ScriptRdkCommand(ScriptStep, IDescribableProperties):
    """
    Make an RDK call, e.g.
        '{"jsonrpc":"2.0", "id":1, "method":"org.rdk.DeviceBridge.1.getFirmwareUpdateState", "params":{}}'

    """

    def __init__(self, call: str = "", **kwargs):
        """
        {"jsonrpc":"2.0", "id":1, "method":"org.rdk.DeviceBridge.1.getFirmwareUpdateState", "params":{}}
        @param call: the rdk json call (without the curl and endpoint wrappers)
        @param kwargs:
        """
        super().__init__(**kwargs)
        self.call = call

    def play(self) -> Result:
        """
        Runs the RDK command and returns the Result object.
        """
        llama: LlamaDevice = self.parent.llama
        curl_call = generate_curl_rpc(self.call)
        self.result = llama.post_ssh_command_line_callback(curl_call, line_handler=self.line_handler)
        print(self.result)
        return self.result

    @staticmethod
    def serialise_dict():
        result = ScriptStep.serialise_dict()
        result.update({
            "call": None
        })
        return result

    def is_valid(self):
        if self.call:
            return True
        return False

    @classmethod
    def describe_properties(cls, property_table: PropertyDescriptorTable):
        super().describe_properties(property_table)
        props = [
            PropertyDescriptor("call", style="highlight")
        ]
        property_table.add(cls, props)
