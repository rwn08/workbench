#!/usr/bin/python

#  Sky Logtools 2024.
#
#  Richard Wakelin

"""
LML - Least(list) Markup Language (don't bother looking this up - it's my own invention)

A minimal (least) mark-up language for migrating text data files into a form of mark-up.
The resulting mark-up (once imported) can be easily re-exported as JSON/YAML...



Key/Format
Lines beginning # are comments - no leading whitespace

Whitespace only lines - ignored


"""
from pprint import pprint

from html_utils import array_to_html_table
from string_utils import find_any


class Lml:
    """
    A list of data objects
    """

    @staticmethod
    def add_short_string(name: str, value: str):
        return ">" + name + ": " + value

    @staticmethod
    def add_bool(name: str, value: bool):
        if value:
            txt = "true"
        else:
            txt = "false"
        return ">" + name + "= " + txt

    @staticmethod
    def add_int(name: str, value: int):
        return ">" + name + "= " + str(value)

    @staticmethod
    def add_list(name: str, value: list[str]):
        result = [">" + name + "-" + str(value)]
        for line in value:
            result.append(line)
        result.append(".")
        return result

    def __init__(self, path=None):
        """
        Default init
        """
        self.data = []  # The object tree (JSON)
        if path:
            self.load(path)

    def __len__(self):
        return len(self.data)

    def load(self, file_path, default_name="name"):
        """
        Loads a list from file using the default item name.

        @param file_path:
        @param default_name:
        """
        try:
            with open(file_path) as file:
                lines = file.readlines()
                item = None
                item_stack = []
                current_name = None
                current_value = None

                for line in lines:
                    length = len(line)
                    if length > 0:
                        token = line[0]
                        if token != "#" and token != "/":

                            if token == ">":
                                delimiter_index = find_any(line, "=:")
                                nv = line.split(":", 2)
                                if len(nv) == 2:
                                    name = nv[0][1:].strip()
                                    item = {name: nv[1].strip()}
                                    self.data.append(item)
                                else:
                                    # No ':'
                                    ...
                            elif token == "@":
                                # new entry
                                if length > 1:
                                    value = line[1:].strip()
                                    item = {default_name: value}
                                    self.data.append(item)
                            else:
                                value = line.strip()
                                if value:
                                    item = {default_name: value}
                                    self.data.append(item)
        except BaseException as err:
            print(err)

    def _extract_line_value(self, line, delimiter_index):
        """
        With a delimiter at delimiter_index we extract the correct type of value
        @param line:
        @param token_index:
        @return:
        """
        c = line[delimiter_index]
        raw_value = line[delimiter_index + 1:]
        # Trim leading single space (if present)
        if raw_value[0] == " ":
            raw_value = raw_value[1:]

        if c == ':':
            return raw_value
        elif c == '=':
            first = raw_value[0]
            if first == "T" or first == "t":
                return True
            elif first == "F" or first == "f":
                return False
            elif first == "N" or first == "n":
                return None
            else:
                return int(raw_value)

    def add_fields(self, target, dictionary, start_depth=0, end_depth=-1):
        """
        Traverse nodes (optionally between start and end [tree] depths)
        Matching nodes (obj of target OR array entries of None) have dictionary entries added if NOT present).
        @param target:
        @param dictionary:
        @param start_depth:
        @param end_depth:
        @return:
        """
        ...
        self.dump()
        # TODO: Do it

        self.dump()

    def add_to_all(self, name, value, overwrite=False):
        for item in self.data:
            current_val = item.get(name)
            if current_val is None or overwrite:
                item[name] = value

    def dump(self):
        """
        Prints the index mostly for debugging - future JSON export
        """
        pprint(self.data)

    def merge(self, lml: 'Lml'):
        """
        Merges LML into this LML
        @param lml: Type is Lml (nasty forward reference technique).
        """
        self.data.extend(lml.data)

    def to_html_table(self, fields: dict) -> str:
        """
        Convert the Lml to an HTML table (using fields attributes for column values)
        @param fields:
        @return: str
        """
        return array_to_html_table(self.data, fields)
