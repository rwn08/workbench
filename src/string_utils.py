#!/usr/bin/python

#  Sky Logtools 2020.
#
#  Richard Wakelin
"""
String functions
"""
import string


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


def skip_any(source, skip_chars, pos=0):
    """
    Skips characters from skip_chars in the source string (working left-to-right), returning the position in the source
    of the first non-skip_chars char.
    :param source: the string to search - MUST be non-None
    :param skip_chars: the list of characters to skip - MUST be non-None
    :param pos: the start position - defaults to the start of string
    :return: position of first non-skip_chars character (-1 = not found)
    """
    source_length = len(source)
    i = pos
    result = -1
    while i < source_length:
        c = source[i]
        if skip_chars.find(c) == -1:
            result = i
            break
        i += 1
    return result


def rskip_any(source, skip_chars, pos=-1):
    """
    Skips characters from skip_chars in the source string (working right-to-left), returning the position in the source
    of the first non-skip_chars char.
    :param source: the string to search - MUST be non-None
    :param skip_chars: the list of characters to skip - MUST be non-None
    :param pos: the start position - defaults to the right end of string
    :return: position of first non-skip_chars character (-1 = not found)
    """
    if pos == -1:
        pos = len(source) - 1
    i = pos
    result = -1
    while i >= 0:
        c = source[i]
        if skip_chars.find(c) == -1:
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
    return isinstance(text, str)


def is_whitespace_only(text: str) -> bool:
    """
    Returns True if the input text is either empty, contains only whitespace,
    or has only line breaks (e.g., '\n', '\r\n'). Returns False if there is
    any printable character after leading whitespace.
    """
    stripped = text.lstrip()
    return stripped == ''


def is_indented_text_or_is_blank(text: str) -> bool:
    """
    Returns True if the input text is indented (i.e., starts with whitespace) OR blank.
    Only returns False if printable text is present without leading whitespace.
    :param text:
    :return:
    """
    # Check for completely blank or whitespace-only lines
    if not text.strip():
        return True

    # Check for leading whitespace
    if text[0].isspace():
        return True

    # If none of the above, return False
    return False


def line_starts_with_printable_text(text: str) -> bool:
    """
    Returns True if the input text starts with a printable character.
    This is useful for checking if a line has meaningful content.
    :param text: The input string to check.
    :return: True if the first character is printable, False otherwise.
    """
    return len(text) > 0 and text[0].isprintable() and not text[0].isspace()


def find_any(source: str, find_chars: str, pos: int = 0) -> int:
    """
    Finds any characters from find_chars in the source string (working left-to-right), returning the position in the source
    of the first find_chars char.
    :param source: the string to search - MUST be non-None
    :param find_chars: the list of characters to find - MUST be non-None
    :param pos: the start position - defaults to the start of string
    :return: position of first non-skip_chars character (-1 = not found)
    """
    source_length = len(source)
    i = pos
    result = -1
    while i < source_length:
        c = source[i]
        if find_chars.find(c) != -1:
            result = i
            break
        i += 1
    return result


def rfind_any(source, find_chars, pos=-1):
    """
    Finds characters from find_chars in the source string (working right-to-left), returning the position in the source
    of the first find_chars char.
    :param source: the string to search - MUST be non-None
    :param find_chars: the list of characters to find - MUST be non-None
    :param pos: the start position - defaults to the right end of string
    :return: position of first non-skip_chars character (-1 = not found)
    """
    if pos == -1:
        pos = len(source) - 1
    i = pos
    result = -1
    while i >= 0:
        c = source[i]
        if find_chars.find(c) != -1:
            result = i
            break
        i -= 1
    return result


# Based on
# https://stackoverflow.com/questions/29991917/indices-of-matching-parentheses-in-python
def map_matching_delimiters(s, d1='[', d2=']'):
    """
    This gives a dictionary of all matched pairs.
    Consider the input:
        'Hello abc[de[][][]f]ghi'  =>  {9: 19, 12: 13, 14: 15, 16: 17}
    """
    result = {}
    pstack = []

    for i, c in enumerate(s):
        if c == d1:
            pstack.append(i)
        elif c == d2:
            if len(pstack) == 0:
                raise IndexError("No matching opening parens at: " + str(i))
            result[pstack.pop()] = i

    if len(pstack) > 0:
        raise IndexError("No match for closing parens at: " + str(pstack.pop()))

    return result


