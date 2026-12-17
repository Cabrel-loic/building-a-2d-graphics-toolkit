"""Run with: python test_all.py"""

import contextlib
import io
import os
import unittest

from PIL import Image

from bresenham import bresenham_line
from graph_paper import (
    AXIS_COLOUR,
    BACKGROUND,
    DEFAULT_AXIS_WIDTH,
    DEFAULT_CELLS,
    DEFAULT_MARGIN,
    DEFAULT_SPACING,
    DOTTED_PATTERN,
    GRID_COLOUR,
    make_graph_paper,
    save_graph_paper,
)
from line_styles import (
    draw_dashed_line,
    draw_dotted_line,
    draw_thick_line,
    thickness_offsets,
)
from shared_canvas import Canvas


BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
HERE = os.path.dirname(os.path.abspath(__file__))
GRAPH_PATH = os.path.join(HERE, "outputs", "graph_paper.png")

OCTANT_SEQUENCES = {
    (6, 2): [(0, 0), (1, 0), (2, 1), (3, 1), (4, 1), (5, 2), (6, 2)],
    (2, 6): [(0, 0), (0, 1), (1, 2), (1, 3), (1, 4), (2, 5), (2, 6)],
    (-2, 6): [(0, 0), (0, 1), (-1, 2), (-1, 3), (-1, 4), (-2, 5), (-2, 6)],
    (-6, 2): [(0, 0), (-1, 0), (-2, 1), (-3, 1), (-4, 1), (-5, 2), (-6, 2)],
    (-6, -2): [(0, 0), (-1, 0), (-2, -1), (-3, -1), (-4, -1), (-5, -2), (-6, -2)],
    (-2, -6): [(0, 0), (0, -1), (-1, -2), (-1, -3), (-1, -4), (-2, -5), (-2, -6)],
    (2, -6): [(0, 0), (0, -1), (1, -2), (1, -3), (1, -4), (2, -5), (2, -6)],
    (6, -2): [(0, 0), (1, 0), (2, -1), (3, -1), (4, -1), (5, -2), (6, -2)],
}


def fresh(size=80):
    mid = size // 2
    return Canvas(size, size, origin_x=mid, origin_y=mid)


def patterned(points, pattern):
    return [point for index, point in enumerate(points) if pattern[index % len(pattern)] == "1"]


def skipped(points, pattern):
    return [point for index, point in enumerate(points) if pattern[index % len(pattern)] == "0"]


def assert_colour(test, canvas, points, colour):
    for point in points:
        test.assertEqual(canvas.get_pixel(*point), colour, msg=str(point))


