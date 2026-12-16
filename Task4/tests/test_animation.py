"""Tests for solar-system frames, pixels and toolkit reuse.

Run from the repository root:

    python -m unittest discover -s Task4/tests -v
"""

import ast
import math
import os
import sys
import tempfile
import unittest
from pathlib import Path

_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from PIL import Image

from Task1 import shared_canvas
from Task2 import atom, ellipse
from Task4 import renderer as renderer_module
from Task4.animation import default_output_directory, generate_animation
from Task4.renderer import create_canvas, image_coordinate, render_frame, round_pixel
from Task4.solar_system import SolarSystemConfig, frame_geometry


_TASK4 = Path(__file__).resolve().parent.parent
_IMPLEMENTATION = (
    "transformations.py",
    "solar_system.py",
    "renderer.py",
    "animation.py",
    "demo.py",
)
_FORBIDDEN = (
    "ImageDraw",
    "cv2",
    "matplotlib",
    "pyplot",
)


def _small_config(**overrides):
    values = dict(
        width=220,
        height=220,
        sun_radius=10,
        planet_orbit_radius=60,
        planet_radius=8,
        moon_orbit_radius=22,
        moon_radius=4,
        total_frames=36,
    )
    values.update(overrides)
    return SolarSystemConfig(**values)


def _distance(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


class FrameRenderTests(unittest.TestCase):
    def setUp(self):
        self.config = _small_config()

    def test_drawn_centres_follow_the_matrices(self):
        canvas = create_canvas(self.config)
        rendered = render_frame(canvas, self.config, 0)
        geometry = frame_geometry(self.config, 0)
        self.assertEqual(rendered.geometry.planet, geometry.planet)
        self.assertEqual(rendered.geometry.moon, geometry.moon)
        self.assertEqual(rendered.sun_pixel, (round_pixel(geometry.sun[0]), round_pixel(geometry.sun[1])))
        self.assertEqual(
            rendered.planet_pixel,
            (round_pixel(geometry.planet[0]), round_pixel(geometry.planet[1])),
        )
        self.assertEqual(
            rendered.moon_pixel,
            (round_pixel(geometry.moon[0]), round_pixel(geometry.moon[1])),
        )
        self.assertEqual(canvas.get_pixel(*rendered.sun_pixel), self.config.sun_colour)
        self.assertEqual(canvas.get_pixel(*rendered.planet_pixel), self.config.planet_colour)
        self.assertEqual(canvas.get_pixel(*rendered.moon_pixel), self.config.moon_colour)

    def test_boundaries_and_orbits_use_visible_pixels(self):
        canvas = create_canvas(self.config)
        rendered = render_frame(canvas, self.config, 0)
        sun_x, sun_y = rendered.sun_pixel
        self.assertEqual(
            canvas.get_pixel(sun_x, sun_y + self.config.sun_radius),
            self.config.sun_outline,
        )
        # The +y point of the planet orbit is clear of every body at angle 0.
        self.assertEqual(
            canvas.get_pixel(0, self.config.planet_orbit_radius),
            self.config.orbit_colour,
        )
        planet_x, planet_y = rendered.planet_pixel
        self.assertEqual(
            canvas.get_pixel(planet_x, planet_y + self.config.moon_orbit_radius),
            self.config.moon_orbit_colour,
        )

    def test_sun_stays_still_while_planet_and_moon_move(self):
        first = render_frame(create_canvas(self.config), self.config, 0)
        later = render_frame(create_canvas(self.config), self.config, 9)
        self.assertEqual(first.sun_pixel, later.sun_pixel)
        self.assertEqual(first.geometry.sun, later.geometry.sun)
        self.assertNotEqual(first.planet_pixel, later.planet_pixel)
        self.assertNotEqual(first.moon_pixel, later.moon_pixel)
        self.assertAlmostEqual(
            _distance(first.geometry.planet, first.geometry.sun),
            self.config.planet_orbit_radius,
            places=9,
        )
        self.assertAlmostEqual(
            _distance(later.geometry.planet, later.geometry.sun),
            self.config.planet_orbit_radius,
            places=9,
        )
        self.assertAlmostEqual(
            _distance(first.geometry.moon, first.geometry.planet),
            self.config.moon_orbit_radius,
            places=9,
        )
        self.assertAlmostEqual(
            _distance(later.geometry.moon, later.geometry.planet),
            self.config.moon_orbit_radius,
            places=9,
        )
        # Frame 0 is angle 0, so the planet is to the right of the sun.
        # Frame 9 of 36 is a quarter turn, so the planet is above the sun.
        self.assertGreater(first.planet_pixel[0], first.sun_pixel[0])
        self.assertGreater(later.planet_pixel[1], later.sun_pixel[1])

    def test_canvas_origin_matches_task1(self):
        canvas = create_canvas(self.config)
        rendered = render_frame(canvas, self.config, 0)
        self.assertIsInstance(canvas, shared_canvas.Canvas)
        for point in (rendered.sun_pixel, rendered.planet_pixel, rendered.moon_pixel):
            self.assertEqual(
                image_coordinate(self.config, point[0], point[1]),
                canvas.image_coordinates(point[0], point[1]),
            )


class FrameFileTests(unittest.TestCase):
    def test_generate_animation_writes_36_frames_and_a_gif(self):
        config = _small_config()
        with tempfile.TemporaryDirectory() as temporary:
            output_dir = Path(temporary) / "solar_system"
            result = generate_animation(config, output_dir=output_dir, write_gif=True)
            self.assertGreaterEqual(len(result.frame_paths), 36)
            self.assertEqual(len(result.frame_paths), config.total_frames)
            for index, path in enumerate(result.frame_paths, start=1):
                self.assertEqual(path.name, f"frame_{index:03d}.png")
                self.assertTrue(path.is_file())
                with Image.open(path) as image:
                    image.load()
                    self.assertEqual(image.format, "PNG")
                    self.assertEqual(image.size, (config.width, config.height))
                    sun = image.getpixel(image_coordinate(config, 0, 0))
                    self.assertEqual(sun, config.sun_colour)

            first = Image.open(result.frame_paths[0])
            quarter = Image.open(result.frame_paths[9])
            try:
                planet_at_zero = image_coordinate(
                    config, config.planet_orbit_radius, 0
                )
                planet_at_quarter = image_coordinate(
                    config, 0, config.planet_orbit_radius
                )
                self.assertEqual(first.getpixel(planet_at_zero), config.planet_colour)
                self.assertEqual(quarter.getpixel(planet_at_quarter), config.planet_colour)
                self.assertNotEqual(first.getpixel(planet_at_zero), quarter.getpixel(planet_at_zero))
                self.assertEqual(
                    first.getpixel(image_coordinate(config, 0, 0)),
                    quarter.getpixel(image_coordinate(config, 0, 0)),
                )
            finally:
                first.close()
                quarter.close()

            self.assertTrue(result.gif_path.is_file())
            parent_gif = output_dir.parent / "solar_system.gif"
            self.assertIn(parent_gif, result.gif_paths)
            self.assertTrue(parent_gif.is_file())
            with Image.open(result.gif_path) as gif:
                self.assertEqual(gif.n_frames, config.total_frames)
                self.assertEqual(gif.size, (config.width, config.height))


class IntegrationTests(unittest.TestCase):
    def test_renderer_reuses_task1_and_task2(self):
        self.assertIs(renderer_module.Canvas, shared_canvas.Canvas)
        self.assertIs(renderer_module.fill_circle, atom.fill_circle)
        self.assertIs(renderer_module.midpoint_ellipse, ellipse.midpoint_ellipse)

    def test_default_output_directory(self):
        path = default_output_directory()
        self.assertEqual(path.parts[-3:], ("Task4", "outputs", "solar_system"))

    def test_no_competing_geometry_or_library_drawing(self):
        forbidden_definitions = {
            "midpoint_ellipse",
            "calculate_midpoint_ellipse",
            "fill_circle",
            "translation_matrix",
            "rotation_matrix",
            "scaling_matrix",
            "shearing_matrix",
            "matrix_multiply",
            "matrix_inverse",
            "reflect_about_line",
        }
        for name in _IMPLEMENTATION:
            source = (_TASK4 / name).read_text(encoding="utf-8")
            for token in _FORBIDDEN:
                self.assertNotIn(token, source)
            if name == "transformations.py":
                continue
            tree = ast.parse(source)
            defined = {
                node.name
                for node in ast.walk(tree)
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
            }
            self.assertTrue(forbidden_definitions.isdisjoint(defined))


if __name__ == "__main__":
    unittest.main()