def first_matched_delimiters(s, d1='[', d2=']'):
    """
    Finds the first opening delimiter and the position of it's paired closing delimiter.
    Returns [d1_index, d2_index]
    """
    result = []
    pstack = []

    for i, c in enumerate(s):
        if c == d1:
            pstack.append(i)
        elif c == d2:
            if len(pstack) == 0:
                raise IndexError("No opening before closing parens at: " + str(i))
            result.append([pstack.pop(), i])

            # If we're found the match for the first d1 (open) then we're done.
            if len(pstack) == 0:
                break

    if len(pstack) > 0:
        raise IndexError("No match for opening parens at: " + str(pstack.pop()))

    return result[-1]


def extract_delimited(s, d1='[', d2=']'):
    """
    Extract the string between d1 and d2, where d1 and d2 are single character
    PAIRED delimiters, the extraction is based on matching pairs.

    "Hello[world]" -> "world"
    "Hello[[world]]" -> "[world]"  Skipped nested delimiters
    "Hello[[world]", None   The outer '[' isn't paired
    """
    try:
        indices = first_matched_delimiters(s, d1, d2)
        if len(indices) == 0:
            return None

        return s[indices[0] + 1: indices[1]]
    except IndexError:
        return None


def extract_between(s: str, left: str, right: str, start=0):
    """
    From string s, starting at (optional) 'start',
    extract the string AFTER 'left' and before the following 'right'.

    This has no concept of nesting.

    e.g.
    "Ignore [mod=TV, lvl=ERROR]", "[mod=", "," -> "TV"
    """
    result = None
    left_idx = s.find(left, start)
    if left_idx != -1:
        right_start = left_idx + len(left)
        right_idx = s.find(right, right_start)
        if right_idx != -1:
            result = s[right_start:right_idx]
    return result


def blank_digits(s):
    """
    Just blanks decimal digits (see blank_numbers if you need hex)
    """
    result = ''

    for c in s:
        if c.isdecimal():
            result += '#'
        else:
            result += c

    return result


def blank_numbers(s):
    """
    Replaces decimal digits with '#', also does HEX in 0xff format
    """
    result = ''

    # 0 - text/decimals
    # 1 - Possible hex ('0' previous)
    # 2 - Hex
    mode = 0

    for c in s:
        add_char = c  # The candidate char to write

        if c.isdecimal():
            add_char = '#'
            if c == '0':
                if mode == 0:
                    mode = 1
            else:
                if mode == 1:
                    mode = 0
        else:
            if mode == 2:  # HEX
                if c in string.hexdigits:
                    add_char = '#'
                else:  # Back to text
                    mode = 0
            elif mode == 1:
                if c == 'x' or c == 'X':
                    mode = 2
                else:
                    mode = 0

        result += add_char

    return result


def blank_numbers_RENAME_ME(s, force_single=False):
    """
    Replaces decimal digits with '#', also does HEX in 0xff (AND #ff format... NOT YET!!!)

    If force_single=True ONLY 1 '#' digit will be shown (Except Hex prefixed with #, #FF becomes ##... NOT YET!!!)
    """
    result = ''

    # 0 - text/decimals
    # 1 - Possible hex ('0' previous)
    # 2 - Hex
    mode = 0
    run = False  # Run of digits

    for c in s:
        add_char = c  # The candidate char to write

        if c.isdecimal():
            add_char = '#'
            if run and force_single:
                add_char = ''
            run = True

            if c == '0':
                if mode == 0:
                    mode = 1
            else:
                if mode == 1:
                    mode = 0
        else:
            if mode == 2:  # HEX
                if c in string.hexdigits:
                    add_char = '#'
                    if run and force_single:
                        add_char = ''
                    run = True
                else:  # Back to text
                    mode = 0
                    run = False
            elif mode == 1:
                if c == 'x' or c == 'X':
                    mode = 2
                    run = False
                else:
                    mode = 0

        result += add_char

    return result


