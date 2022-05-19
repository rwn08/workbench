#!/usr/bin/python

#  Sky Logtools 2020.
#
#  Richard Wakelin
"""
String functions
"""


def is_at(source, target, pos):
    """
    Returns True if target string is at position in source string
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
    """
    Skips characters from target in the source string (working left-to-right), returning the position in the source
    of the first non-target char.
    :param source: the string to search - MUST be non-None
    :param target: the list of characters to skip - MUST be non-None
    :param pos: the start position - defaults to the start of string
    :return: position of first non-Target character (-1 = not found)
    """
    source_length = len(source)
    i = pos
    result = -1
    while i < source_length:
        c = source[i]
        if target.find(c) == -1:
            result = i
            break
        i += 1
    return result


def rskip_any(source, target, pos=-1):
    """
    Skips characters from target in the source string (working right-to-left), returning the position in the source
    of the first non-target char.
    :param source: the string to search - MUST be non-None
    :param target: the list of characters to skip - MUST be non-None
    :param pos: the start position - defaults to the right end of string
    :return: position of first non-Target character (-1 = not found)
    """
    if pos == -1:
        pos = len(source) - 1
    i = pos
    result = -1
    while i >= 0:
        c = source[i]
        if target.find(c) == -1:
            result = i
            break
        i -= 1
    return result


def skip_whitespace(source, pos=0):
    """
    As skip_any with a predefined set of "whitespace" characters (NOTE: NOT all non-printing characters)
    :param source:
    :param pos:
    :return:
    """
    return skip_any(source, " \t\r\n", pos)


def count_space(source, pos=0):
    """
    Count contiguous space or tab characters.
    :param source:
    :param pos:
    :return:
    """
    return skip_any(source, " \t", pos) - pos


def count_space_units(source, pos=0, tab=4):
    """
    Provides a white-space count in "units" where " " = 1 and '/t' = tab (default 4)
    :param source:
    :param pos:
    :param tab: Value of tab char
    :return:
    """

    end = count_space(source, pos)
    if end == -1:
        return 0

    result = 0

    for char in source[pos:pos + end]:
        if char == ' ':
            result += 1
        elif char == '\t':
            result += tab

    return result


def is_string_type(text):
    """
    Python 2.7 - could need basestring
        if isinstance(text, str) or isinstance(text, basestring):

    Python 3 version only requires: isinstance(text, str):
        if isinstance(text, str):

    :param text:
    :return:
    """
    if isinstance(text, str):
        return True
    return False
