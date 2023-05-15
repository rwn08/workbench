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

from logtools import LogFile, LogType, os
from logtools.log_entry_cherry import LogEntryCherry
import glob


class LogFileCherry(LogFile):
    """
    Cherry log file
    """
    item_class = LogEntryCherry.__class__

    def __init__(self, file_path=None, full_parse=True):
        """
        init
        """
        if file_path is None:
            file_path = "uk.sky.cherry.log"

        super(LogFileCherry, self).__init__(file_path, LogType.cherry, full_parse)

        # # Fail gracefully if the file doesn't exist
        # if not os.path.exists(file_path):
        #     return
        #
        # try:
        #     with open(file_path, 'r', encoding="ISO-8859-1") as file:
        #         lines = file.readlines()
        #
        #         # Record a last known time, so we can tag non-timestamped entries
        #         self.reset_to_epoch()
        #         utc = self.last_known_utc
        #         count = 0
        #
        #         for line in lines:
        #
        #             # Create item and add to list
        #             item = self.create_entry(line, full_parse)
        #             self.items.append(item)
        #
        #             if item.is_canonical:
        #                 # Get any known UTC and update the file's running UTC (this assumes events are sequential)
        #                 utc = item.datetime
        #                 # OR grab the last known UTC
        #                 utc = self.update_utc_sequence(utc)
        #
        #             else:
        #                 if len(line) > 2:
        #                     self.poor_formatted_items.append(item)
        #
        #             item.datetime = utc
        #
        #             count += 1
        #             if count % 100000 == 0:
        #                 print("Cherry parse count " + str(count))
        # except BaseException as err:
        #     print("File open error: " + file_path)
        #     print(err)
        #     traceback.print_tb(err.__traceback__)

    def create_entry(self, line, full_parse):
        return LogEntryCherry(line, self, full_parse)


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
