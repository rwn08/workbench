from unittest import TestCase

from ui.jira_table_editor import valid_2d_index, get_2d_index


class Test(TestCase):
    array_2d = [[0, 1, 2], [3, 4, 5]]

    def test_valid_2d_index(self):
        self.assertEqual(True, valid_2d_index(self.array_2d, 0, 0))
        self.assertEqual(True, valid_2d_index(self.array_2d, 2, 0))
        self.assertEqual(False, valid_2d_index(self.array_2d, 3, 0))
        self.assertEqual(True, valid_2d_index(self.array_2d, 0, 1))
        self.assertEqual(False, valid_2d_index(self.array_2d, 0, 2))

    def test_get_2d_index(self):
        self.assertEqual(0, get_2d_index(self.array_2d, 0, 0))
        self.assertEqual(2, get_2d_index(self.array_2d, 2, 0))
        self.assertEqual(None, get_2d_index(self.array_2d, 3, 0))
        self.assertEqual(3, get_2d_index(self.array_2d, 0, 1))
        self.assertEqual(None, get_2d_index(self.array_2d, 0, 2))
