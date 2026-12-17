import os
import sys
import unittest

_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from Task2.ellipse import calculate_midpoint_ellipse


class CircleTestCase(unittest.TestCase):
    def assert_symmetric(self, points, cx, cy):
        point_set = set(points)
        for x, y in points:
            self.assertIn((2 * cx - x, y), point_set)
            self.assertIn((x, 2 * cy - y), point_set)
            dx = x - cx
            dy = y - cy
            self.assertLessEqual(dx * dx + dy * dy, 999999)

    def test_radii_10_and_20(self):
        for radius in (10, 20):
            points = calculate_midpoint_ellipse(0, 0, radius, radius)
            self.assert_symmetric(points, 0, 0)
            for x, y in points:
                distance = x * x + y * y
                self.assertTrue(
                    (radius - 1) ** 2 <= distance <= (radius + 1) ** 2
                    or (x == 0 and abs(y) <= radius)
                    or (y == 0 and abs(x) <= radius)
                )

    def test_non_origin_center(self):
        points = calculate_midpoint_ellipse(5, 8, 15, 15)
        self.assertIn((20, 8), points)
        self.assertIn((-10, 8), points)
        self.assertIn((5, 23), points)
        self.assertIn((5, -7), points)
        self.assert_symmetric(points, 5, 8)

    def test_diagonal_symmetry_origin(self):
        points = set(calculate_midpoint_ellipse(0, 0, 10, 10))
        for x, y in points:
            self.assertIn((y, x), points)
            self.assertIn((-y, x), points)


if __name__ == "__main__":
    unittest.main()