def assert_background(test, canvas, points):
    assert_colour(test, canvas, points, WHITE)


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
        assert_colour(self, self.canvas, expected, BLACK)
        self.assertEqual(self.canvas.get_pixel(5, 4), WHITE)
        self.assertEqual(self.canvas.get_pixel(17, 13), WHITE)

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

    def test_eight_octant_pixel_sequences(self):
        for end, expected in OCTANT_SEQUENCES.items():
            with self.subTest(end=end):
                canvas = fresh()
                points = bresenham_line(canvas, 0, 0, end[0], end[1])
                self.assertEqual(points, expected)
                assert_colour(self, canvas, expected, BLACK)

    def test_reversed_endpoints_pixel_sequences(self):
        for end, forward in OCTANT_SEQUENCES.items():
            with self.subTest(end=end):
                canvas = fresh()
                points = bresenham_line(canvas, end[0], end[1], 0, 0)
                self.assertEqual(points, list(reversed(forward)))
                assert_colour(self, canvas, points, BLACK)

    def test_horizontal_and_vertical_pixels(self):
        canvas = fresh()
        horizontal = bresenham_line(canvas, 0, 2, 8, 2, colour=RED)
        assert_colour(self, canvas, horizontal, RED)
        self.assertEqual(canvas.get_pixel(0, 3), WHITE)
        vertical = bresenham_line(canvas, -3, 0, -3, 5, colour=(0, 0, 180))
        assert_colour(self, canvas, vertical, (0, 0, 180))
        self.assertEqual(canvas.get_pixel(-2, 0), WHITE)

    def test_single_point_is_painted(self):
        canvas = fresh()
        self.assertEqual(bresenham_line(canvas, 4, 4, 4, 4, colour=RED), [(4, 4)])
        self.assertEqual(canvas.get_pixel(4, 4), RED)
        self.assertEqual(canvas.get_pixel(4, 5), WHITE)

    def test_decision_parameters_are_printed(self):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            points = bresenham_line(self.canvas, 5, 5, 17, 12, verbose=True)
        text = buffer.getvalue()
        self.assertEqual(len(points), 13)
        self.assertIn("Initial decision parameter p0 = 2", text)
        self.assertIn("Pixel (6, 6), decision parameter = -8", text)
        self.assertIn("Pixel (7, 6), decision parameter = 6", text)
        self.assertEqual(text.count("decision parameter ="), 12)

    def test_line_outside_canvas_is_clipped(self):
        canvas = Canvas(5, 5)
        points = bresenham_line(canvas, -2, 0, 6, 0)
        self.assertEqual(points[0], (-2, 0))
        self.assertEqual(points[-1], (6, 0))
        self.assertEqual(canvas.get_pixel(0, 0), BLACK)
        self.assertIsNone(canvas.get_pixel(-2, 0))
        self.assertIsNone(canvas.get_pixel(6, 0))


class TestDashedLines(unittest.TestCase):
    def test_horizontal_dashed_line(self):
        pattern = "11110000"
        canvas = fresh()
        centres = bresenham_line(canvas, 0, 0, 15, 0, plot=False)
        drawn = draw_dashed_line(canvas, 0, 0, 15, 0, pattern=pattern)
        self.assertEqual(drawn, patterned(centres, pattern))
        assert_colour(self, canvas, drawn, BLACK)
        assert_background(self, canvas, skipped(centres, pattern))
        self.assertEqual(canvas.get_pixel(0, 1), WHITE)

    def test_vertical_dashed_line(self):
        pattern = "1100"
        canvas = fresh()
        centres = bresenham_line(canvas, 3, 0, 3, 7, plot=False)
        drawn = draw_dashed_line(canvas, 3, 0, 3, 7, pattern=pattern, colour=RED)
        self.assertEqual(drawn, patterned(centres, pattern))
        assert_colour(self, canvas, drawn, RED)
        assert_background(self, canvas, skipped(centres, pattern))
        self.assertEqual(canvas.get_pixel(4, 0), WHITE)

    def test_diagonal_dashed_line(self):
        pattern = "1010"
        canvas = fresh()
        centres = bresenham_line(canvas, 0, 0, 7, 7, plot=False)
        drawn = draw_dashed_line(canvas, 0, 0, 7, 7, pattern=pattern, colour=RED)
        self.assertEqual(drawn, [(0, 0), (2, 2), (4, 4), (6, 6)])
        assert_colour(self, canvas, drawn, RED)
        assert_background(self, canvas, skipped(centres, pattern))
        self.assertEqual(canvas.get_pixel(0, 1), WHITE)

    def test_pattern_repeats_along_the_line(self):
        pattern = "11110000"
        canvas = fresh()
        drawn = draw_dashed_line(canvas, 0, 4, 15, 4, pattern=pattern)
        first_cycle = [index for index in range(8) if pattern[index] == "1"]
        second_cycle = [index + 8 for index in first_cycle]
        self.assertEqual(drawn, [(index, 4) for index in first_cycle + second_cycle])
        assert_colour(self, canvas, drawn, BLACK)
        assert_background(self, canvas, [(index, 4) for index in (4, 5, 6, 7, 12, 13, 14, 15)])

    def test_invalid_patterns_are_rejected(self):
        canvas = fresh()
        for pattern in ("", "1020", "0000", None, "11 00", 11110000):
            with self.subTest(pattern=pattern):
                with self.assertRaises(ValueError):
                    draw_dashed_line(canvas, 0, 0, 8, 0, pattern=pattern)
        self.assertEqual(canvas.get_pixel(0, 0), WHITE)

    def test_pattern_starts_at_the_first_endpoint(self):
        pattern = "1100"
        forward = fresh()
        backward = fresh()
        draw_dashed_line(forward, 0, 0, 7, 0, pattern=pattern, colour=RED)
        draw_dashed_line(backward, 7, 0, 0, 0, pattern=pattern, colour=RED)
        self.assertEqual(forward.get_pixel(0, 0), RED)
        self.assertEqual(forward.get_pixel(7, 0), WHITE)
        self.assertEqual(backward.get_pixel(7, 0), RED)
        self.assertEqual(backward.get_pixel(0, 0), WHITE)


