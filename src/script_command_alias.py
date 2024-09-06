import glass_commands
from script_step import ScriptStep
from process_utils import Result
from llama_device import LlamaDevice
from ui.property_sheet import IDescribableProperties, PropertyDescriptorTable, PropertyDescriptor


class ScriptCommandAlias(ScriptStep, IDescribableProperties):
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

    def play(self) -> Result:
        """
        Runs the command and returns the Result object.
        """
        llama: LlamaDevice = self.parent.llama
        self.result = llama.run_glass_command_by_alias(self.call)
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
    def get_aliases_generator(cls, prop_item):
        cmds = glass_commands.glass_cmds
        aliases = []
        for cmd in cmds:
            alias = cmd.get("alias")
            if alias:
                group = cmd.get("group")
                if group and group.find("[") == -1:
                    aliases.append(alias)
        return aliases

    @classmethod
    def describe_properties(cls, property_table: PropertyDescriptorTable):
        super().describe_properties(property_table)
        props = [
            PropertyDescriptor("call", force_type=list, style="highlight",
                               options_generator=cls.get_aliases_generator, options_filter=True,
                               tip_text="The 'alias' for the Workbench command you wish to call. Aliases can be found in the Workbench main window command description.")
        ]
        property_table.add(cls, props)

