#!/usr/bin/python

#  Sky Logtools 2020.
#
#  Richard Wakelin

"""
Misc functions for dealing with JSON objects (trees of lists/dictionaries)
"""
import json
import unicodedata

import string_utils
from string_utils import *


def get_matching_array_node(json_node: [object], p_element: str):
    """
    Returns the first array node that matches the string.
    :param json_node:
    :param p_element:
    :return: the first array node that matches the string.
    """
    # FIXME: What if we want to check an int or bool?
    result = None

    match_idx = string_utils.first_matched_delimiters(p_element, "[", "]")

    if match_idx:
        node_name = p_element[:match_idx[0]]
        term = p_element[match_idx[0] + 1:match_idx[1]]
        pair = term.split("=", 1)
        attr = pair[0]
        value = None
        if len(pair) == 2:
            value = pair[1].strip("'").strip('"')

        if node_name:
            json_node = json_node.get(node_name)

        if isinstance(json_node, list):
            for item in json_node:
                if isinstance(item, dict):
                    node = item.get(attr)
                    if not value:
                        if node:
                            result = node
                            break
                    elif node == value:
                        result = item
                        break

    return result


def get_json_node(json_node: object, path: [str | int] or str or None, default: object = None,
                  strip_strings=False) -> object | list | dict | None:
    """
    Returns node at end of path defined as an array of either:
        string -> dictionary entries
        int -> array entries
            e.g. ["eventLog", 0, "action", "id"]

        To check for an item in the apps array with appId = 'com.sky.all4' and return its status:
            /apps[appId='com.sky.all4']/status

    :param json_node:
    :param path:
    :param default:
    :param strip_strings:
    :return: node value if the terminal node is a leaf (string) OR None if node not found
    """
    cur_node = json_node
    result = default

    if type(path) is str:
        path = replace_ignore_nested_terms(path, "/", ",")
        path = replace_ignore_nested_terms(path, ".", ",")
        path = split_string_ignore_nested_terms(path, ",")

        for i in range(len(path)):
            sec = path[i]
            if sec.isdigit():
                path[i] = int(sec)

    for p_element in path:
        if isinstance(p_element, int):
            if isinstance(cur_node, list):
                if len(cur_node) > p_element:
                    cur_node = cur_node[p_element]
                else:
                    break
            else:
                break
        elif is_string_type(p_element):
            if strip_strings:
                p_element = p_element.strip()

            # Check if there's a match sub-term /apps[appId='com.sky.all4']/status
            if p_element.find("[") != -1:
                cur_node = get_matching_array_node(cur_node, p_element)
            else:
                # Check for exact match
                if cur_node:
                    cur_node = cur_node.get(p_element)
                if cur_node is None:
                    break

    else:
        result = cur_node
    return result


def set_json_node(json_node: object, path: [str | int] or str or None, value=None) -> object:
    """
    Writes "value" to node at end of path defined as an array of either:
        string -> dictionary entries
        int -> array entries
            e.g. ["eventLog", 0, "action", "id"]

        This creates any needed "named" object nodes as needed.
    WARNING: Current implementation ONLY creates "named" nodes. It does NOT create indexed nodes if they do NOT exist
    already. A complete implementation will need to give some thought to the strategy needed to create intermediate
    array nodes.
    :param json_node:
    :param path:
    :param value:
    :return: the node which was written OR None if node not written.
    """
    cur_node = json_node
    result = None

    if type(path) is str:
        path = path.replace("/", ",").replace(".", ",").split(',')

    path_length = len(path)

    for p_element in path:
        path_length -= 1
        if isinstance(p_element, int):
            if isinstance(cur_node, list):
                if len(cur_node) > p_element:
                    if path_length == 0:
                        cur_node[p_element] = value
                    cur_node = cur_node[p_element]
                else:
                    # We don't extend the array - we only write if target is within bounds.
                    # If we were to extend the array, we'd need to know what to enter into the blanks: None, {}, 0, ""?
                    # while len(cur_node) <= p_element:
                    #     cur_node.append(None)

                    break
            else:
                # int (index) but not in an array - nothing to do
                break
        elif is_string_type(p_element):
            next_node = cur_node.get(p_element)
            if next_node is None:
                if path_length == 0:
                    cur_node[p_element] = value
                else:
                    # If the next item is int (array) - this is wrong (or will result in failure case)
                    cur_node[p_element] = {}
                    cur_node = cur_node[p_element]
            else:
                cur_node = next_node

    else:
        result = cur_node

    return result


