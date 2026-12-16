"""Tests for hierarchical planet and moon placement.

Run from the repository root:

    python -m unittest discover -s Task4/tests -v
"""

import math
import os
import sys
import unittest

_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from Task4 import solar_system, transformations
from Task4.solar_system import (
    MINIMUM_FRAMES,
    SolarSystemConfig,
    frame_geometry,
    moon_transform,
    planet_transform,
    position_of_body,
)
from Task4.transformations import (
    matrix_multiply,
    rotation_matrix,
    translation_matrix,
)


def _distance(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _manual_planet(sun, orbit_radius, planet_angle):
    """Planet position from cosine and sine, without the matrix module."""
    cx, cy = sun
    return (
        cx + orbit_radius * math.cos(planet_angle),
        cy + orbit_radius * math.sin(planet_angle),
    )


def _manual_moon(sun, planet_orbit, planet_angle, moon_orbit, moon_angle):
    """Moon position from the same hierarchy, expanded by hand.

    The moon offset is rotated by the moon angle, translated onto the
    planet's local orbit, then rotated by the planet angle and translated
    onto the sun. No matrix function is called.
    """
    local_x = planet_orbit + moon_orbit * math.cos(moon_angle)
    local_y = moon_orbit * math.sin(moon_angle)
    cosine = math.cos(planet_angle)
    sine = math.sin(planet_angle)
    return (
        sun[0] + cosine * local_x - sine * local_y,
        sun[1] + sine * local_x + cosine * local_y,
    )


def _naive_unrotated_moon(sun, planet_orbit, planet_angle, moon_orbit, moon_angle):
    """Add the two circular offsets without rotating the moon by the planet.

    This is the independent-sum mistake. It agrees with the hierarchy only
    for particular angles, and the tests use an angle where it does not.
    """
    return (
        sun[0]
        + planet_orbit * math.cos(planet_angle)
        + moon_orbit * math.cos(moon_angle),
        sun[1]
        + planet_orbit * math.sin(planet_angle)
        + moon_orbit * math.sin(moon_angle),
    )


class MatrixReuseTests(unittest.TestCase):
    def test_solar_system_uses_the_task4a_functions(self):
        self.assertIs(solar_system.matrix_multiply, transformations.matrix_multiply)
        self.assertIs(solar_system.translation_matrix, transformations.translation_matrix)
        self.assertIs(solar_system.rotation_matrix, transformations.rotation_matrix)
        self.assertIs(solar_system.apply_transform, transformations.apply_transform)


class PlanetPositionTests(unittest.TestCase):
    def setUp(self):
        self.sun = (12.0, -7.0)
        self.radius = 40.0

    def _planet(self, degrees):
        matrix = planet_transform(self.sun, self.radius, math.radians(degrees))
        return position_of_body(matrix)

    def test_zero_degrees_is_on_the_positive_x_axis(self):
        self.assert_point(self._planet(0), (self.sun[0] + self.radius, self.sun[1]))

    def test_90_degrees_is_on_the_positive_y_axis(self):
        self.assert_point(self._planet(90), (self.sun[0], self.sun[1] + self.radius))

    def test_180_degrees_is_on_the_negative_x_axis(self):
        self.assert_point(self._planet(180), (self.sun[0] - self.radius, self.sun[1]))

    def test_270_degrees_is_on_the_negative_y_axis(self):
        self.assert_point(self._planet(270), (self.sun[0], self.sun[1] - self.radius))

    def test_distance_from_the_sun_stays_constant(self):
        for degrees in range(0, 360, 15):
            point = self._planet(degrees)
            self.assertAlmostEqual(_distance(point, self.sun), self.radius, places=9)
            self.assert_point(point, _manual_planet(self.sun, self.radius, math.radians(degrees)))

    def assert_point(self, actual, expected):
        self.assertAlmostEqual(actual[0], expected[0], places=9)
        self.assertAlmostEqual(actual[1], expected[1], places=9)


class MoonPositionTests(unittest.TestCase):
    def setUp(self):
        self.sun = (4.0, 6.0)
        self.planet_orbit = 50.0
        self.moon_orbit = 15.0

    def _moon(self, planet_degrees, moon_degrees):
        planet_matrix = planet_transform(
            self.sun,
            self.planet_orbit,
            math.radians(planet_degrees),
        )
        moon_matrix = moon_transform(
            planet_matrix,
            math.radians(moon_degrees),
            self.moon_orbit,
        )
        return position_of_body(planet_matrix), position_of_body(moon_matrix)

    def test_distance_from_the_planet_stays_constant(self):
        for planet_degrees in (0, 20, 90, 150, 180, 270, 330):
            for moon_degrees in (0, 30, 90, 180, 270):
                planet, moon = self._moon(planet_degrees, moon_degrees)
                self.assertAlmostEqual(
                    _distance(moon, planet),
                    self.moon_orbit,
                    places=9,
                )

    def test_moon_moves_when_its_relative_angle_changes(self):
        _, first = self._moon(25, 0)
        _, second = self._moon(25, 90)
        self.assertGreater(_distance(first, second), 1.0)

    def test_moon_moves_when_the_planet_angle_changes(self):
        _, first = self._moon(0, 40)
        _, second = self._moon(90, 40)
        self.assertGreater(_distance(first, second), 1.0)

    def test_moon_matches_the_expanded_hierarchy(self):
        samples = (
            (0, 0),
            (0, 90),
            (90, 0),
            (90, 90),
            (180, 270),
            (270, 180),
            (35, 125),
        )
        for planet_degrees, moon_degrees in samples:
            planet_angle = math.radians(planet_degrees)
            moon_angle = math.radians(moon_degrees)
            _, moon = self._moon(planet_degrees, moon_degrees)
            expected = _manual_moon(
                self.sun,
                self.planet_orbit,
                planet_angle,
                self.moon_orbit,
                moon_angle,
            )
            self.assertAlmostEqual(moon[0], expected[0], places=9)
            self.assertAlmostEqual(moon[1], expected[1], places=9)

    def test_moon_is_not_placed_independently_of_the_planet(self):
        planet_angle = math.radians(90)
        moon_angle = 0.0
        _, moon = self._moon(90, 0)
        naive = _naive_unrotated_moon(
            self.sun,
            self.planet_orbit,
            planet_angle,
            self.moon_orbit,
            moon_angle,
        )
        around_sun = (
            self.sun[0] + self.moon_orbit * math.cos(moon_angle),
            self.sun[1] + self.moon_orbit * math.sin(moon_angle),
        )
        self.assertGreater(_distance(moon, naive), 1.0)
        self.assertGreater(_distance(moon, around_sun), 1.0)
        self.assertAlmostEqual(moon[0], self.sun[0], places=9)
        self.assertAlmostEqual(
            moon[1],
            self.sun[1] + self.planet_orbit + self.moon_orbit,
            places=9,
        )


class HierarchicalOrderTests(unittest.TestCase):
    def test_moon_matrix_is_planet_times_local_orbit(self):
        sun = (0.0, 0.0)
        planet_angle = math.radians(40)
        moon_angle = math.radians(70)
        planet_matrix = planet_transform(sun, 80, planet_angle)
        moon_matrix = moon_transform(planet_matrix, moon_angle, 18)
        local = matrix_multiply(
            rotation_matrix(moon_angle),
            translation_matrix(18, 0),
        )
        expected = matrix_multiply(planet_matrix, local)
        reversed_order = matrix_multiply(local, planet_matrix)
        for row in range(3):
            for column in range(3):
                self.assertAlmostEqual(
                    moon_matrix[row][column],
                    expected[row][column],
                    places=9,
                )
        self.assertFalse(
            all(
                math.isclose(
                    moon_matrix[row][column],
                    reversed_order[row][column],
                    abs_tol=1e-6,
                )
                for row in range(3)
                for column in range(3)
            )
        )

    def test_specified_angles_match_hand_calculation(self):
        sun = (2.0, -3.0)
        planet_orbit = 30.0
        moon_orbit = 10.0
        planet_angle = math.pi / 2
        moon_angle = math.pi
        planet_matrix = planet_transform(sun, planet_orbit, planet_angle)
        moon_matrix = moon_transform(planet_matrix, moon_angle, moon_orbit)
        planet = position_of_body(planet_matrix)
        moon = position_of_body(moon_matrix)
        self.assertAlmostEqual(planet[0], sun[0], places=9)
        self.assertAlmostEqual(planet[1], sun[1] + planet_orbit, places=9)
        # Moon angle pi puts the moon on the planet's local negative x-axis.
        # The planet's quarter turn then carries that point onto negative y.
        self.assertAlmostEqual(moon[0], sun[0], places=9)
        self.assertAlmostEqual(moon[1], sun[1] + planet_orbit - moon_orbit, places=9)

    def test_frame_geometry_uses_the_same_matrices(self):
        config = SolarSystemConfig()
        geometry = frame_geometry(config, 0)
        self.assertEqual(geometry.planet_angle, 0.0)
        self.assertEqual(geometry.moon_angle, 0.0)
        self.assertAlmostEqual(geometry.planet[0], config.planet_orbit_radius, places=9)
        self.assertAlmostEqual(geometry.planet[1], 0.0, places=9)
        self.assertAlmostEqual(
            geometry.moon[0],
            config.planet_orbit_radius + config.moon_orbit_radius,
            places=9,
        )
        self.assertAlmostEqual(geometry.moon[1], 0.0, places=9)
        self.assertEqual(geometry.sun, (0.0, 0.0))


class ConfigurationTests(unittest.TestCase):
    def test_defaults_complete_different_revolutions(self):
        config = SolarSystemConfig()
        self.assertGreaterEqual(config.total_frames, MINIMUM_FRAMES)
        self.assertAlmostEqual(
            config.planet_angular_speed * config.total_frames,
            2.0 * math.pi,
            places=9,
        )
        self.assertAlmostEqual(
            config.moon_angular_speed * config.total_frames,
            8.0 * math.pi,
            places=9,
        )

    def test_fewer_than_36_frames_is_rejected(self):
        with self.assertRaises(ValueError):
            SolarSystemConfig(total_frames=35)

    def test_equal_angular_speeds_are_rejected(self):
        with self.assertRaises(ValueError):
            SolarSystemConfig(
                planet_angular_speed=0.2,
                moon_angular_speed=0.2,
            )

    def test_moon_inside_the_planet_is_rejected(self):
        with self.assertRaises(ValueError):
            SolarSystemConfig(moon_orbit_radius=10, moon_radius=4, planet_radius=16)

    def test_with_total_frames_keeps_the_revolutions(self):
        original = SolarSystemConfig(total_frames=36)
        longer = original.with_total_frames(72)
        self.assertEqual(longer.total_frames, 72)
        self.assertAlmostEqual(
            longer.planet_angular_speed * longer.total_frames,
            original.planet_angular_speed * original.total_frames,
            places=9,
        )
        self.assertAlmostEqual(
            longer.moon_angular_speed * longer.total_frames,
            original.moon_angular_speed * original.total_frames,
            places=9,
        )


if __name__ == "__main__":
    unittest.main()
