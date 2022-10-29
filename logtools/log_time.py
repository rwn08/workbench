#!/usr/bin/python

#  Sky Logtools 2020.
#
#  Richard Wakelin

"""
Utility functions for times
"""
import datetime


def convert_ms_time(time_ms_txt):
    """
    Convert a ms time to a UTC time. None returned on failure.
    """
    result = None

    if time_ms_txt:
        try:
            # Sanity check on first and last digits
            if time_ms_txt[0].isdigit() and time_ms_txt[-1].isdigit():
                time_ms = int(time_ms_txt)  # 1000
                # print("ms: ", time_ms)

                result = datetime.datetime.utcfromtimestamp(time_ms // 1000).replace(
                    microsecond=time_ms % 1000 * 1000)
                # print("Datetime: ", result)
        except BaseException as err:
            print(err)

    return result


def short_month_to_int(month):
    """
    "Jan" == 1 etc
    https://stackoverflow.com/a/33300146
    Raises ValueError on failure
    """
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    return months.index(month) + 1
