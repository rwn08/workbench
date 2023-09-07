#!/usr/bin/python

#  Sky Logtools 2022.
#
#  Richard Wakelin

"""
Sky Llama Middleware log file
"""
import datetime
import json
from pprint import pprint

from logtools import LogFile, LogType
from logtools.file_utils import create_file_path_list
from logtools.log_entry_llama import LogEntryLlama


class LogFileLlama(LogFile):
    """
    Llama log file

    NOTE: Get a class by name:
    klass = globals()["class_name"]
    instance = klass()
    """
    # The class of child log entry) items - needed as a factory.
    item_class = LogEntryLlama

    @staticmethod
    def signature_files():
        print("LogFileLlama signature_files")
        return ['sky-messages.log', 'wpeframework.log']

    def __init__(self, file_path=None, full_parse=True):
        """
        init
        """
        if file_path is None:
            file_path = "sky-messages.log"

        super(LogFileLlama, self).__init__(file_path, LogType.llama, full_parse)

    def create_entry(self, line, full_parse):
        return LogEntryLlama(line, self, full_parse)


if __name__ == "__main__":
    print("Llama logs run as __main__")

#
# def combine_logs():
#     """
#     TODO: DEPRECATE - see implementation in LogFile
#     """
#
#     files = create_file_list(".", exclusion_list=['combined.log', '.html', '.wav', 'skyversion.txt', 'version.txt', 'rdk_shell.log'])
#
#     pprint(f"Files: {files}")
#
#     # Dummy filename
#     master = LogFile("dummy")
#
#     for file in files:
#         log = LogFileLlama(file)
#         master = master.merge(log)
#
#     return master
#