class TestDottedLines(unittest.TestCase):
    def test_horizontal_dotted_line(self):
        pattern = "10001000"
        canvas = fresh()
        centres = bresenham_line(canvas, 0, 0, 15, 0, plot=False)
        drawn = draw_dotted_line(canvas, 0, 0, 15, 0, pattern=pattern, colour=RED)
        self.assertEqual(drawn, patterned(centres, pattern))
        assert_colour(self, canvas, drawn, RED)
        assert_background(self, canvas, skipped(centres, pattern))
        self.assertEqual(canvas.get_pixel(0, 1), WHITE)

    def test_vertical_dotted_line(self):
        pattern = "1000"
        canvas = fresh()
        centres = bresenham_line(canvas, -2, 0, -2, 9, plot=False)
        drawn = draw_dotted_line(canvas, -2, 0, -2, 9, pattern=pattern)
        self.assertEqual(drawn, patterned(centres, pattern))
        assert_colour(self, canvas, drawn, BLACK)
        assert_background(self, canvas, skipped(centres, pattern))

    def test_diagonal_dotted_line(self):
        pattern = "10001000"
        canvas = fresh()
        centres = bresenham_line(canvas, 0, 0, 8, -8, plot=False)
        drawn = draw_dotted_line(canvas, 0, 0, 8, -8, pattern=pattern, colour=RED)
        self.assertEqual(drawn, patterned(centres, pattern))
        assert_colour(self, canvas, drawn, RED)
        assert_background(self, canvas, skipped(centres, pattern))
        self.assertEqual(canvas.get_pixel(1, -1), WHITE)

    def test_pattern_repeats_along_the_line(self):
        pattern = "10001000"
        canvas = fresh()
        drawn = draw_dotted_line(canvas, 0, 1, 15, 1, pattern=pattern)
        on_indexes = [index for index in range(16) if pattern[index % len(pattern)] == "1"]
        self.assertEqual(on_indexes, [0, 4, 8, 12])
        self.assertEqual(drawn, [(index, 1) for index in on_indexes])
        assert_colour(self, canvas, drawn, BLACK)
        assert_background(self, canvas, [(index, 1) for index in range(16) if index not in on_indexes])

    def test_invalid_patterns_are_rejected(self):
        canvas = fresh()
        for pattern in ("", "10a0", "0000", None, "1.0"):
            with self.subTest(pattern=pattern):
                with self.assertRaises(ValueError):
                    draw_dotted_line(canvas, 0, 0, 6, 3, pattern=pattern)

    def test_default_pattern_is_10001000(self):
        canvas = fresh()
        drawn = draw_dotted_line(canvas, 0, 0, 8, 0, colour=RED)
        expected = patterned(bresenham_line(canvas, 0, 0, 8, 0, plot=False), "10001000")
        self.assertEqual(drawn, expected)
        assert_colour(self, canvas, drawn, RED)


