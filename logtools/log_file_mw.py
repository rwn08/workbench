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

    def create_entry(self, line, full_parse):
        """
        Create an item of the correct child type
        """
        return LogEntryMw(line, self, full_parse)
