import datetime

from ui.property_sheet import IDescribableProperties, PropertyDescriptorTable, PropertyDescriptor


class ValidatorResult(IDescribableProperties):
    """
    The result of validation - ONLY created when there IS a result.
    Could be an enum
    """

    def __init__(self, *, success: bool = False, fail: bool = False, timeout: bool = False, validator=None):
        self.success = success
        self.fail = fail
        self.timeout = timeout
        self.validator = validator  # This is be StateValidator, but will create a circular import

    def __str__(self):
        return f"ValidatorResult(success: {self.success}, fail: {self.fail}, timeout: {self.timeout})"

    @classmethod
    def describe_properties(cls, property_table: PropertyDescriptorTable):
        props = [
            PropertyDescriptor("success", style="highlight", force_type=bool,
                               tip_text="Did the validator pass.", read_only=True),
            PropertyDescriptor("fail", style="highlight", force_type=bool,
                               tip_text="Did the validator fail.", read_only=True),
            PropertyDescriptor("timeout", force_type=datetime.timedelta, read_only=True)
        ]
        property_table.add(cls, props)