class TestThickLines(unittest.TestCase):
    def test_width_1_matches_bresenham(self):
        canvas = fresh()
        expected = bresenham_line(canvas, -2, 1, 6, 4, plot=False)
        drawn = draw_thick_line(canvas, -2, 1, 6, 4, width=1, colour=RED)
        self.assertEqual(drawn, expected)
        assert_colour(self, canvas, expected, RED)
        self.assertEqual(canvas.get_pixel(-2, 0), WHITE)
        self.assertEqual(canvas.get_pixel(-2, 2), WHITE)

    def test_width_3_horizontal(self):
        canvas = fresh()
        drawn = draw_thick_line(canvas, 0, 0, 4, 0, width=3, colour=RED)
        expected = [(x, y) for x in range(5) for y in (-1, 0, 1)]
        self.assertEqual(sorted(drawn), sorted(expected))
        assert_colour(self, canvas, expected, RED)
        assert_background(self, canvas, [(x, y) for x in range(5) for y in (-2, 2)])

    def test_width_5_horizontal(self):
        canvas = fresh()
        drawn = draw_thick_line(canvas, 0, 0, 4, 0, width=5, colour=RED)
        expected = [(x, y) for x in range(5) for y in range(-2, 3)]
        self.assertEqual(sorted(drawn), sorted(expected))
        assert_colour(self, canvas, expected, RED)
        assert_background(self, canvas, [(x, 3) for x in range(5)] + [(x, -3) for x in range(5)])

    def test_vertical_thick_line(self):
        canvas = fresh()
        drawn = draw_thick_line(canvas, 0, 0, 0, 4, width=5, colour=RED)
        expected = [(x, y) for y in range(5) for x in range(-2, 3)]
        self.assertEqual(sorted(drawn), sorted(expected))
        assert_colour(self, canvas, expected, RED)
        assert_background(self, canvas, [(3, y) for y in range(5)] + [(-3, y) for y in range(5)])

    def test_positive_diagonal(self):
        canvas = fresh()
        drawn = draw_thick_line(canvas, 0, 0, 4, 4, width=3, colour=RED)
        expected = [(x, x + offset) for x in range(5) for offset in (-1, 0, 1)]
        self.assertEqual(sorted(drawn), sorted(expected))
        assert_colour(self, canvas, expected, RED)
        # A vertical span, so the pixel beside the start is blank.
        self.assertEqual(canvas.get_pixel(-1, 0), WHITE)
        self.assertEqual(canvas.get_pixel(0, -1), RED)

    def test_negative_diagonal(self):
        canvas = fresh()
        drawn = draw_thick_line(canvas, 0, 4, 4, 0, width=3, colour=RED)
        centres = [(0, 4), (1, 3), (2, 2), (3, 1), (4, 0)]
        expected = [(x, y + offset) for x, y in centres for offset in (-1, 0, 1)]
        self.assertEqual(sorted(drawn), sorted(expected))
        assert_colour(self, canvas, expected, RED)
        self.assertEqual(canvas.get_pixel(-1, 4), WHITE)
        self.assertEqual(canvas.get_pixel(0, 5), RED)

    def test_steep_line_uses_horizontal_spans(self):
        canvas = fresh()
        centres = [(0, 0), (0, 1), (1, 2), (1, 3), (1, 4), (2, 5), (2, 6)]
        drawn = draw_thick_line(canvas, 0, 0, 2, 6, width=3, colour=RED)
        expected = [(x + offset, y) for x, y in centres for offset in (-1, 0, 1)]
        self.assertEqual(sorted(drawn), sorted(expected))
        assert_colour(self, canvas, expected, RED)
        self.assertEqual(canvas.get_pixel(-1, 0), RED)
        self.assertEqual(canvas.get_pixel(0, -1), WHITE)

    def test_shallow_line_uses_vertical_spans(self):
        canvas = fresh()
        centres = [(0, 0), (1, 0), (2, 1), (3, 1), (4, 1), (5, 2), (6, 2)]
        drawn = draw_thick_line(canvas, 0, 0, 6, 2, width=3, colour=RED)
        expected = [(x, y + offset) for x, y in centres for offset in (-1, 0, 1)]
        self.assertEqual(sorted(drawn), sorted(expected))
        assert_colour(self, canvas, expected, RED)
        self.assertEqual(canvas.get_pixel(0, -1), RED)
        self.assertEqual(canvas.get_pixel(-1, 0), WHITE)

    def test_all_eight_octants(self):
        for end in OCTANT_SEQUENCES:
            with self.subTest(end=end):
                canvas = fresh()
                draw_thick_line(canvas, 0, 0, end[0], end[1], width=3, colour=RED)
                steep = abs(end[1]) > abs(end[0])
                if steep:
                    self.assertEqual(canvas.get_pixel(-1, 0), RED)
                    self.assertEqual(canvas.get_pixel(1, 0), RED)
                    outside_y = -1 if end[1] > 0 else 1
                    self.assertEqual(canvas.get_pixel(0, outside_y), WHITE)
                else:
                    self.assertEqual(canvas.get_pixel(0, -1), RED)
                    self.assertEqual(canvas.get_pixel(0, 1), RED)
                    outside_x = -1 if end[0] > 0 else 1
                    self.assertEqual(canvas.get_pixel(outside_x, 0), WHITE)

    def test_even_width_centering(self):
        self.assertEqual(list(thickness_offsets(1)), [0])
        self.assertEqual(list(thickness_offsets(2)), [-1, 0])
        self.assertEqual(list(thickness_offsets(3)), [-1, 0, 1])
        self.assertEqual(list(thickness_offsets(4)), [-2, -1, 0, 1])
        self.assertEqual(list(thickness_offsets(5)), [-2, -1, 0, 1, 2])
        canvas = fresh()
        drawn = draw_thick_line(canvas, 0, 0, 3, 0, width=4, colour=RED)
        expected = [(x, y) for x in range(4) for y in (-2, -1, 0, 1)]
        self.assertEqual(sorted(drawn), sorted(expected))
        assert_colour(self, canvas, expected, RED)
        assert_background(self, canvas, [(x, 2) for x in range(4)])

    def test_single_point_width(self):
        canvas = fresh()
        drawn = draw_thick_line(canvas, 2, 2, 2, 2, width=3, colour=RED)
        self.assertEqual(sorted(drawn), [(2, 1), (2, 2), (2, 3)])
        assert_colour(self, canvas, drawn, RED)
        self.assertEqual(canvas.get_pixel(1, 2), WHITE)

    def test_invalid_width_is_rejected(self):
        canvas = fresh()
        for width in (0, -3, 2.5, True, None):
            with self.subTest(width=width):
                with self.assertRaises(ValueError):
                    draw_thick_line(canvas, 0, 0, 4, 1, width=width)
        self.assertEqual(canvas.get_pixel(0, 0), WHITE)

    def test_thick_line_clips_at_canvas_boundary(self):
        canvas = Canvas(10, 10)
        drawn = draw_thick_line(canvas, 0, 0, 5, 0, width=5, colour=RED)
        self.assertTrue(all(point[1] >= 0 for point in drawn))
        assert_colour(self, canvas, [(x, y) for x in range(6) for y in (0, 1, 2)], RED)
        self.assertIsNone(canvas.get_pixel(0, -1))


