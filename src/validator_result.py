class ValidatorResult:
    """
    The result of validation - ONLY created when there IS a result.
    Could be an enum
    """

    def __init__(self, *, success: bool = False, fail: bool = False, timeout: bool = False):
        self.success = success
        self.fail = fail
        self.timeout = timeout
