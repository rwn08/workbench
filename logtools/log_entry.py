#!/user/bin/env python3

#  Sky Logtools 2020.
#
#  Richard Wakelin

from enum import Enum
from enum import IntEnum


# Where it came from
class EntrySource(IntEnum):
    unknown = 0
    driver = 1
    middleware = 2
    user = 3


# The type of info it describes
class EntryType(IntEnum):
    unknown = 0
    kern_notice = 1
    kern_emerg = 2
    kern_info = 3
    kern_warning = 4
    kern_alert = 5
    kern_error = 6
    error = 7
    warning = 8
    info = 9
    mil = 10
    fatal = 11
    # TODO: State changes in this list?


class ParseLevel(IntEnum):
    none = 0
    time = 1
    full = 2
    failed = 3


class LogEntry:
    def __init__(self, raw, parent_log):
        self.raw = raw
        self.datetime = None
        self.parent = parent_log
        self.log_type = parent_log.log_type
        self.items = {}

        self.parse_level = ParseLevel.none
        self.entry_type = EntryType.unknown
        self.source = EntrySource.unknown
        # May need refactoring, "canonical" being a quick check that the parser SHOULD work when doing full parsing
        self.is_canonical = False

        # TODO: Masked (True=removed)

        self.parse_time()
        # TODO: Enable lazy full parsing
        self.parse_full()

    def as_mw(self):
        return "-- None --"

    def as_items(self):
        result = ""

        # If there's a priority order - list them first
        order = self.__order_items__()

        if order:
            for key in order:
                value = self.items.get(key)
                if value:
                    result += key + ":" + value + " "

        for key, value in self.items.items():
            # Skip if it's already in the priority order
            if order:
                if key in order:
                    continue
            result += key + ":" + value + " "
        return result

    def evaluate_keys(self, keys_dict):
        for key in self.items.keys():
            if key in keys_dict:
                keys_dict[key] += 1
            else:
                keys_dict[key] = 1

    def evaluate_value(self, key, value_dict):
        value = self.items.get(key)
        if value is not None:
            if value in value_dict:
                value_dict[value] += 1
            else:
                value_dict[value] = 1

    # Subclasses MUST implement
    def __parse_time__(self):
        pass

    # Subclass to implement if you want items in a given order
    def __order_items__(self):
        return None

    def parse_time(self):
        if self.parse_level < ParseLevel.time:
            self.__parse_time__()
        self.parse_level = ParseLevel.time

    # Subclasses MUST implement
    # You can fail fast without flagging failed ANY non-full status sets fail
    def __parse_full__(self):
        pass

    def parse_full(self):
        if self.parse_level < ParseLevel.time:
            self.parse_time()
        if self.parse_level < ParseLevel.full:
            self.__parse_full__()

        if not self.parse_level == ParseLevel.full:
            self.parse_level = ParseLevel.failed

    # Pretty-print
    def __repr__(self):
        return self.as_mw()


