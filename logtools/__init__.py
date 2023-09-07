#!/usr/bin/python

#  Sky Logtools 2020.
#
#  Richard Wakelin

"""
Central module includes - REVIEW
"""
import inspect
import sys

from logtools.string_utils import *
from logtools.json_utils import *
from logtools.file_utils import *
from logtools.log_file import *

from logtools.log_file_pa import *
from logtools.log_file_mw import *
from logtools.log_file_cherry import *
from logtools.log_file_llama import *
from logtools.run_reports import *
from logtools.log_list import *
from logtools.llama_device import *
# from logtools.json_utils import *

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
