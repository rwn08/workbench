from script_step import ScriptStep
from process_utils import Result
from ui.property_sheet import PropertyDescriptor, PropertyDescriptorTable, IDescribableProperties


class ScriptLabel(ScriptStep, IDescribableProperties):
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

    @classmethod
    def describe_properties(cls, property_table: PropertyDescriptorTable):
        super().describe_properties(property_table)
        property_table.update(cls, "label", style="highlight")
