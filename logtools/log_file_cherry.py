#!/usr/bin/python

#  Sky Logtools 2022.
#
#  Richard Wakelin

"""
Sky Cherry Middleware log file
"""
import datetime
import json
import traceback
from pprint import pprint

from logtools import LogFile, LogType, LogEntry, os
from logtools.log_entry import EntrySource, EntryType
from logtools.string_utils import is_at, skip_whitespace, extract_delimited
import glob


class LogEntryCherry(LogEntry):
    """
    Middleware log file entry
    """

    def __init__(self, raw, parent_log, full_parse=True):
        """
        init
        """
        super(LogEntryCherry, self).__init__(raw, parent_log, full_parse)

    def __parse_time__(self):
        """
        Implementation of the time parsing function
        """
        self.is_canonical = LogEntryCherry.is_canonical(self.raw)
        if self.is_canonical:
            self.datetime = LogEntryCherry.get_date_microsecond_time(self.raw)

    # You can fail fast without flagging failed ANY non-full status sets fail
    def __parse_full__(self):
        """
        Implementation of the full parsing function

        -300101-01:03:52.146 [mod=SystemServer,lvl= INFO] StartAlarmManagerService
        -300101-01:03:52.147 [mod=AlarmManager,lvl= INFO] Current time only 232147, advancing to build time 1651569398000
        220503-10:16:38.001 [mod=SystemServerTiming,lvl=DEBUG] StartAlarmManagerService took to complete: 2ms
        220503-10:16:38.001 [mod=SystemServer,lvl= INFO] StartInputManagerService
        220503-10:16:38.002 [mod=InputManager,lvl= INFO] Initializing input manager, mUseDevInputEventForAudioJack=true


        """
        if self.is_canonical:

            self.source = EntrySource.unknown

            tag_start = self.raw.find("[", 18)

            # tag end is the first " " after the start of the sub-type
            tag_end = self.raw.find("]", tag_start)

            bracket_term = extract_delimited(self.raw)

            if bracket_term is not None:
                items = bracket_term.split(',')

                # TODO FIXME: Range checks
                mod = 'unknown'
                level = '?'
                try:
                    mod = items[0].partition("=")[2].strip()
                    level = items[1].partition("=")[2].strip()
                except:
                    print(mod)
                    print(level)
                    pass
                # UTC timestamp        module                 level     Free
                # 220503-10:16:38.001 [mod=SystemServerTiming,lvl=DEBUG] StartAlarmManagerService took to complete: 2ms

                # !ERROR etc
                if level == "DEBUG":
                    self.entry_type = EntryType.debug
                    # print("Milestone")
                elif level == "INFO":
                    self.entry_type = EntryType.info
                    # print("Error")
                elif level == "WARN":
                    self.entry_type = EntryType.warning
                    # print("Warning")
                elif level == "ERROR":
                    self.entry_type = EntryType.error
                    # print("Info")
                elif level == "TRACE":
                    self.entry_type = EntryType.trace
                elif level == "priority":
                    self.entry_type = EntryType.priority
                else:
                    print("Unknown level:" + level)

                self.items["module"] = mod

                # Everything else after tag_end is "free"-text
                first_non_whitespace = skip_whitespace(self.raw, tag_end + 1)
                self.items["free"] = self.raw[first_non_whitespace:]

    @staticmethod
    def is_canonical(line):
        """
        A simple check to ensure the line looks well-formed, i.e. long enough to have a time field.

        -300101-01:03:52.147 [mod=AlarmManager,lvl= INFO] Current time only 232147, advancing to build time 1651569398000
        220503-10:16:38.001 [mod=SystemServerTiming,lvl=DEBUG] StartAlarmManagerService took to complete: 2ms
              |  |  |  |
              6  9  12 15
        """

        if len(line) <= 19:
            return False

        if not (line[6] == '-') or not (line[9] == ':') or not (line[15] == '.'):
            return False

        return True

    @staticmethod
    def get_date_microsecond_time(line):
        """
        Gets the UTC datetime and adds the microsecond time.
        This is a streamlined version using fixed field positions.

        220503-10:16:38.001 [mod=SystemServerTiming,lvl=DEBUG] StartAlarmManagerService took to complete: 2ms
              |  |  |  |
              6  9  12 15

        """
        result = None

        # Basic sanity checks
        if line[8].isdigit() and line[18].isdigit():

            try:

                yr = int(line[0: 2]) + 2000
                mon = int(line[2: 4])
                day = int(line[4: 6])
                hr = int(line[7: 9])
                mnt = int(line[10: 12])
                sec = int(line[13: 15])

                # Milli-sec after decimal --> 778
                micro_secs = int(line[16:19]) * 1000

                result = datetime.datetime(year=yr, month=mon, day=day,
                                           hour=hr, minute=mnt, second=sec, microsecond=micro_secs)
                # print("Time: " + time + ">", result.timestamp(), ">", micro_secs)
            except BaseException as err:
                pass
                # print("get_date_microsecond_time " + str(err))
        else:
            # print(f"get_date_microsecond_time failed usec sanity check {line}")
            pass

        return result


class LogFileCherry(LogFile):
    """
    Middleware log file

    """

    def __init__(self, file_path=None, full_parse=True):
        """
        init
        """
        if file_path is None:
            file_path = "uk.sky.cherry.log"

        super(LogFileCherry, self).__init__(file_path, LogType.cherry, full_parse)

        # Fail gracefully if the file doesn't exist
        if not os.path.exists(file_path):
            return

        try:
            with open(file_path) as file:
                lines = file.readlines()

                # Record a last known time, so we can tag non-timestamped entries
                self.reset_to_epoch()
                utc = self.last_known_utc
                count = 0

                for line in lines:

                    # Create item and add to list
                    item = LogEntryCherry(line, self, full_parse)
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
                        print("Cherry parse count " + str(count))
        except BaseException as err:
            print("File open error: " + file_path)
            print(err)
            traceback.print_tb(err.__traceback__)

if __name__ == "__main__":
    print("Cherry logs run as __main__")


def combine_logs():

    files = glob.glob("./*.log")

    pprint(f"Files: {files}")

    # FIXME: dummy filename
    master = LogFile("dummy")

    for file in files:
        log = LogFileCherry(file)
        master = master.merge(log)

    mods = master.evaluate_values("module")
    print(f"Modules: {len(mods)}")
    print(json.dumps(mods, sort_keys=False, indent=4))

    master.highlight_items_key_value("module", 'CommandAndControlServer')

    master.update_time_span()
    master.summary(deep=False)
    interval = datetime.timedelta(seconds=1)
    master.export_as_html("log_cherry.html", interval)

    return master


