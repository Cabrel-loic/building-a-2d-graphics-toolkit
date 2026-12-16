"""Run from the project root with: py -3.14 task_2_ellipses/test_midpoint_ellipse.py"""

import io
import math
import unittest
from contextlib import redirect_stdout

from midpoint_ellipse import Canvas, midpoint_circle, midpoint_ellipse


def first_quadrant(points, xc=0, yc=0):
    """Keep plotted pixels in the first quadrant, in drawing order."""
    return [(x, y) for x, y in points if x >= xc and y >= yc]


class TestMidpointEllipse(unittest.TestCase):
    def setUp(self):
        self.canvas = Canvas(100, 100, origin_x=50, origin_y=50)

    def test_lecturer_test_case_exact_points(self):
        points = midpoint_ellipse(self.canvas, 0, 0, 8, 6)
        expected = [
            (0, 6), (1, 6), (2, 6), (3, 6), (4, 5), (5, 5),
            (6, 4), (7, 3), (8, 2), (8, 1), (8, 0),
        ]
        self.assertEqual(first_quadrant(points), expected)

    def test_lecturer_test_case_decision_parameters(self):
        output = io.StringIO()
        with redirect_stdout(output):
            midpoint_ellipse(self.canvas, 0, 0, 8, 6, verbose=True)

        text = output.getvalue()
        self.assertIn("p1 = -332", text)
        self.assertIn("Region 1", text)
        self.assertIn("Region 2", text)
        self.assertIn("p2 = -23", text)
        self.assertIn("(7, 3), p1 = 400", text)

    def test_four_way_symmetry(self):
        points = midpoint_ellipse(self.canvas, 15, -10, 8, 6)
        point_set = set(points)
        black = (0, 0, 0)

        for x, y in points:
            for sx, sy in (
                (x, y), (30 - x, y), (x, -20 - y), (30 - x, -20 - y)
            ):
                self.assertIn((sx, sy), point_set)
                self.assertEqual(self.canvas.get_pixel(sx, sy), black)

    def test_centre_and_extent(self):
        points = set(midpoint_ellipse(self.canvas, 10, 20, 8, 6))
        self.assertIn((10, 26), points)  # top
        self.assertIn((10, 14), points)  # bottom
        self.assertIn((18, 20), points)  # right
        self.assertIn((2, 20), points)   # left


class TestMidpointCircle(unittest.TestCase):
    def test_circle_is_ellipse_with_equal_radii(self):
        ellipse_canvas = Canvas(100, 100, origin_x=50, origin_y=50)
        circle_canvas = Canvas(100, 100, origin_x=50, origin_y=50)

        ellipse_points = midpoint_ellipse(ellipse_canvas, 0, 0, 25, 25)
        circle_points = midpoint_circle(circle_canvas, 0, 0, 25)

        self.assertEqual(circle_points, ellipse_points)

    def test_circle_has_correct_shape_and_extent(self):
        radius = 25
        canvas = Canvas(120, 120, origin_x=60, origin_y=60)
        points = midpoint_circle(canvas, 0, 0, radius)

        point_set = set(points)
        for cardinal in (
            (radius, 0), (-radius, 0), (0, radius), (0, -radius)
        ):
            self.assertIn(cardinal, point_set)

        # Every plotted pixel lies on the ideal circle within half a pixel.
        for x, y in points:
            distance = math.hypot(x, y)
            self.assertLessEqual(abs(distance - radius), 0.5)

        # Every pixel exists on the canvas and in all four quadrants.
        for x, y in points:
            self.assertEqual(canvas.get_pixel(x, y), (0, 0, 0))
            for sx, sy in ((x, y), (-x, y), (x, -y), (-x, -y)):
                self.assertIn((sx, sy), point_set)

    def test_flat_ellipse_closes_on_x_axis(self):
        canvas = Canvas(400, 100, origin_x=200, origin_y=50)
        points = set(midpoint_ellipse(canvas, 0, 0, 100, 1))
        self.assertIn((100, 0), points)
        self.assertIn((-100, 0), points)
        self.assertIn((0, 1), points)
        self.assertIn((0, -1), points)

    def test_invalid_input(self):
        canvas = Canvas(100, 100, origin_x=50, origin_y=50)
        with self.assertRaises(ValueError):
            midpoint_ellipse(canvas, 0, 0, 0, 5)
        with self.assertRaises(TypeError):
            midpoint_ellipse(canvas, 0, 0, 8.0, 6)


if __name__ == "__main__":
    unittest.main(verbosity=2)
