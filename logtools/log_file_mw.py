#!/usr/bin/python

#  Sky Logtools 2020.
#
#  Richard Wakelin

"""
Sky Q Middleware log file
"""

from logtools import LogFile, LogType, os
from logtools.log_entry_mw import LogEntryMw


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

        # # Fail gracefully if the file doesn't exist
        # if not os.path.exists(file_path):
        #     return
        #
        # with open(file_path) as file:
        #     lines = file.readlines()
        #
        #     # Record a last known time, so we can tag non-timestamped entries
        #     self.reset_to_epoch()
        #     utc = self.last_known_utc
        #     count = 0
        #
        #     for line in lines:
        #
        #         # Create item and add to list
        #         item = LogEntryMw(line, self, full_parse)
        #         self.items.append(item)
        #
        #         if item.is_canonical:
        #             # Get any known UTC and update the file's running UTC (this assumes events are sequential)
        #             utc = item.datetime
        #             # OR grab the last known UTC
        #             utc = self.update_utc_sequence(utc)
        #
        #         else:
        #             self.poor_formatted_items.append(item)
        #
        #         item.datetime = utc
        #
        #         count += 1
        #         if count % 100000 == 0:
        #             print("MW parse count " + str(count))

    # TODO: Create an item (to be used in refactor of file read).
    def create_entry(self, line, full_parse):
        return LogEntryMw(line, self, full_parse)