class TestGraphPaper(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.canvas = save_graph_paper(GRAPH_PATH)
        cls.spacing = DEFAULT_SPACING
        cls.half = DEFAULT_CELLS // 2
        cls.extent = cls.half * cls.spacing
        cls.span = cls.extent + DEFAULT_MARGIN

    def test_grid_is_20_by_20_units(self):
        self.assertEqual(DEFAULT_CELLS, 20)
        self.assertEqual(self.half, 10)
        self.assertEqual(len(range(-self.half, self.half + 1)), 21)
        size = 2 * self.span + 1
        self.assertEqual((self.canvas.width, self.canvas.height), (size, size))
        self.assertEqual(self.canvas.image_coordinates(0, 0), (self.span, self.span))
        # Both ends of each axis sit on the tenth unit, and the next unit is blank.
        self.assertEqual(self.canvas.get_pixel(-self.extent, 0), AXIS_COLOUR)
        self.assertEqual(self.canvas.get_pixel(self.extent, 0), AXIS_COLOUR)
        self.assertEqual(self.canvas.get_pixel(0, -self.extent), AXIS_COLOUR)
        self.assertEqual(self.canvas.get_pixel(0, self.extent), AXIS_COLOUR)
        past = (self.half + 1) * self.spacing
        self.assertEqual(self.canvas.get_pixel(past, 0), BACKGROUND)
        self.assertEqual(self.canvas.get_pixel(0, past), BACKGROUND)
        # The open centre of a cell is empty, so the lines really form a grid.
        gap = self.spacing // 2
        self.assertEqual(self.canvas.get_pixel(gap, gap), BACKGROUND)
        self.assertGreater(gap, DEFAULT_AXIS_WIDTH // 2)

    def test_dotted_grid_lines(self):
        pattern = DOTTED_PATTERN
        for step in range(-self.half, self.half + 1):
            if step == 0:
                continue
            with self.subTest(step=step):
                y = step * self.spacing
                x = step * self.spacing
                for index in range(16):
                    sample_x = -self.extent + index
                    sample_y = -self.extent + index
                    expected = GRID_COLOUR if pattern[index % len(pattern)] == "1" else BACKGROUND
                    self.assertEqual(self.canvas.get_pixel(sample_x, y), expected)
                    self.assertEqual(self.canvas.get_pixel(x, sample_y), expected)

    def test_axes_are_solid_and_three_pixels_thick(self):
        self.assertEqual(DEFAULT_AXIS_WIDTH, 3)
        for position in range(-self.extent, self.extent + 1):
            for offset in (-1, 0, 1):
                self.assertEqual(self.canvas.get_pixel(position, offset), AXIS_COLOUR)
                self.assertEqual(self.canvas.get_pixel(offset, position), AXIS_COLOUR)
        # One pixel beyond the thickness, away from every dotted grid line.
        self.assertEqual(self.canvas.get_pixel(2, 2), BACKGROUND)
        self.assertEqual(self.canvas.get_pixel(2, -2), BACKGROUND)
        self.assertEqual(self.canvas.get_pixel(-2, 2), BACKGROUND)
        self.assertEqual(self.canvas.get_pixel(self.spacing + 2, 2), BACKGROUND)

    def test_output_image_is_generated(self):
        self.assertTrue(os.path.isfile(GRAPH_PATH))
        self.assertGreater(os.path.getsize(GRAPH_PATH), 0)
        size = 2 * self.span + 1
        with Image.open(GRAPH_PATH) as image:
            self.assertEqual(image.size, (size, size))
            self.assertEqual(image.mode, "RGB")
            column, row = self.canvas.image_coordinates(0, 0)
            self.assertEqual(image.getpixel((column, row)), AXIS_COLOUR)
            above = self.canvas.image_coordinates(0, 1)
            self.assertEqual(above[1], row - 1)

    def test_invalid_grid_size_is_rejected(self):
        with self.assertRaises(ValueError):
            make_graph_paper(cells=21)
        with self.assertRaises(ValueError):
            make_graph_paper(cells=0)


class TestRestrictions(unittest.TestCase):
    def test_no_builtin_drawing_operations(self):
        forbidden = ("ImageDraw", "cv2", "matplotlib", "pyplot", "pygame", "lineTo", "create_line")
        names = [
            "shared_canvas.py",
            "bresenham.py",
            "line_styles.py",
            "graph_paper.py",
            "demo.py",
        ]
        for name in names:
            source = open(os.path.join(HERE, name), encoding="utf-8").read()
            for token in forbidden:
                self.assertNotIn(token, source, msg=f"{name} contains {token}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
