from unittest import TestCase
from string_utils import blank_numbers_RENAME_ME, extract_between, extract_delimited, find_any, rfind_any, \
    find_after_text, find_at, find_nearest_split, extract_after_text, split_string_ignore_brackets, \
    split_string_ignore_nested_terms, replace_ignore_nested_terms, map_matching_delimiters, first_matched_delimiters, \
    to_int, split_string_on_any, to_float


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

    def test_replace_ignore_nested_terms(self):
        self.assertEqual(replace_ignore_nested_terms("a,b[c,d],e", ",", "X"), "aXb[c,d]Xe")

    def test_split_string_on_any(self):
        self.assertEqual(split_string_on_any(None, [",", ";"]), [])
        self.assertEqual(split_string_on_any("", [",", ";"]), [""])
        self.assertEqual(split_string_on_any("case:123", ["=", ":"]), ["case", "123"])
        self.assertEqual(split_string_on_any("case=1234", ["=", ";"]), ["case", "1234"])
        self.assertEqual(split_string_on_any("case-12345", [",", ";"]), ["case-12345"])
