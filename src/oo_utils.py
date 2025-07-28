import builtins


def delegate_prototype_check(obj, *, methods: list = [], attributes: list = [], require=False,
                             aggressive_assert=True) -> bool:
    """
    Provides run-time checking of a "delegate" object for required methods and attributes.
    @param obj: The delegate
    @param methods: list[str]
    @param attributes: list[str]
    @param require: Is the delegate (obj) needed? (i.e. is None a failure)
    @param aggressive_assert: If true we raise an exception for any failures
    @return: True is obj is compliant
    """
    result = True

    if not obj:
        if require:
            result = False
            print("Delegate missing")
            if aggressive_assert:
                raise AssertionError("Delegate missing")

    for method in methods:
        if method not in dir(obj):
            result = False
            print("Method missing: " + method)
            if aggressive_assert:
                raise AssertionError("Delegate method missing: " + method)
    for attribute in attributes:
        if not hasattr(obj, attribute):
            result = False
            print("Attribute missing: " + attribute)
            if aggressive_assert:
                raise AssertionError("Delegate attribute missing: " + attribute)
    return result


def has_method(obj, method_name):
    method = getattr(obj, method_name, None)
    if callable(method):
        return True
    return False


primitives = (bool, str, int, float, type(None), list, dict)


def is_builtin(obj):
    return isinstance(obj, primitives)
