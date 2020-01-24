from enum import Enum


# Where it came from
class EntrySource(Enum):
    unknown = 0
    driver = 1
    middleware = 2
    user = 3


# The type of info it describes
class EntryType(Enum):
    unknown = 0
    error = 1
    warning = 2
    info = 3
    # TODO: State changes in this list?


class ParseLevel(Enum):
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

        # TODO: file, line link
        # TODO: Masked (True=removed)

    def as_mw(self):
        return "-- None --"

    def as_items(self):
        result = ""
        for key, value in self.items.items():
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
            self.parse_full()

        if not self.parse_level == ParseLevel.full:
            self.parse_level = ParseLevel.failed

    # Pretty-print
    def __repr__(self):
        return self.as_mw()


