#!/usr/bin/python

#  Sky Logtools 2020.
#
#  Richard Wakelin

"""
Central module includes - REVIEW
"""
import inspect
import sys

from string_utils import *
from json_utils import *
from file_utils import *
from log_file import *
from log_entry import *

# from log_file_pa import LogFilePa
# from log_file_mw import *
from log_file_cherry import *
from log_file_llama import *
from run_reports import *
from log_list import *
from llama_device import *
# from json_utils import *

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


def hint():
    print_classes()


def print_classes():
    for name, obj in inspect.getmembers(sys.modules[__name__]):
        clz = type(obj)
        if inspect.isclass(obj):
            # print(obj)
            # print("clz: " + str(clz))
            if str(clz) == "<class 'enum.EnumMeta'>":
                print("Enum: " + name)
            else:
                print(name)

            # print("")


print("Welcome to Sky log tools")