def is_match(text, value, exact_match: bool = False) -> bool:
    """
    Flexible string matching
    exact_match = True, returns text == value
    exact_match = False, returns case insensitive match of sub-string of text == value
    @text: string required
    @value: string required
    """
    result = False
    if exact_match:
        if text == value:
            result = True
    elif text.lower().find(value.lower()) != -1:
        result = True
    return result


def find_after_text(source, target, pos, distance=0) -> str | None:
    """
    Finds target at position, returning text AFTER found text.

    :param source: string to search - MUST be non-None
    :param target: string to find at specific position
    :param pos: position within source (NOTE: -1 will return -1 making for simpler chaining)
    :param distance: number of chars beyond the start position to search
    :return: None = fail, otherwise text AFTER found position
    """
    # NOTE: Find -> implies returns an index, but (confusingly) returns text. Better to use extract_after_text
    # Deprecate - to be replaced by extract_after_text (HOWEVER handling of distance parameter is different)

    result = None
    idx = find_at(source, target, pos, distance)

    if idx != -1:
        skip = len(target)
        result = source[idx + skip:]
    return result


def extract_after_text(source, target, pos=0, distance=-1) -> str | None:
    """
    Finds target (optionally at position & distance) and returns text AFTER found text.
    :param source: string to search - MUST be non-None
    :param target: string to find
    :param pos: position within source (NOTE: -1 will return -1 making for simpler chaining)
    :param distance: number of chars beyond the start position to search, -1 = no limit
    :return: None = fail, otherwise text AFTER found position
    """
    result = None
    if distance != -1:
        idx = find_at(source, target, pos, distance)
    else:
        idx = source.find(target, pos)

    if idx != -1:
        skip = len(target)
        result = source[idx + skip:]
    return result


def to_int(text: str | None) -> int | None:
    """
    Convert text to int, return None on failure.
    Can take None as input to gracefully handle nested calls.
    @param text:
    @return: int or None if failed
    """
    result = None
    try:
        result = int(text)
    except (TypeError, ValueError):
        ...
    return result


def to_float(text: str | None, default=None) -> int | None:
    """
    Convert text to float, return default on failure.
    Can take None as input to gracefully handle nested calls.
    @param text:
    @return: float or default if failed
    """
    result = default
    try:
        result = float(text)
    except (TypeError, ValueError):
        ...
    return result


def find_nearest_split(text: str, delimiters: list[str]) -> (int, str | None):
    """
    From a set of delimiters finds the one closest to the start of the string.
    e.g
        find_nearest_split("Hello[world] again", [']', '[']) => (5, "[")
    @param text:
    @param delimiters:
    @return: tuple (index in string of start char, delimiter) or (-1, None) on failure
    """
    nearest_idx = -1
    nearest_delimiter = None

    for delimiter in delimiters:
        found = text.find(delimiter)
        if found != -1:
            if nearest_idx == -1 or found < nearest_idx:
                nearest_idx = found
                nearest_delimiter = delimiter

    if nearest_idx != -1:
        return nearest_idx, nearest_delimiter
    return -1, None


def split_string_on_any(text: str, delimiters: list[str]) -> list[str]:
    """
    Split a string on any of the delimiters in the list.
    e.g.
        split_string_on_any("Hello[world] again", [']', '[']) => ["Hello", "world", " again"]
    @param text: The string to split
    @param delimiters: A list of delimiters to split on
    @return: List of 2 strings or [text]
    """
    if text is None:
        return []

    if not delimiters:
        return [text]

    split_idx, split_char = find_nearest_split(text, delimiters)
    if split_idx == -1:
        return [text]

    return text.split(split_char, maxsplit=1)


def str_to_bool(val: str, default: bool or None = None):
    """
    Convert various string representations of True/False to bool (or default if no match)
    Slight variation of:
    https://stackoverflow.com/questions/715417/converting-from-a-string-to-boolean-in-python
    Convert a string representation of truth to True or False (or default).
    True values are 'y', 'yes', 't', 'true', 'on', and '1'
    False values are 'n', 'no', 'f', 'false', 'off', and '0'.
    Uses default if anything else.
    """
    val = val.lower()
    if val in ('y', 'yes', 't', 'true', 'on', '1'):
        return True
    elif val in ('n', 'no', 'f', 'false', 'off', '0'):
        return False
    else:
        return default


