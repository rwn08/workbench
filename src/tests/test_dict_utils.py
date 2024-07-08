from unittest import TestCase

from scripts.dict_utils import filter_dict, filter_dict_exclude


class Test(TestCase):

    def test_filter_dict(self):
        test_dict = {"class": "ScriptKey", "key_name": "SELECT", "wait_ms": 3000, "junk": "filter me"}
        test_result = {"key_name": "SELECT", "wait_ms": 3000}

        self.assertEqual(filter_dict(test_dict, ["key_name", "wait_ms"]), test_result)

    def test_filter_dict_exclude(self):
        test_dict = {"class": "ScriptKey", "key_name": "SELECT", "wait_ms": 3000, "junk": "filter me"}
        test_result = {"key_name": "SELECT", "wait_ms": 3000}

        self.assertEqual(filter_dict_exclude(test_dict, ["class", "junk"]), test_result)
