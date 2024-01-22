from unittest import TestCase
from string_utils import blank_numbers_RENAME_ME, extract_between, extract_delimited, find_any, rfind_any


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

    def test_find_any(self):
        self.assertEqual(find_any("Hello[world]", '*'), -1)
        self.assertEqual(find_any("Hello[world]", '['), 5)
        self.assertEqual(find_any("Hello[world]", 'l[]'), 2)
        self.assertEqual(find_any("Hello:world", ':=#-'), 5)
        self.assertEqual(find_any("Hello-world:again", ':=#-'), 5)

    def test_rfind_any(self):
        self.assertEqual(rfind_any("Hello[world]", '*'), -1)
        self.assertEqual(rfind_any("Hello[world]", '['), 5)
        self.assertEqual(rfind_any("Hello[world]", 'l'), 9)
        self.assertEqual(rfind_any("Hello[world]", 'l[]'), 11)
        self.assertEqual(rfind_any("Hello:world", ':=#-'), 5)
        self.assertEqual(rfind_any("Hello-world:again", ':=#-'), 11)
