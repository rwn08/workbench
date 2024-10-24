from unittest import TestCase

from process_utils import process_command_neo, Result


class TestProcessUtilsResult(TestCase):
    def test_result_empty_text(self):
        result = Result()
        result.lines = None
        self.assertEqual(result.get_text(), "")


class TestProcessUtils(TestCase):
    def test_process_command_neo_root(self):
        result = process_command_neo(["ls", "/"])
        self.assertEqual(result.is_success(), True)

    def test_process_command_neo_rubbish(self):
        result = process_command_neo(["ls", "/rubbish"])
        self.assertEqual(result.is_success(), False)
