from unittest import TestCase
from string_utils import *


class Test(TestCase):

    def test_find_at(self):
        self.assertEqual(find_at("Hello", "ll", 0), -1)
        self.assertEqual(find_at("Hello", "ll", 1), -1)
        self.assertEqual(find_at("Hello", "ll", 2), 2)
        self.assertEqual(find_at("Hello", "ll", 0, 1), -1)
        self.assertEqual(find_at("Hello", "ll", 0, 2), 2)
        self.assertEqual(find_at("Hello", "ll", 3, 3), -1)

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

    def test_map_matching_delimiters(self):
        self.assertEqual(map_matching_delimiters("Hello[world]", '[', ']'), {5: 11})
        self.assertEqual(map_matching_delimiters("Hello[[world]]", '[', ']'), {6: 12, 5: 13})
        # self.assertRaises(IndexError, map_matching_delimiters("Hello[[world]", '[', ']'), {5: None})

        with self.assertRaises(IndexError):
            map_matching_delimiters("Hello[[world]", '[', ']')
        with self.assertRaises(IndexError):
            map_matching_delimiters("Hello[world]]", '[', ']')
        self.assertEqual(map_matching_delimiters("Hello abc[de[][][]f]ghi", '[', ']'), {9: 19, 12: 13, 14: 15, 16: 17})

    def test_first_matched_delimiters(self):
        self.assertEqual(first_matched_delimiters("Hello[world]", '[', ']'), [5, 11])
        self.assertEqual(first_matched_delimiters("Hello[w[o]rld]", '[', ']'), [5, 13])

    def test_find_return_after(self):
        source = '2024 Feb 21 17:18:09.796421 WPEFramework[9569]:  [9572] INFO [JsonRpcInterface.h:86] sendRequest: Sending json-rpc request: {"jsonrpc":"2.0","id":11,"method":"setProperty","params":{"property":"networkedStandbyMode","value":true}}'
        json = '{"jsonrpc":"2.0","id":11,"method":"setProperty","params":{"property":"networkedStandbyMode","value":true}}'
        self.assertEqual(json, find_after_text(source, "Sending json-rpc request: ", 90, 20))

    def test_find_nearest_split(self):
        self.assertEqual(find_nearest_split("Hello[world]", '*'), (-1, None))
        self.assertEqual(find_nearest_split("Hello[world] again", '['), (5, "["))
        self.assertEqual(find_nearest_split("Hello[world] again", [']', '[']), (5, "["))
        self.assertEqual(find_nearest_split("Hello[world] again", [']', '[', "ll"]), (2, "ll"))

    def test_find_after_text(self):
        self.assertEqual(find_after_text("hello world", "hello", 0), " world")
        self.assertEqual(find_after_text("hello world", "hello", 1), None)
        self.assertEqual(find_after_text("hello world", "llo", 0, distance=0), None)
        self.assertEqual(find_after_text("hello world", "llo", 0, distance=2), " world")

    def test_extract_after_text(self):
        self.assertEqual(extract_after_text("hello world", "hello", 0), " world")
        self.assertEqual(extract_after_text("hello world", "hello", 1), None)
        self.assertEqual(extract_after_text("hello world", "hello"), " world")
        self.assertEqual(extract_after_text("hello world", "llo", 0, distance=0), None)
        self.assertEqual(extract_after_text("hello world", "llo", 0, distance=2), " world")
        self.assertEqual(extract_after_text("hello world", "llo", 2, distance=0), " world")

    def test_to_int(self):
        self.assertEqual(to_int("1234"), 1234)
        self.assertEqual(to_int("1234.5"), None)
        self.assertEqual(to_int("abc"), None)
        self.assertEqual(to_int(None), None)

    def test_to_float(self):
        self.assertEqual(to_float("1234"), 1234)
        self.assertEqual(to_float("1234.5"), 1234.5)
        self.assertEqual(to_float("abc", -1.0), -1.0)
        self.assertEqual(to_float(None), None)

    def test_split_string_ignore_brackets_splits_correctly(self):
        self.assertEqual(split_string_ignore_brackets("a,b[c,d],e", ","), ["a", "b[c,d]", "e"])
        self.assertEqual(split_string_ignore_brackets("a,b[c,[gh]d],e", ","), ["a", "b[c,[gh]d]", "e"])
        # Can't deal with quotes - not supposed to.
        # self.assertEqual(split_string_ignore_brackets('a,b"c,[g,h]d",e', ","), ["a", 'b"c,[g,h]d"', "e"])

    def test_split_string_ignore_nested_terms_splits_correctly(self):
        self.assertEqual(split_string_ignore_nested_terms("a,b[c,d],e", ","), ["a", "b[c,d]", "e"])
        self.assertEqual(split_string_ignore_nested_terms("a,b[c,[gh]d],e", ","), ["a", "b[c,[gh]d]", "e"])
        self.assertEqual(split_string_ignore_nested_terms('a,b"c,[gh]d",e', ","), ["a", 'b"c,[gh]d"', "e"])
        self.assertEqual(split_string_ignore_nested_terms('a,b"c,[gh]d,e', ","), ["a", 'b"c,[gh]d,e'])

        self.assertEqual(split_string_ignore_nested_terms(
            '-d /Users/rwn08/dev/robot_dev_qa/Tests/robot_auto_templates -v WORKBENCH_PATH:/Users/rwn08/dev/python_logtools/src -v HOST:10.54.229.73 -t "Platform Auto-Framing - Zooming"',
            " ", skip_empty=True),
            ["-d", '/Users/rwn08/dev/robot_dev_qa/Tests/robot_auto_templates', '-v',
             'WORKBENCH_PATH:/Users/rwn08/dev/python_logtools/src', '-v', 'HOST:10.54.229.73', '-t',
             '"Platform Auto-Framing - Zooming"'])

    def test_replace_ignore_nested_terms(self):
        self.assertEqual(replace_ignore_nested_terms("a,b[c,d],e", ",", "X"), "aXb[c,d]Xe")

    def test_split_string_on_any(self):
        self.assertEqual(split_string_on_any(None, [",", ";"]), [])
        self.assertEqual(split_string_on_any("", [",", ";"]), [""])
        self.assertEqual(split_string_on_any("case:123", ["=", ":"]), ["case", "123"])
        self.assertEqual(split_string_on_any("case=1234", ["=", ";"]), ["case", "1234"])
        self.assertEqual(split_string_on_any("case-12345", [",", ";"]), ["case-12345"])

    def test_is_whitespace_only(self):
        self.assertTrue(is_whitespace_only("   "))
        self.assertTrue(is_whitespace_only("\t\n"))
        self.assertFalse(is_whitespace_only("Hello"))
        self.assertFalse(is_whitespace_only("  Hello  "))
        self.assertFalse(is_whitespace_only("1234"))
        self.assertFalse(is_whitespace_only("0x00FF"))
        self.assertFalse(is_whitespace_only("30000f"))

    def test_is_indented_text_or_blank(self):
        self.assertTrue(is_indented_text_or_is_blank("  Hello"))
        self.assertTrue(is_indented_text_or_is_blank("\tHello"))
        self.assertTrue(is_indented_text_or_is_blank("  \tHello"))
        self.assertFalse(is_indented_text_or_is_blank("Hello"))
        self.assertFalse(is_indented_text_or_is_blank("Hello\t"))
        self.assertFalse(is_indented_text_or_is_blank("Hello world\n"))
        self.assertTrue(is_indented_text_or_is_blank("  "))
        self.assertTrue(is_indented_text_or_is_blank("\t"))
        self.assertTrue(is_indented_text_or_is_blank(""))
        self.assertTrue(is_indented_text_or_is_blank("  \t"))
        self.assertTrue(is_indented_text_or_is_blank("  \t\n"))
        self.assertTrue(is_indented_text_or_is_blank("  \t\n\r"))

    def test_line_starts_with_printable_text(self):
        self.assertTrue(line_starts_with_printable_text("Hello world"))
        self.assertFalse(line_starts_with_printable_text("  Hello world"))
        self.assertFalse(line_starts_with_printable_text("\tHello world"))
        self.assertFalse(line_starts_with_printable_text("  \t"))
        self.assertFalse(line_starts_with_printable_text("\t\n"))
        self.assertFalse(line_starts_with_printable_text("  \t\n\r"))
        self.assertFalse(line_starts_with_printable_text(""))
        self.assertFalse(line_starts_with_printable_text("   "))
        self.assertFalse(line_starts_with_printable_text("\t\t"))

    def test_ensure_single_spacing(self):
        self.assertEqual(ensure_single_spacing("Hello  World"), "Hello World")
        self.assertEqual(ensure_single_spacing("Hello   World"), "Hello World")
        self.assertEqual(ensure_single_spacing("Hello\nWorld"), "Hello World")
        self.assertEqual(ensure_single_spacing("Hello\tWorld"), "Hello World")
        self.assertEqual(ensure_single_spacing("  Hello  World  "), "Hello World")
        self.assertEqual(ensure_single_spacing("  Hello\tWorld  "), "Hello World")
        self.assertEqual(ensure_single_spacing(""), "")
        self.assertEqual(ensure_single_spacing(None), None)
