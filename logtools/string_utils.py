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
    :param pos: position within source
    :param distance: position in chars
    :return: -1 = fail, otherwise found position
    :rtype: Int
    """
    length = len(target)
    return source.find(target, pos, pos + length + distance)
