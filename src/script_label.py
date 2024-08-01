from script_step import ScriptStep
from process_utils import Result


class ScriptLabel(ScriptStep):
    """
    No function other than to add a labelled step to the script - so you can jump to it.
    """

    def play(self) -> Result:
        """
        Just returns success
        """
        self.result = Result()
        return self.result

    def is_valid(self):
        if self.label:
            return True
        return False
