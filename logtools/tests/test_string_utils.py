from unittest import TestCase
from logtools.string_utils import blank_numbers_RENAME_ME, extract_between, extract_delimited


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

    def test_extract_between(self):
        self.assertEqual(extract_between("Ignore [mod=TV, lvl=ERROR] [t]", "[mod=", ","), "TV")
        self.assertEqual(extract_between("Ignore [mod=TV, lvl=ERROR] [t]", ", lvl=", "]"), "ERROR")
        self.assertEqual(extract_between("Ignore [mod=TV, lvl=ERROR] [t]", "[mod=", "-"), None)
        self.assertEqual(extract_between("Ignore [mod=TV, lvl=ERROR] [t]", "[", "]"), "mod=TV, lvl=ERROR")
        self.assertEqual(extract_between("Ignore [mod=TV, lvl=ERROR] [t]", "[", "]", 7), "mod=TV, lvl=ERROR")
        self.assertEqual(extract_between("Ignore [mod=TV, lvl=ERROR] [t]", "[", "]", 8), "t")

    def test_extract_delimited(self):
        self.assertEqual(extract_delimited("Hello[world]"), "world")
        self.assertEqual(extract_delimited("Hello[[world]]"), "[world]")
        self.assertEqual(extract_delimited("Hello[[world]"), None)
        self.assertEqual(extract_delimited("Hello[world]]"), "world")
