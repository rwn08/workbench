#!/usr/bin/python

#  Sky Logtools 2020.
#
#  Richard Wakelin

"""
Base type for log files. This should be sub-classed to perform any custom parsing.
"""

import datetime
import os
import traceback
from enum import Enum
from pprint import pprint
import re

from file_utils import create_file_path_list
from log_entry import LogEntry
from time_range import TimeRange


class LogType(Enum):
    """
    The type of a log - may need deprecation as isinstance check would be guaranteed to be accurate
    and scale with additional types.
    """
    unknown = 0
    mw = 1
    pa = 2
    cherry = 3
    llama = 4
    script = 5


class LogFile:
    """
    Base type for logs.
    """

    def __init__(self, file_path: str, log_type=LogType.unknown, full_parse=True):
        """
        init
        """
        self.child_logs: [LogFile] = []  # Populated only when a log is merged
        self.items: [LogEntry] = []
        self.file_path = file_path
        self.constItems = {}
        self.log_type = log_type
        self.poor_formatted_items = []

        self.last_known_utc = None
        self.full_parse = full_parse
        self.earliest_time = None
        self.latest_time = None

        self.masked_count = -1  # Unknown

        self.flag_warning = False  # HACK: Provide a richer kind of flagging

        self.biggest_gap_start_idx = -1
        self.biggest_gap_interval = None

        self.read_parse()

    def __repr__(self):
        # HACK: Test emoji
        warning = ''
        if self.flag_warning:
            warning = " ⚠️"
        return str(self.__class__.__name__) + ": " + self.file_path + warning

    def read_parse(self):
        """
        Read and parse the file - creating entries for each line
        """

        file_path = self.file_path

        if not file_path:
            return

        # Fail gracefully if the file doesn't exist
        if not os.path.exists(file_path):
            return

        if os.path.isdir(file_path):
            return

        try:
            with open(file_path, 'r', encoding="ISO-8859-1") as file:
                lines = file.readlines()

                # Record a last known time, so we can tag non-timestamped entries
                self.reset_to_epoch()
                utc = self.last_known_utc
                count = 0

                for line in lines:
                    _ = self.append_line(line)

                    count += 1
                    if count % 100000 == 0:
                        print("Line parse count " + str(count))

        except BaseException as err:
            print("File open error: " + file_path)
            print(err)
            traceback.print_tb(err.__traceback__)

    def append_line(self, line):
        """
        Create a new item from the line and append (assumes chronological lines).
        Lines with no datetime are assigned the last known datetime.
        @param line:
        @return: the entry created for this line
        """
        utc = None
        # Create item and add to list
        item = self.create_entry(line, self.full_parse)

        has_content = False
        if len(line) > 2:
            has_content = True

        self.append_entry(item, has_content)

        return item

    def append_entry(self, item, has_content=True):
        """
        Adds the entry to the list of items and ensures the item and last_known time are updated.
        @param item:
        @param has_content:
        """
        self.items.append(item)
        if item.is_canonical:
            # Get any known UTC and update the file's running UTC (this assumes events are sequential)
            # OR grab the last known UTC
            utc = self.update_utc_sequence(item.datetime)
        else:
            utc = self.update_utc_sequence(None)

            if has_content:
                self.poor_formatted_items.append(item)
        item.datetime = utc

    def create_entry(self, line, full_parse):
        """
        Create an appropriate entry from the line.
        """
        raise Exception("Sub-classes MUST implement")

    def reset_to_epoch(self):
        """
        Set the last known UTC time to be the standard UNIX epoch. This should be reset when
        parsing a new file.

        As logs tend to be incremental we can maintain a last-known UTC to apply an (approximate)
        time to non-timestamped entries. This may need review, but ensuring each log entry has a
        timestamp simplifies the process of merging logs.
        """
        self.last_known_utc = datetime.datetime(1970, 1, 1)

    def update_utc_sequence(self, utc):
        """
        Takes a UTC (or None) as the next (chronological) event in a log. If the UTC is present we
        update the file's "last_known_utc". If it is None we return the last known - with the
        intention that calling-code will timestamp the event with the last known UTC.
        :param utc:
        :return: utc or last known utc
        """
        if utc is None:
            utc = self.last_known_utc
        else:
            self.last_known_utc = utc
        return utc

    def summary(self, deep=True):
        """
        Review: Print a summary of a log file.
        """
        result = []
        result.append("File " + self.file_path)
        result.append(f"  Items {len(self.items)}")
        result.append("  Masked:   " + str(self.get_masked_count()))
        result.append("  Unmasked: " + str(self.get_unmasked_count()))
        # result.append(f"  Const items {self.constItems}")
        # result.append(f"{self.consts_to_string()}")
        result.append("Time range")
        result.append(f"  {self.earliest_time}")
        result.append(f"  {self.latest_time}")
        if self.biggest_gap_start_idx >= 0:
            result.append("Biggest Time gap")
            result.append("  Start:     " + str(self.items[self.biggest_gap_start_idx].datetime))
            result.append("  End:       " + str(self.items[self.biggest_gap_start_idx + 1].datetime))
            result.append("  Duration:  " + str(self.biggest_gap_interval))
            result.append("  Start line:" + str(self.items[self.biggest_gap_start_idx].raw))
            result.append("  End line:  " + str(self.items[self.biggest_gap_start_idx + 1].raw))

        result.append(f"Non-canonically formatted lines {len(self.poor_formatted_items)}")
        if deep:
            for line in self.poor_formatted_items:
                result.append(line.__str__())
            result.append(f"Non-canonically formatted lines {len(self.poor_formatted_items)}")
        return "\n".join(result)

    def update_time_span(self):
        """
        Find the start and end times for this log.
        """
        self.earliest_time = None
        self.latest_time = None

        for item in self.items:
            if item.datetime is not None:
                if item.datetime.year > 2000:
                    self.earliest_time = item.datetime
                    break

        for item in reversed(self.items):
            if item.datetime is not None:
                if item.datetime.year > 2000:
                    self.latest_time = item.datetime
                    break

    def update_biggest_gap(self):
        """
        Find the biggest time gap in this log (requires log entries are sorted).
        """
        self.biggest_gap_start_idx = -1
        self.biggest_gap_interval = None

        idx = -1  # Ensure count is 0 at first loop entry
        previous_time = None
        previous_idx = 0

        for item in self.items:
            idx += 1
            if item.datetime is not None:
                if item.datetime.year > 2000:
                    if previous_time:
                        if not self.biggest_gap_interval:
                            # No prior interval
                            self.biggest_gap_interval = item.datetime - previous_time
                            self.biggest_gap_start_idx = previous_idx
                        elif item.datetime - previous_time > self.biggest_gap_interval:
                            # New longest gap
                            self.biggest_gap_interval = item.datetime - previous_time
                            self.biggest_gap_start_idx = previous_idx
                        else:
                            # Smaller - capture for next comparison
                            previous_time = item.datetime
                            previous_idx = idx
                    else:
                        # No previous time - capture this one
                        previous_time = item.datetime
                        previous_idx = idx

    def find_insert_index(self, utc, start_min_index=0):
        """
        Find the date-based insertion index.
        Optionally provide a start_min_index as an optimisation
        Requires start_min_index MUST be a valid index

        Backtracking - it has been found that it is possible (seen in Llama logs) for
        log entries to back-track. I've NO idea why... The start_min_index
        is an optimisation that works when sequential insertions are at the end of file
        which can be very often.
        """

        if utc is None:
            print("Impossible to insert None time")

        item_count = len(self.items)

        # Trivial case - empty list
        if item_count == 0:
            return 0

        i_min = start_min_index
        i_max = item_count - 1

        if i_min >= i_max:
            # print("Past end of source -> so reset end")
            i_min = i_max

        # Quick case - last entry is before (or same as) this utc
        val_max = self.items[i_max].datetime
        if val_max <= utc:
            return i_max + 1

        # Confirm that the entry at i_min is before utc (or we'll need to backtrack)
        val_min = self.items[i_min].datetime
        if val_min > utc:
            i_min = 0
            # print("Backtrack: min: " + str(val_min) + " > " + str(utc))

        i_mid = i_min
        # Iteration count
        i = 0

        while i_min < i_max:
            i += 1
            i_mid = (i_max + i_min) // 2
            val_mid = self.items[i_mid].datetime

            # print(f"{i_min} = {val_min}  -  {i_mid} = {val_mid}  -  {i_max} = {val_max}")

            if val_mid <= utc:
                # print(f"mid < utc {val_mid}  <  {utc}")
                i_min = i_mid + 1
                if i_min == i_max:
                    # print(f"Returning min as range is empty {val_mid}  result={i_min}  i={i}")
                    return i_min
                val_min = self.items[i_min].datetime
            # elif val_mid > utc:
            else:
                # print(f"mid > utc {val_mid}  >  {utc}")
                i_max = i_mid
                val_max = val_mid

        # print(f"Returning mid {val_mid}  result= {i_mid}  i={i}")

        # Do some checks...
        if False & True:
            # noinspection "This code is unreachable"
            if i_mid > 0:
                if self.items[i_mid - 1].datetime > utc:
                    print("Previous more than insert: (iter)" + str(i))
                    print(self.items[i_mid - 3].datetime)
                    print(self.items[i_mid - 2].datetime)
                    print(self.items[i_mid - 1].datetime)
                    print("UTC:" + str(utc))
                    pass
            if i_mid < i_max:
                if self.items[i_mid].datetime < utc:
                    print("Next less than insert: ")
                    pass
        return i_mid

    def _sort_items(self):
        """
        Sorts the items by rebuilding the list - only references to items are used.
        """
        copy_items = self.items.copy()  # This is a shallow copy
        self.items = []
        idx = 0
        for item in copy_items:
            idx = self.find_insert_index(item.datetime, idx)
            self.items.insert(idx, item)

    def check_items_ordered(self, re_sort=True):
        """
        Returns True if items were found to be sorted.
        Optionally (on by default) re-sorts in place.
        """
        result = True  # Assume good/sorted
        current: datetime.datetime | None = None
        i = 0
        for item in self.items:
            if not current:
                current = item.datetime
            else:
                if current > item.datetime:
                    result = False
                    print("Item out of sequence: " + str(i) + " " + str(re_sort))
                    current = item.datetime
                    if re_sort:
                        self._sort_items()
                        print("Re-sorted = " + str(self.check_items_ordered(re_sort=False)))
                    else:
                        print("No sort: " + self.file_path)
                    break
            i += 1
        return result

    def common_folder_name(self, log):
        """
        REVIEW: 'base' is a folder path NOT name. It looks like this will do the job:
            https://docs.python.org/3/library/os.path.html#os.path.commonpath
        @param log:
        @return:
        """
        my_path = self.file_path
        their_path = log.file_path
        if os.path.isdir(my_path):
            base = my_path
        else:
            base = os.path.dirname(my_path)
        # TODO: Check - should this be their_path???? Looks like this will ALWAYS pass.
        if my_path.find(base) != -1:
            return base
        return None

    def merge_DEPRECATE(self, log):
        """
        DEPRECATED - this is the original (working) version which ALWAYS creates a new log - re-write to do a true merge
        - it's creating a new merged log, not 'merging' into this log. Confusing and MAY be too much.
        """
        if __name__ == "__main__":
            print("Merging...")

        # Dummy name
        name = self.common_folder_name(log)
        if name is None:
            name = "Merge"

        print("New: " + name)
        # Create a log of an appropriate type if they match
        if type(self) == type(log):
            result = type(self)(name)
        else:
            result = LogFile(name)

        # Make "source" the longest list and "merge" the shorter one
        source = self
        merge = log

        if len(log.items) > len(self.items):
            source = log
            merge = self

        # Consistency check - sadly we get logs with entries out of order...
        self.check_items_ordered()
        log.check_items_ordered()

        # Copy source
        result.items = source.items.copy()
        result.poor_formatted_items = source.poor_formatted_items.copy()

        # Now add in the "merge" items
        insert_index = 0

        for item in merge.items:
            insert_index = result.find_insert_index(item.datetime, insert_index)
            result.items.insert(insert_index, item)

        for poor in merge.poor_formatted_items:
            result.poor_formatted_items.append(poor)

        result.update_time_span()
        result.update_biggest_gap()

        # print("Merge source: " + str(len(source.items)))
        # print("Merge merge: " + str(len(merge.items)))
        # print("Merge results: " + str(len(result.items)))

        return result

    def create_new_merged(self, log):
        """
        This is close to the original version which ALWAYS creates a new log.
        Creating a new log is typically overkill, but we'll provide this 'in case' we need a compatible method.
        """
        if __name__ == "__main__":
            print("Merging...")

        name = None
        if log:
            # Dummy name
            name = self.common_folder_name(log)
        if name is None:
            name = "Merge"

        # print("New: " + name)
        # Create a log of an appropriate type if they match
        if log and isinstance(self, type(log)):
            result = type(self)(name)
        else:
            result = LogFile(name)

        # Consistency check - sadly we get logs with entries out of order...
        self.check_items_ordered()
        if log:
            log.check_items_ordered()

        result.merge(self)
        return result.merge(log)

    def merge(self, log):
        """
        Merges a log into this log - requires chronologically sorted logs (i.e. no sorting is performed within each log)
        This DOES NOT sort this log prior to starting (optimization).
        This DOES NOT change the class of this log - you may wish to create a generic LogFile and merge into that.
        """

        # TEST CODE: Consistency check - sadly we get logs with entries out of order...
        # if not self.check_items_ordered(re_sort=False):
        #     print("UNSORTED log!!!")
        # log.check_items_ordered()

        if not log:
            return self

        insert_index = 0

        for item in log.items:
            insert_index = self.find_insert_index(item.datetime, insert_index)
            # TODO: This is a reference - NOT a copy, it should probably be a copy.
            self.items.insert(insert_index, item)

        for poor in log.poor_formatted_items:
            self.poor_formatted_items.append(poor)

        self.child_logs.append(log)
        self.update_time_span()
        self.update_biggest_gap()

        return self

    def dump(self):
        """
        REVIEW: A quick print/dump of the times in a log file - for debug
        """
        for item in self.items:
            if isinstance(item, LogEntry):
                print("Item: " + str(item.datetime))

    def full_parse(self):
        """
        Loops through all log entries and ensures that they have been fully parsed (in the event
        that lazy parsing has been used, so full parsing has been postponed).
        :return:
        """
        for item in self.items:
            # All items SHOULD be LogEntry
            item.parse_full()

    def refresh_masked_count(self):
        """
        Force a complete refresh of the masked_count (number of items masked).
        """
        count = 0
        for item in self.items:
            if item.masked:
                count += 1
        self.masked_count = count

    def get_masked_count(self):
        """
        Gets the count of number of items masked - refreshing if it is not known.
        """
        if self.masked_count == -1:
            self.refresh_masked_count()
        return self.masked_count

    def get_unmasked_count(self):
        """
        The count of unmasked items - this may need a refresh of the count
        """
        return len(self.items) - self.get_masked_count()

    def set_mask_count_soiled(self):
        """
        Force the next get_mask_count to recalculate.
        """
        self.masked_count = -1

    def mask_items_key_value(self, key, value=None, mask=True):
        """
        Loops through all log entries and masks (on or off) if key is present and has value
        (None == *)
        :return:
        """
        for item in self.items:
            # All items SHOULD be LogEntry
            found_value = item.items.get(key)
            if found_value:
                if value is None:
                    item.masked = mask
                elif found_value == value:
                    item.masked = mask
        self.set_mask_count_soiled()

    def mask_items_key_value_contains(self, key, value=None, mask=True):
        """
        Loops through all log entries and masks (on or off) if key is present and value contains
        (None == *)
        :return:
        """
        for item in self.items:
            # All items SHOULD be LogEntry
            found_value = item.items.get(key)
            if found_value:
                if value is None:
                    item.masked = mask
                elif found_value.find(value) != -1:
                    item.masked = mask
        self.set_mask_count_soiled()

    def mask_items_by_type(self, entry_type, mask=True):
        """
        Loops through all log entries and masks (on or off) if type matches
        :return:
        """
        for item in self.items:
            if item.entry_type == entry_type:
                item.masked = mask
        self.set_mask_count_soiled()

    def unmask_all_items(self):
        """
        Unmask all items
        """
        self.mask_all_items(False)

    def mask_all_items(self, mask=True):
        """
        Loops through all log entries and masks (on or off)
        :return:
        """
        for item in self.items:
            item.masked = mask

        # Recalc masked_count (all or nothing)
        if mask:
            self.masked_count = len(self.items)
        else:
            self.masked_count = 0

    def mask_items_by_time(self, time_range: TimeRange):
        """
        Loops through all log entries and masks items outside the time_range
        :return:
        """
        # Ignore log items until we know a timestamp
        last_known_time = None
        mask = True
        for item in self.items:
            if item.datetime is not None:
                last_known_time = item.datetime

            if last_known_time is not None:
                mask = not time_range.in_range(item.datetime)

            item.masked = mask
        self.set_mask_count_soiled()

    def highlight_items_by_type(self, entry_type, highlight=10, absolute=True):
        """
        Loops through all log entries and highlights if type matches
        :return:
        """
        for item in self.items:
            if item.entry_type == entry_type:
                item.set_highlight(highlight, absolute)

    def highlight_items_key_value(self, key, value=None, highlight=10, absolute=True):
        """
        Loops through all log entries and masks (on or off) if key is present and has value
        (None == *)
        :return:
        """
        for item in self.items:
            # All items SHOULD be LogEntry
            found_value = item.items.get(key)
            if found_value:
                if value is None:
                    item.set_highlight(highlight, absolute)
                elif found_value == value:
                    item.set_highlight(highlight, absolute)

    def update_consts(self, name, dict_vals):
        """
        Consts are named-dictionaries of dictionaries. E.g.
        cpu:
            speed: 1000
            wordsize: 32
        memory:
            speed: 600
            max: 2Gb

        update_consts therefore ensures there is a dictionary entry for "name" and updates the
        dictionary associated with name.
        """
        if dict_vals is not None:
            # Ensure the "section" of the consts dictionary is created
            name_dict = self.constItems.get(name)
            if name_dict is None:
                name_dict = {}
                self.constItems[name] = name_dict

            # Update items
            name_dict.update(dict_vals)

    def consts_to_string(self):
        """
        Consts is a dictionary with each item (section) being a dictionary. In other words a
        (2 tier tree).
        """
        result = str()

        for section, items_dic in self.constItems.items():
            result += section
            result += "\n"
            for key, value in items_dic.items():
                result += "    " + key + " : " + str(value) + "\n"
        # It appears that \n in the string is sufficient (on PC) to produce \r\n in final file.
        return result

    def serialize_as_mw(self):
        """
        Creates a string of all items in the file (in MW format)
        """
        return ''.join([item.as_mw() for item in self.items])

    def export_as_mw(self, file_path):
        """
        Serialise and save in MW format
        """
        text = self.serialize_as_mw()

        with open(file_path, mode="w") as file:
            file.write(text)

    def remove_duplicate_entries(self):
        """
        Remove entries which are exactly the same. Log rotation can create duplicates.
        Requires an time ordered log.
        @return:
        """
        last_unique_raw = None
        count = 0
        i = 0
        while i < len(self.items):
            item = self.items[i]
            if last_unique_raw:
                if item.raw == last_unique_raw:
                    del self.items[i]
                    count += 1
                else:
                    last_unique_raw = item.raw
                    i += 1
            else:
                last_unique_raw = item.raw
                i += 1
        print("remove_duplicate_entries: " + str(count) + " of " + str(len(self.items)))
        return

    def serialize_as_pattern(self):
        """
        Creates a string of all items in the file (in pattern format)
        """
        return ''.join([item.as_pattern() for item in self.items])

    def export_as_pattern(self, file_path):
        """
        Serialise and save in pattern format
        """
        text = self.serialize_as_pattern()

        with open(file_path, mode="w") as file:
            file.write(text)

    def to_pattern_set(self):
        result = set()
        for item in self.items:
            result.add(item.as_pattern())
        return result

    def to_unique_pattern_set(self):
        """
        Generate the set of patterns that appear ONLY ONCE in this log
        @return:
        """
        result = set()
        repeats = set()
        for item in self.items:
            pattern = item.as_pattern()
            if pattern in repeats:
                continue
            if pattern in result:
                # This makes it a repeat - remove from result and add to repeats
                repeats.add(pattern)
                result.remove(pattern)
            else:
                result.add(pattern)
        return result

    def evaluate_keys(self):
        """
        Creates a dictionary of the aggregate of all the keys found across all items (no values)
        :return dictionary of keys found
        """
        keys_dict = {}
        for item in self.items:
            item.evaluate_keys(keys_dict)
        return keys_dict

    def evaluate_values(self, key):
        """
        Returns a dict of the values for this key each with a count across all items.
        Keys in items:
            Error: Panic
            Error: Relax
            Warning: Don't bother
            Error: Panic
        -> Key "Error" would return:
            Panic: 2
            Relax: 1

        :returns dictionary where keys are the values found under the given key, the value is the
        count of how often the value occurs.

        """
        values_dict = {}
        for item in self.items:
            item.evaluate_value(key, values_dict)
        return values_dict

    def create_selection_by_key(self, key) -> [LogEntry]:
        """
        Creates an array of log entries which have a given key (of ANY value).
        """
        result = []

        for log_item in self.items:
            if key in log_item.items:
                result.append(log_item)

        return result

    @staticmethod
    def smart_combine(folder_path="."):
        """
        Test a folder to see which types of logs it contains, then merge to appropriate log.

        If the type of logs the folder has cannot be determined returns None
        """
        from log_file_llama import LogFileLlama
        from log_file_cherry import LogFileCherry

        log_classes = []
        log_classes.append(LogFileLlama)
        log_classes.append(LogFileCherry)

        # Get file names ONLY for the folder
        files = [f.name for f in os.scandir(folder_path) if f.is_file()]

        combined_log = None

        for cls in log_classes:
            is_root = cls.is_root_folder(cls, folder_path, files)
            if is_root:
                print(str(is_root) + ' ' + cls.__name__)

                # The list of top-level files isn't enough to merge - we need deep file list.
                paths = create_file_path_list(folder_path, exclusion_list=cls.exclude_files())
                # paths = [os.path.join(folder_path, name) for name in files]

                combined_log = LogFile.combine_logs(files_list=paths, log_class=cls)

                # Remove me - post check, items should remain ordered
                # print("Post check...")
                # combined_log.check_items_ordered()
                break

        return combined_log

    @staticmethod
    def signature_files():
        """
        An array of file names that identify a folder as being of this log type.
        """
        print("LogFile signature_files - SUB-CLASS to implement - TODO - throw exception")
        return []

    @staticmethod
    def exclude_files():
        """
        An array of file names (or fragments) to exclude from merge (combine) operations.
        """
        print("LogFile exclude_files - SUB-CLASS to override as needed")
        return ['log_combined', 'combined.log', '.html', '.wav', 'skyversion.txt', 'version.txt', 'rdk_shell.log',
                '.tgz', '.gz']

    @staticmethod
    def is_substring_in_list(text, the_list):
        for item in the_list:
            if item.find(text) != -1:
                return True
        return False

    @staticmethod
    def is_root_folder(cls, root_folder, file_list):
        """
        Determine from a list of file names if this is a log folder for this class of logs

        Requires only that ANY of the given file names is present.
        """
        result = False

        key_files = cls.signature_files()
        for key in key_files:
            # Changed - allow substring matching
            # if key in file_list:
            if cls.is_substring_in_list(key, file_list):
                result = True
                break

        return result

    @staticmethod
    def pre_process_gz(folder_path):
        """
        Find .gz files and if their counterpart (unzipped) file is missing
        unzip. Remove the .gz

        NOTE: This has NO safety-checks - it can be used in any folder.
        """
        files_list = create_file_path_list(folder_path)

        import gzip

        for file in files_list:
            ext = file[-3:]
            if ext == ".gz":
                unzipped = file[:-3]

                if unzipped not in files_list:
                    import shutil
                    with gzip.open(file, 'rb') as f_in:
                        with open(unzipped, 'wb') as f_out:
                            shutil.copyfileobj(f_in, f_out)
                os.remove(file)

    @staticmethod
    def combine_logs(folder_path=".", files_list=None, log_class=None):
        """
        Combine (merge) logs into one LogFile
        """
        # Preprocess GZ
        LogFile.pre_process_gz(folder_path)

        if files_list is None:
            files_list = create_file_path_list(folder_path, exclusion_list=LogFile.exclude_files())

        pprint(f"Files: {files_list}")

        # TODO: Rethink - this implementation means our first file becomes "master" with other files merged.
        #  Each entry retains a link to its (original) parent even after merge. This is good,
        #  because we can make post-merge filtering based on source file.
        #  We could use a concept of a log being a composite of logs, as such the first file
        #  needs to equally be a separate log file.
        master: LogFile | None = None

        for file in files_list:
            log = log_class(file)
            if not master:
                master = log
            else:
                rename = master.common_folder_name(log)
                if rename != master.file_path:
                    print("Rename master: ", rename)
                    master.file_path = rename

                master = master.merge(log)

        if master:
            master.update_time_span()
            master.summary(deep=False)
            # Debug
            # master.print_log_tree()

        return master

    def print_log_tree(self, indent=""):
        """
        Print out the tree of combined log files
        @return:
        """
        print(indent + self.file_path)
        for log in self.child_logs:
            log.print_log_tree(indent + "  ")

    def export_as_html(self, path, interval=None):
        """
        Wrapper to
        """
        if not interval:
            interval = datetime.timedelta(seconds=1)

        from log_file_export_html import LogFileExportHtml
        exporter = LogFileExportHtml()

        exporter.export_as_html(self, path, interval)

    def extract_first_regex_match_text(self, regex_pattern):
        """
        Extracts the first matching term (group) text from the log items using the given regular
        expression.

        @param: regex_pattern: The regular expression pattern to search for.
        @return: str: The extracted capture group text or None if not found.
        """
        pattern = re.compile(regex_pattern)
        for log_entry in self.items:
            match = pattern.search(log_entry.raw)
            if match:
                print(f"Match: {match.group(1)}")
                return match.group(1)
        print("No match found.")
        return None

    def extract_lines_matching_regex(self, regex_pattern):
        """
        Extracts the first matching term (group) text from the log items using the given regular
        expression.

        @param: regex_pattern: The regular expression pattern to search for.
        @return: array of tuples: the regex match and the log entry.
        """
        items = self.items
        results = []

        pattern = re.compile(regex_pattern)
        for log_entry in items:
            match = pattern.search(log_entry.raw)
            if match:
                print(f"Match: {match.group(1)}")
                results.append((match, log_entry))

        if not results:
            print("No match found.")
        return results

    def detect_repeat(self, regex_pattern, count=-1, max_interval=None):
        """
        Detects the pattern in the log items.

        @param: regex_pattern: The regular expression pattern to search for.
        @param: count: The maximum number of items to return. -1 for all.
        @param: max_interval: The maximum time interval between matches.
        @return: Array of tuples: the regex match and the log entry. Up to count items.
        """
        results = []
        pattern = re.compile(regex_pattern)

        for log_entry in self.items:
            match = pattern.search(log_entry.raw)
            if match:
                if results:
                    _, last_match_line = results[-1]
                    if not max_interval or log_entry.datetime - last_match_line.datetime < max_interval:
                        results.append((match, log_entry))
                        if 0 < count <= len(results):
                            break
                    else:
                        # Reset, storing the new entry
                        results = [(match, log_entry)]
                else:
                    results = [(match, log_entry)]
        return results

    def detect_444(self):
        # TODO: Move me
        repeats = self.detect_repeat(r"\((4 key)\), status = <DOWN>", count=3,
                                     max_interval=datetime.timedelta(seconds=2))

        return repeats

    def detect_telemetry(self):
        # Telemetry upload occurs at 15 minutes intervals - we'll give it 20mins to be safe
        # cherry/logs/slXConfMgrService.log

        repeats = self.detect_repeat(r"TELEMETRY_UPLOAD_SUCCESS")

        return repeats

    def telemetry_frequency_report(self, telemetry_tup, max_interval=None):
        """
        Generate a report on the frequency of telemetry uploads.
        """
        result = {}
        good = True
        count = len(telemetry_tup)

        if count == 0:
            return "No telemetry uploads detected."

        first_time = telemetry_tup[0][1].datetime
        last_time = telemetry_tup[-1][1].datetime
        interval: datetime.timedelta = last_time - first_time

        result["count"] = count
        result["ave_interval_sec"] = str(interval.total_seconds())

        if max_interval:
            if interval > max_interval:
                good = False

        result["within_threshold"] = good

        return result


