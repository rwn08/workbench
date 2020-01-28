#  Sky Logtools 2020.
#
#  Richard Wakelin

def is_at(source, target, pos):
    """
    Retruns True if target string is at position in source string
    :param source: string to search - MUST be non-None
    :param target: string to find at specific position
    :param pos: position within source
    :return: True if target is present
    :rtype: Bool
    """
    return find_at(source, target, pos) != -1


def find_at(source, target, pos, distance=0):
    """
    Finds target at position
    :param source: string to search - MUST be non-None
    :param target: string to find at specific position
    :param pos: position within source (NOTE: -1 will return -1 making for simpler chaining)
    :param distance: number of chars beyond the start position to search
    :return: -1 = fail, otherwise found position
    :rtype: Int
    """
    if pos == -1:
        return -1

    length = len(target)
    return source.find(target, pos, pos + length + distance)


def skip_any(source, target, pos=0):
    source_length = len(source)
    i = pos
    result = -1
    while i < source_length:
        c = source[i]
        if target.find(c) is -1:
            result = i
            break
        i += 1
    return result


def rskip_any(source, target, pos=-1):
    if pos == -1:
        pos = len(source) - 1
    i = pos
    result = -1
    while i >= 0:
        c = source[i]
        if target.find(c) is -1:
            result = i
            break
        i -= 1
    return result


def skip_whitespace(source, pos=0):
    return skip_any(source, " \t\r\n", pos)
