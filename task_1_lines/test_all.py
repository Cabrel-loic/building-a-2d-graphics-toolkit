"""Run from the project root with:
    py -3.14 task_1_lines/test_all.py
"""

import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from shared import Canvas  # noqa: E402
from bresenham import bresenham_line  # noqa: E402


class TestSharedCanvas(unittest.TestCase):
    def test_y_up_coordinate_conversion(self):
        c = Canvas(20, 20)
        self.assertEqual(c.convert_coordinates(3, 0), (3, 19))
        self.assertEqual(c.convert_coordinates(3, 19), (3, 0))

    def test_set_and_get_pixel(self):
        c = Canvas(20, 20)
        red = (255, 0, 0)
        self.assertTrue(c.set_pixel(4, 5, red))
        self.assertEqual(c.get_pixel(4, 5), red)

    def test_out_of_bounds_pixel(self):
        c = Canvas(10, 10)
        self.assertFalse(c.set_pixel(100, 100, (0, 0, 0)))
        self.assertIsNone(c.get_pixel(100, 100))


class TestBresenham(unittest.TestCase):
    def setUp(self):
        self.canvas = Canvas(100, 100, origin_x=50, origin_y=50)

    def test_lecturer_exact_test_case(self):
        points = bresenham_line(self.canvas, 5, 5, 17, 12)
        expected = [
            (5, 5), (6, 6), (7, 6), (8, 7), (9, 7),
            (10, 8), (11, 9), (12, 9), (13, 10),
            (14, 10), (15, 11), (16, 11), (17, 12)
        ]
        self.assertEqual(points, expected)
        self.assertEqual(len(points), 13)

    def test_all_eight_octants(self):
        start = (50, 50)
        endpoints = [
            (70, 60),  # right/up shallow
            (60, 70),  # right/up steep
            (40, 70),  # left/up steep
            (30, 60),  # left/up shallow
            (30, 40),  # left/down shallow
            (40, 30),  # left/down steep
            (60, 30),  # right/down steep
            (70, 40),  # right/down shallow
        ]
        for end in endpoints:
            with self.subTest(end=end):
                pts = bresenham_line(self.canvas, *start, *end)
                self.assertEqual(pts[0], start)
                self.assertEqual(pts[-1], end)
                self.assertEqual(len(pts), max(abs(end[0]-50), abs(end[1]-50)) + 1)

    def test_horizontal_vertical_and_reverse(self):
        self.assertEqual(
            bresenham_line(self.canvas, 2, 3, 7, 3),
            [(2, 3), (3, 3), (4, 3), (5, 3), (6, 3), (7, 3)]
        )
        self.assertEqual(
            bresenham_line(self.canvas, 4, 2, 4, 6),
            [(4, 2), (4, 3), (4, 4), (4, 5), (4, 6)]
        )
        reverse = bresenham_line(self.canvas, 7, 3, 2, 3)
        self.assertEqual(reverse, [(7, 3), (6, 3), (5, 3), (4, 3), (3, 3), (2, 3)])

    def test_single_point(self):
        self.assertEqual(
            bresenham_line(self.canvas, 8, 8, 8, 8),
            [(8, 8)]
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
