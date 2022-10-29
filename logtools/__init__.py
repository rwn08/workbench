#!/usr/bin/python

#  Sky Logtools 2020.
#
#  Richard Wakelin

"""
Central module includes - REVIEW
"""
from logtools.log_file import *

from logtools.log_file_pa import *
from logtools.log_file_mw import *
from logtools.log_file_cherry import *
from logtools.log_file_llama import *
from logtools.run_reports import *
from logtools.log_list import *

log_mw = None
log_pa = None
log_master = None


def load_q_logs():
    """
    When used interactively, loads the standard logs into the global variables.
    """
    global log_pa, log_mw, log_master

    log_pa = LogFilePa()
    log_mw = LogFileMw(full_parse=True)
    log_master = log_mw.merge(log_pa)


print("Welcome to Sky log tools")
