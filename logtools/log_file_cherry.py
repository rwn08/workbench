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
    item_class = LogEntryCherry

    @staticmethod
    def signature_files():
        print("LogFileCherry signature_files")
        return ['bootstat.log', 'cameraserver.log', 'properties.log']

    def __init__(self, file_path=None, full_parse=True):
        """
        init
        """
        if file_path is None:
            file_path = "uk.sky.cherry.log"

        super(LogFileCherry, self).__init__(file_path, LogType.cherry, full_parse)

    def create_entry(self, line, full_parse):
        return LogEntryCherry(line, self, full_parse)


if __name__ == "__main__":
    print("Cherry logs run as __main__")


# def combine_logs():
#     """
#     TODO: DEPRECATE - see implementation in LogFile
#     """
#     files = glob.glob("./*.log")
#
#     pprint(f"Files: {files}")
#
#     # Dummy filename
#     master = LogFile("dummy")
#
#     for file in files:
#         log = LogFileCherry(file)
#         master = master.merge(log)
