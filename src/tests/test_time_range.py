import datetime
from unittest import TestCase
from datetime import timedelta
from scripts.dict_utils import filter_dict, filter_dict_exclude
from time_range import parse_duration, encode_duration


class Test(TestCase):

    def test_parse_duration(self):

        self.assertEqual(parse_duration("1s"), timedelta(seconds=1))
        self.assertEqual(parse_duration("1.2s"), timedelta(seconds=1.2))
        self.assertEqual(parse_duration("1m 1s"), timedelta(seconds=61))
        self.assertEqual(parse_duration("800ms"), timedelta(seconds=0.8))
        self.assertEqual(parse_duration("1m 1s 5ms"), timedelta(minutes=1, seconds=1, milliseconds=5))
        self.assertEqual(parse_duration("1m1s5ms"), timedelta(minutes=1, seconds=1, milliseconds=5))
        self.assertEqual(parse_duration("1m1s50us"), timedelta(minutes=1, seconds=1, microseconds=50))

        self.assertEqual(parse_duration("00:01:02"), timedelta(minutes=1, seconds=2))
        self.assertEqual(parse_duration("00:01:02.3"), timedelta(minutes=1, seconds=2, milliseconds=300))
        self.assertEqual(parse_duration("01:02.3"), timedelta(minutes=1, seconds=2, milliseconds=300))
        self.assertEqual(parse_duration("5:01:02.3"), timedelta(hours=5, minutes=1, seconds=2, milliseconds=300))

    def test_encode_duration(self):

        self.assertEqual(encode_duration(timedelta(seconds=1)), "1s")
        self.assertEqual(encode_duration(timedelta(seconds=1.2)), "1.2s")
        self.assertEqual(encode_duration(timedelta(minutes=1, seconds=1)), "1m 1s")
        self.assertEqual(encode_duration(timedelta(seconds=2, milliseconds=800)), "2.8s")
        self.assertEqual(encode_duration(timedelta(seconds=2, microseconds=123)), "2.000123s")
        self.assertEqual(encode_duration(timedelta(milliseconds=800)), "800ms")
        self.assertEqual(encode_duration(timedelta(microseconds=3000)), "3ms")
        self.assertEqual(encode_duration(timedelta(microseconds=3012)), "3012us")
        self.assertEqual(encode_duration(timedelta(microseconds=890000)), "890ms")
        self.assertEqual(encode_duration(timedelta(minutes=1, seconds=1, milliseconds=5)), "1m 1.005s")
        self.assertEqual(encode_duration(timedelta(seconds=1.5)), "1.5s")

