from script_step import ScriptStep
from process_utils import Result
from llama_device import LlamaDevice


class ScriptCommandAlias(ScriptStep):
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
