from unittest import TestCase

from ui.object_grid import create_modify_tags


class TestObjectGrid(TestCase):
    def test_create_modify_tags(self):
        orig_tags = ["hello"]

        self.assertEqual(create_modify_tags(orig_tags, ["world"]), ("hello", "world"))
        self.assertEqual(create_modify_tags(orig_tags, ["-hello"]), ())
        self.assertEqual(create_modify_tags(orig_tags, ["-world"]), ("hello",))
        self.assertEqual(create_modify_tags(orig_tags, ["hello", "-hi", "world", "again"]), ("hello", "world", "again"))
        self.assertEqual(create_modify_tags(orig_tags, ["-hello", "hi", "world", "-again"]), ("hi", "world"))
        self.assertEqual(create_modify_tags([], ["-hello", "hi", "world", "-again"]), ("hi", "world"))
        self.assertEqual(create_modify_tags(orig_tags, []), ("hello",))
        self.assertEqual(create_modify_tags(orig_tags, None), ("hello",))
        self.assertEqual(create_modify_tags([], []), ())
        self.assertEqual(create_modify_tags(None, None), None)
        self.assertEqual(create_modify_tags(orig_tags, "-hello"), ())
        self.assertEqual(create_modify_tags(orig_tags, "world"), ("hello", "world"))
