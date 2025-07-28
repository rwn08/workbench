def filter_dict(d, filters):
    """
    Filters a dict to return a copy containing ONLY entries where key is in filter (array).
    @param d: {}
    @param filters: list[str]
    @return: copy of dict
    """
    filtered_dict = {k: v for (k, v) in d.items() if k in filters}
    return filtered_dict


def filter_dict_exclude(d, excludes):
    """
    Filters a dict to return a copy containing ONLY entries where key is NOT in filter (array).
    @param d: {}
    @param excludes: list[str]
    @return: copy of dict
    """
    filtered_dict = {k: v for (k, v) in d.items() if k not in excludes}
    return filtered_dict
