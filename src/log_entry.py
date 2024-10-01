#!/usr/bin/python

#  Sky Logtools 2020.
#
#  Richard Wakelin

"""
Represents a single entry in a log file (often a single line).
"""
import math
from enum import IntEnum

from string_utils import blank_numbers


class EntrySource(IntEnum):
    """
    Where it came from
    """
    unknown = 0
    driver = 1
    middleware = 2
    user = 3
    llama = 4
    cherry = 5
    script = 6


class EntryType(IntEnum):
    """
    The type of info it describes
    """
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
    debug = 12
    trace = 13
    priority = 14
    step = 15
    # State changes in this list?

    @staticmethod
    def from_string(level):
        """
        Text to a EntryType
        NOT EXHAUSTIVE
        """
        result = EntryType.unknown

        if level == "DEBUG":
            result = EntryType.debug
        elif level == "INFO":
            result = EntryType.info
        elif level == "WARN":
            result = EntryType.warning
        elif level == "ERROR":
            result = EntryType.error
        elif level == "TRACE":
            result = EntryType.trace
        elif level == "priority":
            result = EntryType.priority
        elif level == "STEP":
            result = EntryType.step

        return result


class ParseLevel(IntEnum):
    """
    The current level of parsing that's been applied to the log entry.
    As full parsing can be expensive each entry *could* be lazily parsed - hence we need to track the "level"
    of parsing applied.
    """
    none = 0
    time = 1
    full = 2
    failed = 3


class LogEntry(object):
    """
    An entry in a log file (often a single line).
    Has built-in support for a timestamp, entrytype, sourcetype
    """

    def __init__(self, raw: str, parent_log: 'LogFile', full_parse=True, entry_source=EntrySource.unknown):
        """
        Constructor
        Note: the horrible 'LiteralString' Python syntax for a forward reference.

        @type parent_log: LogFile
        """
        self.annotate = None  # Any text used to describe the line, e.g. App started: WatchTogether
        self.raw = raw  # The full text of the line
        self.pattern = None  # The body of the line with numbers '#' blanked (allowing comparisons)
        self.datetime = None
        self.parent = parent_log
        self.log_type = parent_log.log_type
        # A dictionary of parsed attributes of the line, 'module', 'free'
        self.items = {}

        self.parse_level = ParseLevel.none
        self.entry_type = EntryType.unknown
        self.source = entry_source
        # May need refactoring, "canonical" being a quick check that the parser SHOULD work when doing full parsing
        self.is_canonical = False

        # May want a more sophisticated (bitwise?) mask
        self.masked = False  # True = hide
        self.highlight = 0  # As with masks, needs review, for now 0-10 diff highlight levels

        # It IS possible to create an entry WITHOUT a log line (new 9/2024) this is for creating a log
        # where the entry data is populated during run-time and the 'raw' populated afterwards.
        # In short - the difference between reading a log and writing a new log.
        if raw:
            self.parse_time()

            # Enable lazy full parsing
            if full_parse:
                self.parse_full()

    def as_mw(self) -> str:
        """
        Serialize as MV format (which is raw unless overridden)
        """
        if self.masked:
            return ""

        return self.raw

    def as_pattern(self):
        """
        Serialize as pattern format
        """
        if self.masked:
            return ""

        return self.get_pattern()

    def as_items(self):
        """
        Serialise the NV pairs in the items list.
        """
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
        """
        Add the keys from this entry to a "keys_dict" so we can enumerate key use.
        """
        for key in self.items.keys():
            if key in keys_dict:
                keys_dict[key] += 1
            else:
                keys_dict[key] = 1

    def evaluate_value(self, key, value_dict):
        """
        For a given key in (the event's own) items adds it or increments the count of that key's value in the given
        dictionary.
        Called across a whole log will give a count of the occurrences of that key's values in the log.
        """
        value = self.items.get(key)
        if value is not None:
            if value in value_dict:
                value_dict[value] += 1
            else:
                value_dict[value] = 1

    def __parse_time__(self):
        """
        Should perform the parse of the UTC time from the "raw" event data.
        Subclasses MUST implement
        """
        pass

    def __order_items__(self):
        """
        Subclass to implement if you want items in a given order
        """
        return None

    def parse_time(self):
        """
        Calls (if needed) the implementation specific __parse_time__ function.
        """
        if self.parse_level < ParseLevel.time:
            self.__parse_time__()
        self.parse_level = ParseLevel.time

    def __parse_full__(self):
        """
        Should perform full parsing of sub-items of the raw event data.
        Subclasses MUST implement
        You can fail fast without flagging failed ANY non-full status sets fail
        """
        pass

    def parse_full(self):
        """
        Calls (if needed) the implementation specific __parse_full__ function.
        """
        if self.parse_level < ParseLevel.time:
            self.parse_time()
        if self.parse_level < ParseLevel.full:
            self.__parse_full__()

        if not self.parse_level == ParseLevel.full:
            self.parse_level = ParseLevel.failed

    # Pretty-print
    def __repr__(self):
        """
        Print nicely for debug.
        """
        return self.as_mw()

    def set_highlight(self, highlight=10, absolute=True):
        if absolute:
            self.highlight = highlight
        else:
            self.highlight = math.max(self.highlight, highlight)

    def parse_pattern(self):
        """
        A version of the raw text with the digits blanked. This allows lines to be compared
        ignoring timestamp and other numerics that may be run-time data driven.

        This is a rough-cut - it doesn't deal with hex and doesn't do anything about the number of
        digits.
        e.g.
        x=10 : x=99 both become x=## so match
        x=10 : x=180 become x=## : x=### so DON'T match
        """
        if self.pattern is None:
            self.pattern = blank_numbers(self.raw)

    def get_pattern(self):
        """
        Returns the 'pattern' - Lazily parsing it if needed.
        """
        if self.pattern is None:
            self.parse_pattern()

        return self.pattern

    def short_time(self):
        """
        Short time format (12 chars)
        @return: 13:23:45.123
        """
        result = ""
        if self.datetime:
            result = self.datetime.strftime('%H:%M:%S.%f')[:-3]
        return result

    def set_annotation(self, text):
        self.annotate = text

    def get_summary(self):
        if self.annotate:
            return self.short_time() + " " + self.annotate
        else:
            return self.raw[:100]
