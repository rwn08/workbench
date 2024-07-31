from unittest import TestCase

from oo_utils import is_builtin, has_method


class Blob:
    def blob_method(self):
        ...


class TestOOUtils(TestCase):
    def test_is_builtin(self):
        self.assertEqual(is_builtin(1), True)
        self.assertEqual(is_builtin(True), True)
        self.assertEqual(is_builtin(None), True)
        self.assertEqual(is_builtin("1"), True)
        self.assertEqual(is_builtin({1: "Hello"}), True)
        self.assertEqual(is_builtin(["Abc", ""]), True)
        self.assertEqual(is_builtin(Blob()), False)

    def test_has_method(self):
        self.assertEqual(has_method(Blob(), "blob_method"), True)
        self.assertEqual(has_method(Blob(), "no_method"), False)