def split_string_ignore_brackets(s, delimiter):
    """
    Split a string on a delimiter, ignoring any delimiters within brackets.
    This is limited as it needs paired symbols - it can't do quotes (see split_string_ignore_nested_terms).
    @param s:
    @param delimiter:
    @return: list of strings
    """
    result = []
    current = []
    stack = []

    for char in s:
        if char in '{[(':
            stack.append(char)
        elif char in '}])':
            stack.pop()

        if char == delimiter and not stack:
            result.append(''.join(current))
            current = []
        else:
            current.append(char)

    result.append(''.join(current))
    return result


def split_string_ignore_nested_terms(s, delimiter, nesting_delimiter_pairs=None, skip_empty=False):
    """
    Split a string on a delimiter, ignoring any nested delimited terms.
    This may be a little slower than split_string_ignore_brackets, but is more generic.

    e.g.
    split_string_ignore_nested_terms("Hello(big, wide, world), today", ",", {'(': ')'}) -> ["Hello(big, wide, world)", " today"]
    @param s:
    @param delimiter: {'(': ')'}
    @param nesting_delimiter_pairs: A dict of opening and closing delimiters
    @return: list of strings
    """
    result = []
    current = []
    stack = []
    expected_close_delimiter_stack = []

    # Defaults
    if not nesting_delimiter_pairs:
        nesting_delimiter_pairs = {'{': '}', '[': ']', '(': ')', '"': '"', "'": "'"}

    for char in s:
        if len(expected_close_delimiter_stack) > 0 and char == expected_close_delimiter_stack[-1]:
            stack.pop()
            expected_close_delimiter_stack.pop()
        elif char in nesting_delimiter_pairs.keys():
            stack.append(char)
            expected_close_delimiter_stack.append(nesting_delimiter_pairs[char])

        if char == delimiter and not stack:
            if not skip_empty or len(current) > 0:
                result.append(''.join(current))
            current = []
        else:
            current.append(char)

    if not skip_empty or len(current) > 0:
        result.append(''.join(current))
    return result


def replace_ignore_nested_terms(s, find_char, replace_char, nesting_delimiter_pairs=None):
    """
    Replace a character in a string, ignoring any nested delimited terms.

    e.g.
    replace_ignore_nested_terms("Hello(big, wide, world), today", ",", ":", {'(': ')'}) -> "Hello(big, wide, world): today"
    @param s:
    @param find_char:
    @param replace_char:
    @param nesting_delimiter_pairs: A dict of opening and closing delimiters
    @return: string
    """
    result = []
    stack = []
    expected_close_delimiter_stack = []

    # Defaults
    if not nesting_delimiter_pairs:
        nesting_delimiter_pairs = {'{': '}', '[': ']', '(': ')', '"': '"', "'": "'"}

    for char in s:
        if len(expected_close_delimiter_stack) > 0 and char == expected_close_delimiter_stack[-1]:
            stack.pop()
            expected_close_delimiter_stack.pop()
        elif char in nesting_delimiter_pairs.keys():
            stack.append(char)
            expected_close_delimiter_stack.append(nesting_delimiter_pairs[char])

        if char == find_char and not stack:
            result.append(replace_char)
        else:
            result.append(char)

    return ''.join(result)


def file_size_to_string(file_size):
    """
    Convert a file size in bytes to a human-readable string.
    @param file_size: the file size in bytes
    @return: the human-readable file size string
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if file_size < 1024.0:
            break
        file_size /= 1024.0
    return f"{file_size:.2f} {unit}"


def indent_text(text: str, indent: int = 2, prefix='') -> str:
    """
    Indents each line of the given text by a specified number of spaces.

    :param prefix:
    :param text: The text to indent.
    :param indent: The number of spaces to indent each line.
    :return: The indented text.
    """
    if not text:
        return ""
    return '\n'.join((' ' * indent) + prefix + line for line in text.splitlines())


def ensure_single_spacing(text: str | None) -> str | None:
    """
    Ensures that the input text has single spacing between words.
    This removes any extra spaces and ensures that there is only one space
    between words.

    :param text: The input text to process.
    :return: The processed text with single spacing.
    """
    if text is None:
        return None
    return ' '.join(text.split())
