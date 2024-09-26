#!/usr/bin/python

#  Sky Logtools 2020.
#
#  Richard Wakelin

"""
Utility functions for datetime
"""
import datetime


def datetime_to_file_friendly(dt: datetime):
    """
    Convert a datetime to a filename friendly format.
        str(dt) = 2024-09-20 10:56:59.845448+00:00
    Where spaces and colons are problematic. Output is:
        2024-09-20_10-56-59
    """
    result = str(dt).replace(':', '-').replace(' ', '_').split('.', 2)[0]
    return result


