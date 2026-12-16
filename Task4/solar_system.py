"""Hierarchical solar-system model.

The sun stays at a fixed centre. The planet orbits that centre. The moon
orbits the planet, so its matrix is the planet matrix multiplied by the
moon's own rotation and translation.

Points are column vectors. ``(A * B) * P`` applies B first and A afterwards.
The products below are written in that convention and are built with the
Task 4A matrix functions. This module does not draw pixels.
"""

import math

from Task4.transformations import (
    apply_transform,
    matrix_multiply,
    rotation_matrix,
    translation_matrix,
)

# The brief asks for at least 36 frames.
MINIMUM_FRAMES = 36

# Defaults make one planet revolution and four moon revolutions.
DEFAULT_PLANET_REVOLUTIONS = 1.0
DEFAULT_MOON_REVOLUTIONS = 4.0

_FULL_TURN = 2.0 * math.pi


def canvas_origin(width, height):
    """Return the canvas origin that places mathematical (0, 0) at the centre."""
    return width // 2, height // 2


def visible_limit(width, height):
    """Return how far a mathematical pixel can sit from the origin and stay inside."""
    origin_x, origin_y = canvas_origin(width, height)
    return min(
        origin_x,
        width - 1 - origin_x,
        origin_y,
        height - 1 - origin_y,
    )


def _require_bool(value, name):
    if not isinstance(value, bool):
        raise TypeError(f"{name} must be True or False.")
    return value


def _require_positive_int(value, name):
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be a positive integer.")
    if value <= 0:
        raise ValueError(f"{name} must be a positive integer.")
    return value


