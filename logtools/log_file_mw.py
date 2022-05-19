#!/usr/bin/python

#  Sky Logtools 2020.
#
#  Richard Wakelin

"""
Sky Q Middleware log file
"""
import datetime

from logtools import LogFile, LogType, LogEntry, os
from logtools.log_entry import EntrySource, EntryType
from logtools.string_utils import is_at, skip_whitespace


class LogEntryMw(LogEntry):
    """
    Middleware log file entry
    """
    def __init__(self, raw, parent_log, full_parse=True):
        """
        init
        """
        super(LogEntryMw, self).__init__(raw, parent_log, full_parse)

    def as_mw(self):
        """
        Serialize as MV format (which is raw)
        """
        if self.masked:
            return ""

        return self.raw

    def __parse_time__(self):
        """
        Implementation of the time parsing function
        """
        self.is_canonical = LogEntryMw.is_canonical(self.raw)
        if self.is_canonical:
            self.datetime = LogEntryMw.get_date_microsecond_time(self.raw)

    # You can fail fast without flagging failed ANY non-full status sets fail
    def __parse_full__(self):
        """
        Implementation of the full parsing function
        """
        if self.is_canonical:

            source_text = self.raw[0:3]
            # print(f"Source {source_text}")
            if source_text == "NDS":
                self.source = EntrySource.middleware
            elif source_text == "DRV":
                self.source = EntrySource.driver

            sub_type = LogEntryMw.get_canonical_sub_type(self.raw)


            if sub_type is not None:
                # tag end is the first " " after the start of the sub-type
                tag_end = self.raw.find(" ", 45)
                if tag_end != -1:
                    sub_type_text = self.raw[45:tag_end]
                    #print(f"={sub_type_text}")
                    self.items["type"] = sub_type_text

                # MW : ^     UTC timestamp                     !type   -module              < N:V
                # NDS: ^[2019:12:18 05:47:19]0000000066.835415 !ERROR  -PWMC         		< p:0x000010bd P:SCD t:0x76f1a210 T:no name M:pwm_clnt_wd.c F:PWM_CLIENT_WD_RegisterWithServer L:102 > Watchdog disabled

                if sub_type == 1:
                    # !ERROR etc
                    if sub_type_text == "!MIL":
                        self.entry_type = EntryType.mil
                        # print("Milestone")
                    elif sub_type_text == "!ERROR":
                        self.entry_type = EntryType.error
                        # print("Error")
                    elif sub_type_text == "!WARN":
                        self.entry_type = EntryType.warning
                        # print("Warning")
                    elif sub_type_text == "!INFO":
                        self.entry_type = EntryType.info
                        # print("Info")
                    elif sub_type_text == "!FATAL":
                        self.entry_type = EntryType.fatal
                        # print("Fatal")

                    tag_start = self.raw.find("-", tag_end)
                    tag_end = self.raw.find("\t", tag_start)

                    if tag_end != -1:
                        # Note: tag_start + 1 to skip leading '-'
                        self.items["module"] = self.raw[tag_start + 1:tag_end].rstrip()

                        # Find the region between '<' and '>'
                        tag_start = self.raw.find("<", tag_end)
                        tag_end = self.raw.find(">", tag_start)

                        if tag_end != -1:
                            self.tag_split(self.raw[tag_start: tag_end])


                # KERNEL etc...

                elif sub_type == 2:
                    if sub_type_text == "KERN_NOTICE":
                        self.entry_type = EntryType.kern_notice
                    elif sub_type_text == "KERN_EMERG":
                        self.entry_type = EntryType.kern_emerg
                    elif sub_type_text == "KERN_INFO":
                        self.entry_type = EntryType.kern_info
                    elif sub_type_text == "KERN_WARNING":
                        self.entry_type = EntryType.kern_warning
                    elif sub_type_text == "KERN_ALERT":
                        self.entry_type = EntryType.kern_alert
                    elif sub_type_text == "KERN_ERROR":
                        self.entry_type = EntryType.kern_error

                # Everything else after tag_end is "free"-text
                first_non_whitespace = skip_whitespace(self.raw, tag_end)
                self.items["free"] = self.raw[first_non_whitespace:]

    def tag_split(self, tag_list):
        """
        The body of a MW log entry is NV pairs separated by ':'
        < p:0x000010c2 P:APP t:0x3a11cdc0 T:AS_WRKR_TH_9001 M:MwServices.cpp F:??? L:315 >

        Note: N:V pairs delimited by " "... However V can contain spaces...
        """

        colon_pos = tag_list.find(":", 0)
        # -1 removes the end ">"
        tag_length = len(tag_list)

        while colon_pos != -1:
            next_colon_pos = tag_list.find(":", colon_pos + 1)

            if colon_pos > 0:
                # Only (so far) one character
                name = tag_list[colon_pos - 1]

                # limit is the rightmost point to get the "value" from
                limit = next_colon_pos
                if limit == -1:
                    limit = tag_length - 1

                end_index = tag_list.rfind(" ", colon_pos + 1, limit)
                if end_index == -1:
                    end_index = limit

                value = tag_list[colon_pos + 1: end_index]
                self.items[name] = value
                # print(f"name = {name} : [{value}]")

            colon_pos = next_colon_pos


    # NDS: ^[2019:12:19 01:38:27]0000071534.721376 !ERROR  -AS           		< p:0x000010c2 P:APP t:0x3a11cdc0 T:AS_WRKR_TH_9001 M:MwServices.cpp F:??? L:315 > value retrived successfully for key name , prefs handle 0x46
    # DRV: ^[2019:12:18 05:47:22]0000000069.272872 KERN_WARNING CONSOLE: 026738.601 allocating a max of 511 rxcplid buffers
    @staticmethod
    def is_canonical(line):
        """
        A simple check to ensure the line looks well-formed, i.e. long enough to have a time field
        and beginning:
        ???: ^
        """

        if len(line) <= 46:
            return False

        if not (line[3] == ':') or not (line[5] == '^'):
            return False

        return True

    @staticmethod
    def get_canonical_sub_type(line):
        """
        There are 2 types of canonical log entry - this returns 1 or 2 (or None if failed)

        Assumes the line is already known to be canonical
        """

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
    def get_date_microsecond_time_ORIGINAL(line):
        """
        Gets the UTC datetime and adds the microsecond time.
        This original version uses the strptime function and is SLOW.
        """
        result = None

        # epoch = datetime.datetime(1970, 1, 1)
        # "timems":"1575914372087"
        #           1575945912.0

        # UTC time up to seconds --> 2019:12:09 17:58:30
        date_time = line[7: 26]

        # Basic sanity checks
        if line[38].isdigit() and line[43].isdigit():

            try:
                # Microsec after decimal --> 778899
                usecs = int(line[38:44])

                # Profiling shows this strptime call is very inefficient
                utc = datetime.datetime.strptime(date_time, "%Y:%m:%d %H:%M:%S")
                result = utc + datetime.timedelta(0, 0, usecs)
                # print("Time: " + time + ">", result.timestamp(), ">", usecs)
            except BaseException as err:
                print("get_date_microsecond_time " + str(err))
        else:
            # print(f"get_date_microsecond_time failed usec sanity check {line}")
            pass

        return result

    @staticmethod
    def get_date_microsecond_time(line):
        """
        Gets the UTC datetime and adds the microsecond time.
        This is a streamlined version using fixed field positions.
        """
        result = None

        # epoch = datetime.datetime(1970, 1, 1)
        # "timems":"1575914372087"
        #           1575945912.0

        #                            7  10   15   20   25
        #                            |  |    |    |    |
        # UTC time up to seconds --> 2019:12:09 17:58:30


        # Basic sanity checks
        if line[38].isdigit() and line[43].isdigit():

            try:

                yr = int(line[7: 11])
                mon = int(line[12: 14])
                day = int(line[15: 17])
                hr = int(line[18: 20])
                mnt = int(line[21: 23])
                sec = int(line[24: 26])

                # Microsec after decimal --> 778899
                usecs = int(line[38:44])

                result = datetime.datetime(year=yr, month=mon, day=day, hour=hr, minute=mnt, second=sec, microsecond=usecs)
                # print("Time: " + time + ">", result.timestamp(), ">", usecs)
            except BaseException as err:
                pass
                # print("get_date_microsecond_time " + str(err))
        else:
            # print(f"get_date_microsecond_time failed usec sanity check {line}")
            pass

        return result


class LogFileMw(LogFile):
    """
    Middleware log file
    """

    def __init__(self, file_path=None, full_parse=True):
        """
        init
        """
        if file_path is None:
            file_path = "LOGlastrun.log.real"

            # Fall-back path
            if not os.path.exists(file_path):
                file_path = "LOG.real"

        super(LogFileMw, self).__init__(file_path, LogType.mw, full_parse)

        # Fail gracefully if the file doesn't exist
        if not os.path.exists(file_path):
            return

        with open(file_path) as file:
            lines = file.readlines()

            # Record a last known time, so we can tag non-timestamped entries
            self.reset_to_epoch()
            utc = self.last_known_utc
            count = 0

            for line in lines:

                # Create item and add to list
                item = LogEntryMw(line, self, full_parse)
                self.items.append(item)

                if item.is_canonical:
                    # Get any known UTC and update the file's running UTC (this assumes events are sequential)
                    utc = item.datetime
                    # OR grab the last known UTC
                    utc = self.update_utc_sequence(utc)

                else:
                    self.poor_formatted_items.append(item)

                item.datetime = utc

                count += 1
                if count % 100000 == 0:
                    print("MW parse count " + str(count))



