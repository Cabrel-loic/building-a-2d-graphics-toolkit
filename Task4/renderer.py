"""Draw one solar-system frame with the group's canvas, ellipse and fill.

Task 1 supplies the pixel canvas. Task 2 supplies ``fill_circle`` and
``midpoint_ellipse``. Centres calculated by the hierarchical matrices are
rounded to integers here, because those Task 2 functions require integers.
This module does not contain another ellipse or circle algorithm, and it
does not call a library shape primitive.
"""

import math

from Task1.shared_canvas import Canvas
from Task2.atom import fill_circle
from Task2.ellipse import midpoint_ellipse

from Task4.solar_system import canvas_origin, frame_geometry


def round_pixel(value):
    """Round to the nearest integer, with ties away from zero.

    Task 2 asks for integer centres. A coordinate of 0.5 becomes 1, and
    -0.5 becomes -1, so the drawn body stays on the side the matrix produced.
    """
    if value >= 0:
        return math.floor(value + 0.5)
    return math.ceil(value - 0.5)


def raster_centre(point):
    """Return the integer pixel used to draw a mathematical point."""
    return round_pixel(point[0]), round_pixel(point[1])


def image_coordinate(config, x, y):
    """Match ``Canvas.convert_coordinates`` for the centred origin."""
    origin_x, origin_y = canvas_origin(config.width, config.height)
    return origin_x + int(x), origin_y - int(y)


def create_canvas(config):
    """Create a Task 1 canvas whose mathematical origin is the image centre."""
    origin_x, origin_y = canvas_origin(config.width, config.height)
    return Canvas(
        config.width,
        config.height,
        background=config.background,
        origin_x=origin_x,
        origin_y=origin_y,
    )


class RenderedFrame:
    """One drawn frame, including the integer centres that were plotted."""

    def __init__(self, geometry, sun_pixel, planet_pixel, moon_pixel):
        self.geometry = geometry
        self.sun_pixel = sun_pixel
        self.planet_pixel = planet_pixel
        self.moon_pixel = moon_pixel


def _draw_disk(canvas, centre, radius, fill, outline):
    """Fill a disk, then trace its boundary with the midpoint ellipse.

    Equal radii make the ellipse a circle. The outline is drawn after the
    fill so the boundary stays visible on top of the interior.
    """
    cx, cy = raster_centre(centre)
    fill_circle(canvas, cx, cy, radius, fill)
    midpoint_ellipse(canvas, cx, cy, radius, radius, outline)
    return cx, cy


def _draw_orbit(canvas, centre, radius, colour):
    """Draw a circular orbit with the midpoint ellipse and equal radii."""
    cx, cy = raster_centre(centre)
    midpoint_ellipse(canvas, cx, cy, radius, radius, colour)


def render_frame(canvas, config, frame_index):
    """Draw the sun, the planet and the moon for one frame.

    Orbital paths are midpoint ellipses. The planet's path is centred on
    the sun. The moon's path is centred on the planet, so it travels with
    the planet. Body positions come only from ``frame_geometry``.
    """
    geometry = frame_geometry(config, frame_index)
    if config.draw_orbits:
        _draw_orbit(
            canvas,
            geometry.sun,
            config.planet_orbit_radius,
            config.orbit_colour,
        )
        _draw_orbit(
            canvas,
            geometry.planet,
            config.moon_orbit_radius,
            config.moon_orbit_colour,
        )

    sun_pixel = _draw_disk(
        canvas,
        geometry.sun,
        config.sun_radius,
        config.sun_colour,
        config.sun_outline,
    )
    planet_pixel = _draw_disk(
        canvas,
        geometry.planet,
        config.planet_radius,
        config.planet_colour,
        config.planet_outline,
    )
    moon_pixel = _draw_disk(
        canvas,
        geometry.moon,
        config.moon_radius,
        config.moon_colour,
        config.moon_outline,
    )
    return RenderedFrame(geometry, sun_pixel, planet_pixel, moon_pixel)
