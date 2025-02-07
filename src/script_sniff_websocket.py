from time import sleep

import glass_commands
import monitor_websocket
from script_step import ScriptStep
from process_utils import Result
from llama_device import LlamaDevice
from ui.property_sheet import IDescribableProperties, PropertyDescriptorTable, PropertyDescriptor
from ws_commands import as_ws_commands


class ScriptSniffWebsocket(ScriptStep, IDescribableProperties):
    """
    Call a command (glass_commands.py) by its alias.
    """

    def __init__(self, call: str = "", **kwargs):
        """
        @param call: str the command alias (see glass_commands.py)
        @param kwargs:
        """
        super().__init__(**kwargs)
        self.call = call

    def async_line_update(self, response):
        print(f"Response: {response}")
        self.result = Result(0, response)
        self.result.set_is_json()

    def play(self) -> Result:
        """
        Runs the command and returns the Result object.
        """
        llama: LlamaDevice = self.parent.llama
        self.result = None
        try:
            monitor_websocket.SniffWebsocket(llama.ip, port=9005, api=self.call, callback=self.async_line_update)
            while not self.result:
                print("Waiting...")
                sleep(0.2)
        except Exception as e:
            print(f"Exception: {e}")
            self.result = Result(1, str(e))
        return self.result

    def to_value(self):
        return f"{self.call}"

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
    def get_ws_generator(cls, prop_item):
        cmds = as_ws_commands
        names = []
        for cmd_dict in cmds:
            cmd = cmd_dict.get("cmd")
            if cmd:
                names.append(cmd)
        return names

    @classmethod
    def describe_properties(cls, property_table: PropertyDescriptorTable):
        super().describe_properties(property_table)
        props = [
            PropertyDescriptor("call", force_type=list, style="highlight",
                               options_generator=cls.get_ws_generator, options_filter=True,
                               tip_text="The path of the Websocket you wish to call.")
        ]
        property_table.add(cls, props)
