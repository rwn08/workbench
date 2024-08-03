from dict_serialisable import DictSerialisable
from state_observer import StateObserver
from validator_result import ValidatorResult


class StateValidator(DictSerialisable):

    def __init__(self, *, pass_key=None, pass_value=None, fail_key=None, fail_value=None, timeout=None):
        self.pass_key = pass_key
        self.pass_value = pass_value
        self.fail_key = fail_key
        self.fail_value = fail_value
        self.timeout = timeout

    # def

    def validate(self, step: StateObserver, key, value):
        """
        Tests a state change (key, value) - if it resolves the 'state' (pass or fail)
        @param step:
        @param key:
        @param value:
        @return:
        """
        valid_pass = False
        valid_fail = False

        if key == self.pass_key:
            if value == self.pass_value:
                print("Valid: pass")
                valid_pass = True
        if key == self.fail_key:
            if value == self.fail_value:
                print("Valid: fail")
                valid_fail = True

        if valid_pass or valid_fail:
            step.set_state_done(ValidatorResult(success=valid_pass, fail=valid_fail))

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
