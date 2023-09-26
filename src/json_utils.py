#!/usr/bin/python

#  Sky Logtools 2020.
#
#  Richard Wakelin

"""
Misc functions for dealing with JSON objects (trees of lists/dictionaries)
"""
from string_utils import *


def get_json_node(json_node, path, default=None):
    """
    Returns node at end of path defined as an array of either:
        string -> dictionary entries
        int -> array entries
            e.g. ["eventLog", 0, "action", "id"]
    :param json_node:
    :param path:
    :param default:
    :return: node value if the terminal node is a leaf (string) OR None if node not found
    """
    cur_node = json_node
    result = default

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
            cur_node = cur_node.get(p_element)
            if cur_node is None:
                break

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
