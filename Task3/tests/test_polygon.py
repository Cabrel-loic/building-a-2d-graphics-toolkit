import os
import sys
import unittest

_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from Task1.shared_canvas import Canvas
from Task3.polygon import (
    build_edge_table,
    draw_polygon_outline,
    five_pointed_star,
    scanline_fill,
    seed_fill_non_recursive,
)


class PolygonFillTestCase(unittest.TestCase):
    def test_edge_table_has_expected_buckets(self):
        et = build_edge_table([(0, 0), (4, 0), (4, 4), (0, 4)])
        self.assertIn(0, et)

    def test_scanline_fill_square_even_odd(self):
        points = scanline_fill(
            [(0, 0), (4, 0), (4, 4), (0, 4)],
            fill_rule="even_odd",
        )
        self.assertIn((0, 0), points)
        self.assertIn((4, 3), points)
        self.assertIn((2, 2), points)

    def test_even_odd_and_nonzero_winding_agree_on_simple_star(self):
        star = five_pointed_star(0, 0, 20)
        even = set(scanline_fill(star, fill_rule="even_odd"))
        winding = set(scanline_fill(star, fill_rule="nonzero_winding"))
        self.assertEqual(even, winding)

    def test_bowtie_rules_are_supported(self):
        bowtie = [(0, 0), (4, 4), (0, 4), (4, 0)]
        even = set(scanline_fill(bowtie, fill_rule="even_odd"))
        winding = set(scanline_fill(bowtie, fill_rule="nonzero_winding"))
        self.assertTrue(even)
        self.assertTrue(winding)

    def test_patterns_are_coordinate_dependent(self):
        square = [(0, 0), (8, 0), (8, 8), (0, 8)]
        solid = set(scanline_fill(square, pattern="solid", pattern_size=4))
        checker = set(scanline_fill(square, pattern="checkerboard", pattern_size=4))
        diagonal = set(scanline_fill(square, pattern="diagonal", pattern_size=4))
        self.assertTrue(solid)
        self.assertTrue(checker)
        self.assertTrue(diagonal)
        self.assertLess(len(checker), len(solid))
        self.assertLess(len(diagonal), len(solid))

    def test_polygon_outline_reuses_bresenham(self):
        canvas = Canvas(21, 21, origin_x=10, origin_y=10)
        vertices = [(0, 0), (5, 0), (5, 5), (0, 5)]
        draw_polygon_outline(canvas, vertices, (1, 2, 3), width=1)
        self.assertEqual(canvas.get_pixel(0, 0), (1, 2, 3))
        self.assertEqual(canvas.get_pixel(5, 5), (1, 2, 3))

    def test_seed_fill_is_filled_inside_boundary(self):
        canvas = Canvas(21, 21, origin_x=10, origin_y=10)
        boundary = (0, 0, 0)
        fill = (20, 40, 60)
        vertices = [(0, 0), (5, 0), (5, 5), (0, 5)]
        draw_polygon_outline(canvas, vertices, boundary)
        points = seed_fill_non_recursive(canvas, 2, 2, boundary, fill)
        self.assertIn((2, 2), points)
        self.assertEqual(canvas.get_pixel(2, 2), fill)
        self.assertEqual(canvas.get_pixel(5, 5), boundary)

    def test_invalid_vertices(self):
        with self.assertRaises(ValueError):
            scanline_fill([(0, 0), (1, 1)])
        with self.assertRaises(ValueError):
            scanline_fill([(0, 0), (1, 0), (0, 1)], fill_rule="unknown")


if __name__ == "__main__":
    unittest.main()
