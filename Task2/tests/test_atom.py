import os
import sys
import unittest

_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from Task1.shared_canvas import Canvas
from Task2.atom import draw_atom, fill_circle


class AtomTestCase(unittest.TestCase):
    def test_fill_circle(self):
        canvas = Canvas(21, 21, origin_x=10, origin_y=10)
        filled = fill_circle(canvas, 0, 0, 3, (10, 20, 30))
        self.assertIn((0, 0), filled)
        self.assertIn((3, 0), filled)
        self.assertIn((0, -3), filled)
        self.assertNotIn((3, 3), filled)
        self.assertEqual(canvas.get_pixel(0, 0), (10, 20, 30))

    def test_draw_atom_three_orbits_and_nucleus(self):
        canvas = Canvas(300, 300, origin_x=150, origin_y=150)
        result = draw_atom(canvas, 0, 0, 20, 10, 5)
        self.assertEqual(len(result["orbits"]), 3)
        for orbit in result["orbits"]:
            self.assertGreater(len(orbit), 20)
        self.assertIn((0, 0), result["nucleus"])
        self.assertEqual(canvas.get_pixel(0, 0), (20, 20, 20))

    def test_negative_radius_rejected(self):
        canvas = Canvas(21, 21)
        with self.assertRaises(ValueError):
            fill_circle(canvas, 0, 0, -1)


if __name__ == "__main__":
    unittest.main()
