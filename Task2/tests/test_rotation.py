import os
import sys
import unittest

_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from Task2.atom import rotate_ellipse_points


class RotationTestCase(unittest.TestCase):
    def test_zero_rotation(self):
        points = [(1, 2), (-3, 4)]
        self.assertEqual(rotate_ellipse_points(points, 0, (5, 8)), [(1, 2), (-3, 4)])

    def test_60_degree_around_arbitrary_centre(self):
        transformed = rotate_ellipse_points([(5, 9)], 60, (5, 8))
        self.assertEqual(transformed, [(4, 9)])

    def test_120_degree_around_arbitrary_centre(self):
        transformed = rotate_ellipse_points([(5, 9)], 120, (5, 8))
        self.assertEqual(transformed, [(4, 8)])

    def test_centre_is_preserved(self):
        centre = (20, -10)
        for angle in (0, 60, 120):
            rotated = rotate_ellipse_points([centre], angle, centre)
            self.assertEqual(rotated, [centre])


if __name__ == "__main__":
    unittest.main()
