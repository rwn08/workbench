#  Sky Logtools 2023.
#
#  Richard Wakelin

"""
A time range (start and end time).
"""
from datetime import datetime, timedelta
import re


class TimeRange:
    """

    interval = datetime.timedelta(seconds=5)
    dr_evil = lt.TimeRange(dt_evil, interval)
    """

    def __init__(self, dt: datetime, delta: timedelta = None, end_time: datetime = None):
        self.dt1 = dt
        self.dt2 = end_time
        if delta is not None:
            self.dt2 = dt + delta

    def in_range(self, dt: datetime) -> bool:
        """
        Outside range ONLY when before d1 or after d2
        """
        if self.dt1 is not None and self.dt1 > dt:
            return False
        if self.dt2 is not None and self.dt2 < dt:
            return False
        return True

    def duration(self) -> timedelta | None:
        """
        The difference between t2 and t1. Does NO ordering checks.
        """
        if self.dt1 is None or self.dt2 is None:
            return None
        return self.dt2 - self.dt1

    def longer_than_ms(self, ms: int):
        duration = self.duration()
        return duration_longer_than_ms(duration, ms)

    def shorter_than_ms(self, ms: int):
        duration = self.duration()
        return duration_shorter_than_ms(duration, ms)


def duration_longer_than_ms(duration: timedelta | None, ms: int) -> bool | None:
    """
    Timedelta longer than ms
    @param duration: timedelta or None safe
    @param ms:
    @return: bool or None is None duration
    """
    if duration:
        return duration.total_seconds() > ms / 1000
    return None


def duration_shorter_than_ms(duration: timedelta | None, ms: int) -> bool | None:
    """
    Timedelta shorter than ms
    @param duration: timedelta or None safe
    @param ms:
    @return: bool or None is None duration
    """
    if duration:
        return duration.total_seconds() < ms / 1000
    return None


# https://stackoverflow.com/questions/4628122/how-to-construct-a-timedelta-object-from-a-simple-string
regex = re.compile(
    r'^((?P<days>[\.\d]+?)d)? *'
    r'((?P<hours>[\.\d]+?)h)? *'
    r'((?P<minutes>[\.\d]+?)m)? *'
    r'((?P<seconds>[\.\d]+?)s)? *'
    r'((?P<milliseconds>[\.\d]+?)ms)? *'
    r'((?P<microseconds>[\.\d]+?)us)?$')


def parse_duration(time_str) -> timedelta:
    """
    Parse a duration string e.g. (2h13m) into a timedelta object.

    Modified from virhilo's answer at https://stackoverflow.com/a/4628148/851699

    NOTE: Does NOT deal with -'ve durations

    :param time_str: A string identifying a duration.  (eg. 2h13m)
    :return datetime.timedelta: A datetime.timedelta object
    """
    parts = regex.match(time_str)
    assert parts is not None, "Could not parse any time information from '{}'.  Examples of valid strings: '8h', '2d8h5m20s', '2m4s'".format(
        time_str)
    time_params = {name: float(param) for name, param in parts.groupdict().items() if param}
    return timedelta(**time_params)


def test_native_time_delta_encoding():
    """
    A timedelta is:
        days
        seconds
        microseconds

    We want a short human-readable string (each is optional). Id delta is 0 -> 0s:
        d, h, m, s, ms

    @param time_delta:
    @return:
    """
    # d:m : s.us
    # 0:01:01.005000
    # 0:00:01
    print(str(timedelta(days=1)))
    print(str(timedelta(days=1, hours=2)))
    print(str(timedelta(days=1, hours=2, minutes=3)))
    print(str(timedelta(days=1, hours=2, minutes=3, seconds=4)))
    print(str(timedelta(days=1, hours=2, minutes=3, seconds=4, milliseconds=5)))
    print(str(timedelta(days=1, hours=2, minutes=3, seconds=4, milliseconds=5, microseconds=6)))
    print(str(timedelta(days=1, hours=2, minutes=3, seconds=4, microseconds=6)))
    print(str(timedelta(days=100)))
    print(str(timedelta(hours=2)))
    print(str(timedelta(hours=20)))
    print(str(timedelta(minutes=3)))
    print(str(timedelta(seconds=4)))
    print(str(timedelta(seconds=4, milliseconds=5)))
    print(str(timedelta(milliseconds=5, microseconds=6)))
    print(str(timedelta(microseconds=6)))
    a_delta = timedelta(days=1, hours=2, minutes=3, seconds=4, milliseconds=5, microseconds=6)


def encode_duration(time_delta: timedelta):
    """
    A timedelta is:
        days
        seconds
        microseconds

    We want a short human-readable string (each is optional). Id delta is 0 -> 0s:
        d, h, m, s, ms

    @param time_delta:
    @return: "1d 2h 5.5s"
    """
    result = ""

    d = time_delta.days
    s = time_delta.seconds
    us = time_delta.microseconds

    if d > 0:
        result += str(d) + "d "

    h = s // 3600
    if h > 0:
        result += str(h) + "h "
        s -= h * 3600

    m = s // 60
    if m > 0:
        result += str(m) + "m "
        s -= m * 60

    if s > 0:
        # Combine the us as a decimal component of s = 1.54s
        result += str(s)
        # us as a decimal
        if us > 0:
            # Pad to 6 dp - correct alignment for decimal of seconds, but trim trailing '0'
            us_str = f'{us:06d}'.rstrip("0")
            result += "." + us_str
        result += "s"
    else:
        if us > 0:
            # ms or us
            is_milli = (us % 1000) == 0
            if is_milli:
                result += str(us // 1000) + "ms"
            else:
                result += str(us) + "us"

    result = result.rstrip()

    return result
