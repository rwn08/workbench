"""
Functions for arrays of objects.
"""


def find_first_matching(items: [object], attr: str, value):
    """
    Find the first item in a list matching attr=value
    @return: obj or None
    """
    for item in items:
        try:
            if getattr(item, attr) == value:
                return item
        except AttributeError:
            # Just consume it
            ...
    return None


def get_items_matching(items: [object], attr: str, value) -> list:
    """
    Gets a list of matching items.
    @return: list of items with attr=value
    """
    result = []
    for item in items:
        try:
            if getattr(item, attr) == value:
                result.append(item)
        except AttributeError:
            ...

    return result


def get_values_set_for_attribute(items: [object], attr: str):
    """
    The set of values for a given key.
    @return: A set of values
    """
    result = set()

    for item in items:
        try:
            value = getattr(item, attr)
            if value not in result:
                result.add(value)
        except AttributeError:
            ...

    return result
