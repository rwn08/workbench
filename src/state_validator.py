import datetime

from dict_serialisable import DictSerialisable
from ui.property_sheet import PropertyDescriptorTable, PropertyDescriptor, IDescribableProperties
from validator_result import ValidatorResult


class StateValidator(DictSerialisable, IDescribableProperties):

    def __init__(self, *, pass_key=None, pass_value=None, fail_key=None, fail_value=None, timeout=None):
        self.pass_key = pass_key
        self.pass_value = pass_value
        self.fail_key = fail_key
        self.fail_value = fail_value
        self.timeout = timeout

        self.validator_result = None

    def validate(self, key, value):
        """
        Tests a state change (key, value) - if it resolves the 'state' (pass or fail)
        @param step:
        @param key:
        @param value:
        @return: ValidatorResult or None (unresolved)
        """
        valid_pass = False
        valid_fail = False

        if key == self.pass_key:
            if value == self.pass_value or self.pass_value == "*":
                print("Valid: pass")
                valid_pass = True
        if key == self.fail_key:
            if value == self.fail_value:
                print("Valid: fail")
                valid_fail = True

        if valid_pass or valid_fail:
            self.validator_result = ValidatorResult(success=valid_pass, fail=valid_fail, validator=self)

        return self.validator_result

    def reset(self):
        self.validator_result = None

    def __str__(self):
        v_res = None
        if self.validator_result:
            v_res = str(self.validator_result)
        return f"StateValidator(pass_key: {self.pass_key}, pass_value: {self.pass_value}, fail_key: {self.fail_key}, fail_value: {self.fail_value} -> Result: {v_res})"

    @staticmethod
    def serialise_dict():
        return {"pass_key": None, "pass_value": None, "fail_key": None, "fail_value": None, "timeout": None}

    def is_valid(self):
        """
        This is the "well formedness" of the object ***NOT*** if the validation has succeeded!!!
        @return:
        """
        if self.pass_key and self.pass_value:
            return True
        if self.fail_key and self.fail_value:
            return True
        return False

    @classmethod
    def describe_properties(cls, property_table: PropertyDescriptorTable):
        props = [
            PropertyDescriptor("pass_key", style="highlight", force_type=str,
                               tip_text="The Trigger key to observe."),
            PropertyDescriptor("pass_value", style="highlight", force_type=str,
                               tip_text="The value of the Trigger key needed for the validator to pass. * == ANY"),
            PropertyDescriptor("fail_key", force_type=str),
            PropertyDescriptor("fail_value", force_type=str),
            PropertyDescriptor("timeout", force_type=datetime.timedelta)
        ]
        property_table.add(cls, props)