def _require_finite(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be an int or float.")
    if not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number.")
    return float(value)


def _require_colour(colour, name):
    if (
        not isinstance(colour, (tuple, list))
        or len(colour) != 3
        or any(isinstance(channel, bool) or not isinstance(channel, int) for channel in colour)
        or any(channel < 0 or channel > 255 for channel in colour)
    ):
        raise ValueError(f"{name} must be an RGB tuple of three integers from 0 to 255.")
    return tuple(colour)


def _require_centre(centre):
    if isinstance(centre, (str, bytes)) or not isinstance(centre, (tuple, list)) or len(centre) != 2:
        raise ValueError("sun_centre must be an (x, y) pair.")
    return (
        _require_finite(centre[0], "sun_centre x"),
        _require_finite(centre[1], "sun_centre y"),
    )


class SolarSystemConfig:
    """Sizes, speeds and colours for one solar-system animation.

    Distances and radii are in mathematical pixels. Angular speeds are
    radians per frame. With the default speeds the planet completes one
    revolution and the moon completes four revolutions relative to the planet.

    The canvas origin used by the renderer is the centre of the image, so a
    sun centre of ``(0, 0)`` is the middle of the picture.
    """

    def __init__(
        self,
        width=480,
        height=480,
        sun_centre=(0.0, 0.0),
        sun_radius=32,
        planet_orbit_radius=150,
        planet_radius=16,
        moon_orbit_radius=40,
        moon_radius=7,
        planet_angular_speed=None,
        moon_angular_speed=None,
        total_frames=MINIMUM_FRAMES,
        background=(8, 10, 28),
        sun_colour=(255, 196, 40),
        sun_outline=(186, 78, 12),
        planet_colour=(64, 140, 220),
        planet_outline=(18, 52, 120),
        moon_colour=(236, 236, 242),
        moon_outline=(90, 90, 110),
        orbit_colour=(58, 72, 110),
        moon_orbit_colour=(110, 110, 140),
        draw_orbits=True,
    ):
        self.width = _require_positive_int(width, "width")
        self.height = _require_positive_int(height, "height")
        self.sun_centre = _require_centre(sun_centre)
        self.sun_radius = _require_positive_int(sun_radius, "sun_radius")
        self.planet_orbit_radius = _require_positive_int(
            planet_orbit_radius, "planet_orbit_radius"
        )
        self.planet_radius = _require_positive_int(planet_radius, "planet_radius")
        self.moon_orbit_radius = _require_positive_int(
            moon_orbit_radius, "moon_orbit_radius"
        )
        self.moon_radius = _require_positive_int(moon_radius, "moon_radius")
        self.total_frames = _require_positive_int(total_frames, "total_frames")
        if self.total_frames < MINIMUM_FRAMES:
            raise ValueError(
                f"total_frames must be at least {MINIMUM_FRAMES}, got {self.total_frames}."
            )

        if planet_angular_speed is None:
            planet_angular_speed = (
                _FULL_TURN * DEFAULT_PLANET_REVOLUTIONS
            ) / self.total_frames
        if moon_angular_speed is None:
            moon_angular_speed = (
                _FULL_TURN * DEFAULT_MOON_REVOLUTIONS
            ) / self.total_frames
        self.planet_angular_speed = _require_finite(
            planet_angular_speed, "planet_angular_speed"
        )
        self.moon_angular_speed = _require_finite(
            moon_angular_speed, "moon_angular_speed"
        )
        if self.planet_angular_speed == 0.0:
            raise ValueError("planet_angular_speed must be non-zero so the planet orbits.")
        if self.moon_angular_speed == 0.0:
            raise ValueError("moon_angular_speed must be non-zero so the moon orbits.")
        if math.isclose(
            self.planet_angular_speed,
            self.moon_angular_speed,
            rel_tol=0.0,
            abs_tol=1e-12,
        ):
            raise ValueError(
                "planet_angular_speed and moon_angular_speed must differ, "
                "so the moon's motion around the planet is visible."
            )

        self.background = _require_colour(background, "background")
        self.sun_colour = _require_colour(sun_colour, "sun_colour")
        self.sun_outline = _require_colour(sun_outline, "sun_outline")
        self.planet_colour = _require_colour(planet_colour, "planet_colour")
        self.planet_outline = _require_colour(planet_outline, "planet_outline")
        self.moon_colour = _require_colour(moon_colour, "moon_colour")
        self.moon_outline = _require_colour(moon_outline, "moon_outline")
        self.orbit_colour = _require_colour(orbit_colour, "orbit_colour")
        self.moon_orbit_colour = _require_colour(moon_orbit_colour, "moon_orbit_colour")
        self.draw_orbits = _require_bool(draw_orbits, "draw_orbits")
        self._check_layout()
        self._check_colours()

    def _check_layout(self):
        """Keep the three bodies separate and inside the canvas."""
        if self.planet_orbit_radius <= self.sun_radius + self.planet_radius:
            raise ValueError(
                "planet_orbit_radius must be larger than sun_radius + planet_radius "
                "so the planet is outside the sun."
            )
        if self.moon_orbit_radius <= self.planet_radius + self.moon_radius:
            raise ValueError(
                "moon_orbit_radius must be larger than planet_radius + moon_radius "
                "so the moon is outside the planet."
            )

        cx, cy = self.sun_centre
        reach = max(abs(cx), abs(cy)) + (
            self.planet_orbit_radius + self.moon_orbit_radius + self.moon_radius
        )
        limit = visible_limit(self.width, self.height)
        if reach > limit:
            raise ValueError(
                "The moon can leave the canvas. "
                f"The furthest pixel is {reach} mathematical units from the origin, "
                f"and this canvas only stays visible out to {limit}."
            )

    def _check_colours(self):
        bodies = (self.background, self.sun_colour, self.planet_colour, self.moon_colour)
        if len(set(bodies)) != len(bodies):
            raise ValueError(
                "background, sun_colour, planet_colour and moon_colour must all be different."
            )
        pairs = (
            ("sun_outline", self.sun_outline, self.sun_colour),
            ("planet_outline", self.planet_outline, self.planet_colour),
            ("moon_outline", self.moon_outline, self.moon_colour),
        )
        for name, outline, fill in pairs:
            if outline == fill or outline == self.background:
                raise ValueError(
                    f"{name} must differ from both its fill colour and the background."
                )
        if self.draw_orbits and (
            self.orbit_colour == self.background or self.moon_orbit_colour == self.background
        ):
            raise ValueError("Orbit colours must differ from the background.")

    def with_total_frames(self, total_frames):
        """Return a copy that keeps the same revolutions over a new frame count."""
        planet_turns = self.planet_angular_speed * self.total_frames / _FULL_TURN
        moon_turns = self.moon_angular_speed * self.total_frames / _FULL_TURN
        return SolarSystemConfig(
            width=self.width,
            height=self.height,
            sun_centre=self.sun_centre,
            sun_radius=self.sun_radius,
            planet_orbit_radius=self.planet_orbit_radius,
            planet_radius=self.planet_radius,
            moon_orbit_radius=self.moon_orbit_radius,
            moon_radius=self.moon_radius,
            planet_angular_speed=(_FULL_TURN * planet_turns) / total_frames,
            moon_angular_speed=(_FULL_TURN * moon_turns) / total_frames,
            total_frames=total_frames,
            background=self.background,
            sun_colour=self.sun_colour,
            sun_outline=self.sun_outline,
            planet_colour=self.planet_colour,
            planet_outline=self.planet_outline,
            moon_colour=self.moon_colour,
            moon_outline=self.moon_outline,
            orbit_colour=self.orbit_colour,
            moon_orbit_colour=self.moon_orbit_colour,
            draw_orbits=self.draw_orbits,
        )


class FrameGeometry:
    """Matrices and world positions for one animation frame.

    ``sun``, ``planet`` and ``moon`` are exact mathematical coordinates.
    They are not rounded. The renderer rounds them when it calls Task 2,
    because the ellipse and fill routines require integer centres.
    """

    def __init__(
        self,
        frame_index,
        planet_angle,
        moon_angle,
        planet_matrix,
        moon_matrix,
        sun,
        planet,
        moon,
    ):
        self.frame_index = frame_index
        self.planet_angle = planet_angle
        self.moon_angle = moon_angle
        self.planet_matrix = planet_matrix
        self.moon_matrix = moon_matrix
        self.sun = sun
        self.planet = planet
        self.moon = moon


def planet_transform(sun_centre, planet_orbit_radius, planet_angle):
    """Return ``T(cx, cy) * R(planet_angle) * T(planet_orbit_radius, 0)``.

    Applied to the planet's local origin, the rightmost translation places
    the planet on the positive x-axis, the rotation swings that point about
    the origin, and the leftmost translation moves the orbit onto the sun.
    ``planet_angle`` is in radians. Zero keeps the planet on the positive
    x-axis relative to the sun.
    """
    cx, cy = sun_centre
    local_orbit = translation_matrix(planet_orbit_radius, 0.0)
    spun = matrix_multiply(rotation_matrix(planet_angle), local_orbit)
    return matrix_multiply(translation_matrix(cx, cy), spun)


def moon_transform(planet_matrix, moon_angle, moon_orbit_radius):
    """Return ``M_planet * R(moon_angle) * T(moon_orbit_radius, 0)``.

    The moon's orbit is on the right, so it is applied first, in the
    planet's local frame. ``planet_matrix`` is on the left, so the moon
    then inherits the planet's revolution about the sun. The moon is not
    given its own translation from the sun.
    """
    local_orbit = translation_matrix(moon_orbit_radius, 0.0)
    spun = matrix_multiply(rotation_matrix(moon_angle), local_orbit)
    return matrix_multiply(planet_matrix, spun)


def position_of_body(matrix):
    """Return the world position of a body's local origin."""
    return apply_transform(matrix, (0.0, 0.0))


def frame_angles(config, frame_index):
    """Return ``(planet_angle, moon_angle)`` in radians for a 0-based frame."""
    if isinstance(frame_index, bool) or not isinstance(frame_index, int):
        raise TypeError("frame_index must be an integer.")
    if frame_index < 0 or frame_index >= config.total_frames:
        raise ValueError(
            f"frame_index must be from 0 to {config.total_frames - 1}, got {frame_index}."
        )
    return (
        config.planet_angular_speed * frame_index,
        config.moon_angular_speed * frame_index,
    )


def frame_geometry(config, frame_index):
    """Build the planet and moon matrices for one frame and locate each body.

    The moon matrix is the planet matrix times the moon's local orbit.
    Both positions come from applying those matrices to ``(0, 0)``.
    """
    planet_angle, moon_angle = frame_angles(config, frame_index)
    planet_matrix = planet_transform(
        config.sun_centre,
        config.planet_orbit_radius,
        planet_angle,
    )
    moon_matrix = moon_transform(
        planet_matrix,
        moon_angle,
        config.moon_orbit_radius,
    )
    return FrameGeometry(
        frame_index,
        planet_angle,
        moon_angle,
        planet_matrix,
        moon_matrix,
        (config.sun_centre[0], config.sun_centre[1]),
        position_of_body(planet_matrix),
        position_of_body(moon_matrix),
    )