def get_with_default(node, name, default):
    """
    Gets a json child attribute, OR default if not present
    """
    result = node.get(name)
    if result is None:
        result = default
    return result


def pretty_print(json, num_spaces=4):
    lines = _pretty_print(value=json, num_spaces=num_spaces)
    return "\n".join(lines)


"""
Keys must be strings, and values must be a valid JSON data type:

string
number
boolean
null

object
array
"""


def _pretty_print_dict(node: dict, num_spaces: int = 4, indent_level: int = 0) -> list[str]:
    lines = []
    spaces = " " * num_spaces * indent_level
    item_count = len(node.items())
    if item_count == 0:
        lines.append("{}")
    else:
        lines.append("{")
        item_num = 0
        for key, value in node.items():
            item_num += 1
            last_item = item_num == item_count
            delimiter = ","
            if last_item:
                delimiter = ""

            content_list = _pretty_print(key=key, value=value, num_spaces=num_spaces, indent_level=indent_level + 1,
                                         delimiter=delimiter)
            lines.extend(content_list)
        lines.append(spaces + "}")

    return lines


def _pretty_print_list(node: list, num_spaces: int = 4, indent_level: int = 0) -> list[str]:
    lines = []
    spaces = " " * num_spaces * indent_level
    item_count = len(node)
    if item_count == 0:
        lines.append(spaces + "[]")
    else:
        lines.append("[")
        item_num = 0
        for value in node:
            item_num += 1
            last_item = item_num == item_count
            delimiter = ","
            if last_item:
                delimiter = ""
            content_list = _pretty_print(value=value, num_spaces=num_spaces, indent_level=indent_level + 1,
                                         delimiter=delimiter)
            lines.extend(content_list)
        lines.append(spaces + "]")

    return lines


def _pretty_print(key: str | None = None, value: object = None, num_spaces: int = 4, indent_level: int = 0,
                  delimiter: str = "") -> list[str]:
    lines = []
    spaces = " " * num_spaces * indent_level

    key_term = ""
    if key:
        key_term = '"' + key + '": '

    if value is None:
        lines.append(spaces + key_term + 'None' + delimiter)
    elif isinstance(value, str):
        lines.append(spaces + key_term + '"' + value + '"' + delimiter)
    elif isinstance(value, bool):
        lines.append(spaces + key_term + str(value) + delimiter)
    elif isinstance(value, int):
        lines.append(spaces + key_term + str(value) + delimiter)
    elif isinstance(value, dict):
        content_list = _pretty_print_dict(value, num_spaces, indent_level)
        content = "\n".join(content_list)
        lines.append(spaces + key_term + content + delimiter)
    elif isinstance(value, list):
        content_list = _pretty_print_list(value, num_spaces, indent_level)
        content = "\n".join(content_list)
        lines.append(spaces + key_term + content + delimiter)

    return lines


def write_json_file(json_obj, path):
    """
    Write a JSON object (pretty human-readable) to a file.
    Side effects: Can throw an exception if the path is not writable etc.
    """
    with open(path, 'w') as f:
        f.write(json.dumps(json_obj, indent=4))


def to_safe_json_string(s: str) -> str:
    """
    Ensures a string is safe for JSON serialization by removing non-printable characters.

    :param s: The input string to check.
    :return: A sanitized string that is safe for JSON serialization.
    """
    return ''.join(c for c in s if unicodedata.category(c) != 'Cc')  # Remove control characters


def find_unsafe_json_chars(s: str):
    """
    Finds non-printable characters in a string that are unsafe for JSON serialization.
    """

    import unicodedata
    unsafe_chars = [c for c in s if unicodedata.category(c) == 'Cc']
    for c in unsafe_chars:
        # Get the unicode number of the character

        print(f"Unsafe character found: {c} {ord(c)} (Unicode category: {unicodedata.category(c)})")
