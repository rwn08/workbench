import datetime

import log_list
from log_list import *
from log_file import *

from logtools import LogFile, LogType, LogEntry
from logtools.log_entry import EntrySource, EntryType
from logtools.string_utils import is_at, skip_whitespace


class LogEntryMw(LogEntry):
    def __init__(self, raw, parent_log):
        super().__init__(raw, parent_log)

    def as_mw(self):
        return self.raw

    def __parse_time__(self):
        self.is_canonical = LogEntryMw.is_canonical(self.raw)
        if self.is_canonical:
            self.datetime = LogEntryMw.get_date_microsecond_time(self.raw)

    # You can fail fast without flagging failed ANY non-full status sets fail
    def __parse_full__(self):
        if self.is_canonical:

            source_text = self.raw[0:3]
            # print(f"Source {source_text}")
            if source_text == "DRV":
                self.source = EntrySource.driver
            elif source_text == "NDS":
                self.source = EntrySource.middleware

            sub_type = LogEntryMw.get_canonical_sub_type(self.raw)


            if sub_type is not None:
                sub_type_end = self.raw.find(" ", 45)
                if sub_type_end != -1:
                    sub_type_text = self.raw[45:sub_type_end]
                    #print(f"={sub_type_text}")
                    self.items["type"] = sub_type_text


                if sub_type == 1:
                    # !ERROR etc
                    if is_at(self.raw, "!MIL", 45):
                        self.entry_type = EntryType.mil
                        print("Milestone")
                    elif is_at(self.raw, "!WARN", 45):
                        self.entry_type = EntryType.warning
                        print("Warning")
                    elif is_at(self.raw, "!ERROR", 45):
                        self.entry_type = EntryType.error
                        print("Error")

                elif sub_type == 2:
                    first_non_whitespace = skip_whitespace(self.raw, sub_type_end)
                    self.items["free"] = self.raw[first_non_whitespace:]
                    # KERNEL etc...
                    pass






    # NDS: ^[2019:12:19 01:38:27]0000071534.721376 !ERROR  -AS           		< p:0x000010c2 P:APP t:0x3a11cdc0 T:AS_WRKR_TH_9001 M:MwServices.cpp F:??? L:315 > value retrived successfully for key name , prefs handle 0x46
    # DRV: ^[2019:12:18 05:47:22]0000000069.272872 KERN_WARNING CONSOLE: 026738.601 allocating a max of 511 rxcplid buffers
    @staticmethod
    def is_canonical(line):
        # Assume a well-formed line
        result = True

        if len(line) <= 46:
            return False

        if not (line[3] == ':') or not (line[5] == '^'):
            return False

        return True

    @staticmethod
    def get_canonical_sub_type(line):
        # Assumes the line is already known to be canonical

        if len(line) <= 46:
            return None

        # We have 2 main canonical forms
        # Idx 45 == !MIL
        # There are a LOT of KERN_INFO, KERN_WARNING etc which are NOT prefixed "!"
        if line[45] == "!":
            return 1

        if line[45] == "K":
            return 2

        return None

    @staticmethod
    def get_date_microsecond_time(line):
        result = None

        # epoch = datetime.datetime(1970, 1, 1)
        # "timems":"1575914372087"
        #           1575945912.0

        # UTC time up to seconds --> 2019:12:09 17:58:30
        date_time = line[7: 26]

        try:
            # Microsec after decimal --> 778899
            usecs = int(line[38:44])

            utc = datetime.datetime.strptime(date_time, "%Y:%m:%d %H:%M:%S")
            result = utc + datetime.timedelta(0, 0, usecs)
            # print("Time: " + time + ">", result.timestamp(), ">", usecs)
        except BaseException as err:
            print(err)

        return result


class LogFileMw(LogFile):

    def __init__(self, file_path=None):
        if file_path is None:
            file_path = "LOGlastrun.log.real"

        super().__init__(file_path, LogType.mw)

        with open(file_path) as file:
            lines = file.readlines()

            # Record a last known time, so we can tag non-timestamped entries
            self.reset_to_epoch()
            utc = self.last_known_utc

            for line in lines:

                # Create item and add to list
                item = LogEntryMw(line, self)
                self.items.append(item)

                if item.is_canonical:
                    # Get any known UTC and update the file's running UTC (this assumes events are sequential)
                    utc = item.datetime
                    # OR grab the last known UTC
                    utc = self.update_utc_sequence(utc)

                else:
                    self.poor_formatted_items.append(item)

                item.datetime = utc



