import tkinter
import unittest
from unittest import TestCase

from color_utils import luminance_from_rgb8, is_color_dark, color_string_to_rgb8, hex_to_rgba_tuple


class TestColorUtils(TestCase):
    def test_luminance_from_rgb8(self):
        white = luminance_from_rgb8(255, 255, 255)
        black = luminance_from_rgb8(0, 0, 0)
        red = luminance_from_rgb8(255, 0, 0)
        self.assertEqual(white, 255)
        self.assertEqual(black, 0)
        self.assertAlmostEqual(red, 139.44, 2)

    def test_is_color_dark(self):
        white_dark = is_color_dark(255, 255, 255)
        black_dark = is_color_dark(0, 0, 0)
        red_dark = is_color_dark(255, 0, 0)
        self.assertEqual(white_dark, False)
        self.assertEqual(black_dark, True)
        self.assertEqual(red_dark, False)

    def test_color_string_to_rgb8(self):
        root = tkinter.Tk()
        self.assertEqual(color_string_to_rgb8(root, "#ff0000"), (255, 0, 0, True))
        self.assertEqual(color_string_to_rgb8(root, "#f00"), (255, 0, 0, True))
        self.assertEqual(color_string_to_rgb8(root, "#ff0000"), (255, 0, 0, True))
        self.assertEqual(color_string_to_rgb8(root, "yellow"), (255, 255, 0, True))
        r, g, b, success = color_string_to_rgb8(root, "systemWindowBackgroundColor")
        self.assertTrue(success)
        self.assertEqual(color_string_to_rgb8(root, "non-color"), (0, 0, 0, False))

    def test_hex_to_rgba_tuple(self):
        self.assertEqual(hex_to_rgba_tuple("#ff0000"), (255, 0, 0, 255))
        self.assertEqual(hex_to_rgba_tuple("#f00"), (255, 0, 0, 255))
        self.assertEqual(hex_to_rgba_tuple("#fff0"), (255, 255, 255, 0))


if __name__ == '__main__':
    unittest.main()
