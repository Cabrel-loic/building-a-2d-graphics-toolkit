import os
import sys
import unittest

_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from Task1.shared_canvas import Canvas
from Task2.ellipse import calculate_midpoint_ellipse, midpoint_ellipse


class EllipseTestCase(unittest.TestCase):
    def test_lecturer_initial_and_regions(self):
        result = calculate_midpoint_ellipse(0, 0, 8, 6)
        self.assertEqual(result.initial_p1, -332)
        self.assertEqual(result.initial_point, (0, 6))
        self.assertEqual(
            result.region1,
            [(1, 6), (2, 6), (3, 6), (4, 5),
             (5, 5), (6, 4), (7, 3)],
        )
        self.assertEqual(result.region2, [(8, 2), (8, 1), (8, 0)])

    def test_four_way_symmetry(self):
        complete = calculate_midpoint_ellipse(0, 0, 8, 6)
        for x, y in ((1, 6), (4, 5), (8, 2), (8, 0)):
            for point in ((x, y), (-x, y), (x, -y), (-x, -y)):
                self.assertIn(point, complete)

    def test_different_centres_and_radii(self):
        result = calculate_midpoint_ellipse(10, -7, 15, 9)
        self.assertIn((25, -4), result)
        self.assertIn((-5, -4), result)
        self.assertIn((10, -16), result)

    def test_midpoint_ellipse_plots_through_canvas(self):
        canvas = Canvas(101, 101, origin_x=50, origin_y=50)
        result = midpoint_ellipse(canvas, 0, 0, 8, 6, (25, 50, 75))
        for x, y in result:
            self.assertEqual(canvas.get_pixel(x, y), (25, 50, 75))

    def test_invalid_radii_and_coordinates(self):
        for rx in (0, -1):
            with self.assertRaises(ValueError):
                calculate_midpoint_ellipse(0, 0, rx, 6)
        for value in (True, 2.5, "8"):
            with self.assertRaises((TypeError, ValueError)):
                calculate_midpoint_ellipse(0, 0, value, 6)


if __name__ == "__main__":
    unittest.main()