"""
CPU under 12.5% 
 SYS_INFO_CPU_Load_split

250214-06:52:39.899 1921 3134 [mod=RDKMgr  ,lvl=DEBUG] TELELOGIGNORE Telemetry chunk 1 LogLine 4 uploaded : urrent_split":"0 C"},{"TMP_INFO_FAN_RpmMax_split":"0"},{"TMP_INFO_FAN_RpmMax_split":"0"},{"TMP_INFO_FAN_RpmCurrent_split":"0"},{"SYS_INFO_Mem_Free_split":"73.63%"},{"SYS_INFO_MEM_Used_split":"999 M"},{"SYS_INFO_totalUptime":"53"},{"SYS_INFO_CPU_Load_split":"0.58 %"},{"SYS_INFO_MEM_Total_split":"3789 M"}]}  

Capture (float):
    'SYS_INFO_CPU_Load_split\":\"(.*) %'
 
 SYS_INFO_GPU_Load_split
Report max GPU load 

250214-06:52:39.899 1921 3134 [mod=RDKMgr  ,lvl=DEBUG] TELELOGIGNORE Telemetry chunk 1 LogLine 3 uploaded : ":"06:52:33 AM"},{"SYS_INFO_CPU_CpuPolicy6MaxFrq_split":"2515 MHz"},{"SYS_INFO_CPU_CpuPolicy0MaxFrq_split":"1708 MHz"},{"SYS_INFO_CPU_CpuPolicy6CurrentFrq_split":"2515 MHz"},{"SYS_INFO_CPU_CpuPolicy0CurrentFrq_split":"1708 MHz"},{"SYS_INFO_GPU_GovernorPolicy_split":"msm-adreno-tz"},{"SYS_INFO_GPU_MaxClock_split":"780 MHz"},{"SYS_INFO_GPU_CurrentClock_split":"430 MHz"},{"SYS_INFO_GPU_NormalizedLoad_split":"0.00 %"},{"DEV_INFO_HWVersion_split":"CAD PP2 DEV"},{"SYS_INFO_STORAGE_Used_split":"7.0G"},{"SYS_INFO_STORAGE_Available_split":"62%"},{"SYS_INFO_STORAGE_Total_split":"19G"},{"PWR_INFO_USB_MaxPower_split":"0.725W"},{"PWR_INFO_USB_Power_split":"0.725W"},{"SYS_INFO_RebootReason_split":"power,pon:_triggered_from_usb"},{"SYS_INFO_GPU_Load_split":"0 %"},{"THERMAL_ZONE_TMP_split":"39 C"},{"TMP_INFO_CAMERA_TempMax_split":"0 C"},{"TMP_INFO_CAMERA_TempCurrent_split":"0 C"},{"TMP_INFO_CAMERA_TempC�  
    'SYS_INFO_GPU_Load_split\":\"(.*) %'

"""
