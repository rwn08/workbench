from unittest import TestCase
from string_utils import blank_numbers_RENAME_ME


class Test(TestCase):
    def test_blank_numbers_rename_me(self):
        self.assertEqual(blank_numbers_RENAME_ME("Hello"), "Hello")
        self.assertEqual(blank_numbers_RENAME_ME("Hello 1234"), "Hello ####")
        self.assertEqual(blank_numbers_RENAME_ME("Hello 1234"), "Hello ####")
        self.assertEqual(blank_numbers_RENAME_ME("Hello 0x00FF"), "Hello #x####")
        self.assertEqual(blank_numbers_RENAME_ME("Hello 30000f"), "Hello #####f")
        self.assertEqual(blank_numbers_RENAME_ME("Hello 1234", force_single=True), "Hello #")
        self.assertEqual(blank_numbers_RENAME_ME("Hello 0x00FF", force_single=True), "Hello #x#")
        self.assertEqual(blank_numbers_RENAME_ME("Hello 30000f", force_single=True), "Hello #f")
