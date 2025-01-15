#!/usr/bin/python
#  Richard Wakelin

"""
Script output log file
In order to leverage the merge and re-serialise features of logs, we treat script output as just another log.
"""

from log_file import LogFile, LogType
from log_entry_script import LogEntryScript


class LogFileScript(LogFile):
    """
    Script log file
    """
    item_class = LogEntryScript

    @staticmethod
    def signature_files():
        print("LogFileScript signature_files")
        return ['workbench_script.log']

    def __init__(self, file_path=None, full_parse=True):
        """
        init
        @param file_path: None=Use default, ""=Don't parse, other =
        """
        if file_path is None:
            # file_path will be a fully qualified path (inc folder), but we may not know it at creation time.
            file_path = "workbench_script.log"

        super(LogFileScript, self).__init__(file_path, LogType.script, full_parse)

    def create_entry(self, line, full_parse):
        return LogEntryScript(line, self, full_parse)


if __name__ == "__main__":
    print("Script logs run as __main__")
