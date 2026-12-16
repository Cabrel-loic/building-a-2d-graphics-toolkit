"""Ellipse rotation and atom illustration using Task 1 and Task 4."""

import math

from Task4.transformations import (
    apply_transform_to_points,
    matrix_multiply,
    rotation_matrix,
    translation_matrix,
)
from .ellipse import calculate_midpoint_ellipse


def _round_pixel(value):
    """Round to nearest integer, with exact halves away from zero."""
    if value >= 0:
        return math.floor(value + 0.5)
    return math.ceil(value - 0.5)


def rotate_ellipse_points(points, angle, centre):
    """Rotate integer ellipse points around a common centre using Task 4 matrices."""
    cx, cy = centre
    move_back = translation_matrix(cx, cy)
    rotate = rotation_matrix(angle, degrees=True)
    move_out = translation_matrix(-cx, -cy)
    matrix = matrix_multiply(move_back, matrix_multiply(rotate, move_out))
    transformed = apply_transform_to_points(matrix, list(points))
    return [(_round_pixel(x), _round_pixel(y)) for x, y in transformed]


def plot_rotated_ellipse(canvas, points, angle, centre, colour):
    """Rotate points and plot each unique integer pixel through the canvas."""
    rotated = rotate_ellipse_points(points, angle, centre)
    seen = set()
    for x, y in rotated:
        if (x, y) not in seen:
            seen.add((x, y))
            canvas.set_pixel(x, y, colour)
    return rotated


def fill_circle(canvas, cx, cy, radius, colour=(20, 20, 20)):
    """Fill a circle manually using the integer circle inclusion equation."""
    if isinstance(radius, bool) or not isinstance(radius, int):
        raise TypeError("radius must be an integer.")
    if radius < 0:
        raise ValueError("radius must be non-negative.")
    if not isinstance(cx, int) or isinstance(cx, bool):
        raise TypeError("cx must be an integer.")
    if not isinstance(cy, int) or isinstance(cy, bool):
        raise TypeError("cy must be an integer.")

    filled = []
    radius2 = radius * radius
    for x in range(cx - radius, cx + radius + 1):
        for y in range(cy - radius, cy + radius + 1):
            dx = x - cx
            dy = y - cy
            if dx * dx + dy * dy <= radius2:
                if canvas.set_pixel(x, y, colour):
                    filled.append((x, y))
    return filled


def draw_atom(canvas, cx, cy, rx, ry, nucleus_radius,
              orbit_colours=None, nucleus_colour=(20, 20, 20)):
    """Draw 0, 60 and 120 degree ellipses and a filled nucleus."""
    if orbit_colours is None:
        orbit_colours = (
            (220, 40, 40),
            (30, 140, 70),
            (40, 70, 190),
        )
    if len(orbit_colours) != 3:
        raise ValueError("orbit_colours must contain exactly three RGB colours.")

    original = calculate_midpoint_ellipse(cx, cy, rx, ry)
    for angle, colour in zip((0, 60, 120), orbit_colours):
        plot_rotated_ellipse(canvas, original, angle, (cx, cy), colour)

    nucleus = fill_circle(canvas, cx, cy, nucleus_radius, nucleus_colour)
    return {
        "original": original,
        "orbits": [
            rotate_ellipse_points(original, angle, (cx, cy))
            for angle in (0, 60, 120)
        ],
        "nucleus": nucleus,
    }
