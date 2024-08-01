from script_step import ScriptStep
from process_utils import Result
from llama_device import LlamaDevice


class ScriptSshCommand(ScriptStep):
    """
    Runs a shell command over an SSH connection to the Llama.
    """

    def __init__(self, call: str = "", **kwargs):
        """
        @param call: The shell command
        @param kwargs:
        """
        super().__init__(**kwargs)
        self.call = call

    def play(self) -> Result:
        """
        Runs the command over SSH and returns the Result object.
        """
        llama: LlamaDevice = self.parent.llama
        self.result = llama.post_ssh_command_line_callback(self.call, line_handler=self.line_handler)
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
