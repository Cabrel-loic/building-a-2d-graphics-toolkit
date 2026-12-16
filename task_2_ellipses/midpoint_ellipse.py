"""Midpoint ellipse and circle drawing (Task 2, parts 1 and 2).

The algorithm uses two regions and four-way symmetry. Pixels are written one
at a time through the shared Canvas from Task 1. No built-in shape drawing
functions are used.
"""

import sys
from pathlib import Path

# Reuse the shared canvas from the project-level shared folder.
_PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from shared import Canvas  # noqa: E402


def midpoint_ellipse(canvas, xc, yc, r, r_y, colour=(0, 0, 0), verbose=False):
    """Draw an ellipse with centre (xc, yc), radius r along x and r_y along y.

    The ellipse is split into two regions at the point where the tangent
    slope is -1. Region 1 steps mainly in x; region 2 steps mainly in y.
    Each calculated point is reflected into all four quadrants.

    Returns the unique plotted pixels in drawing order.
    """
    values = (xc, yc, r, r_y)
    if any(not isinstance(value, int) for value in values):
        raise TypeError("Centre and radii must be integer values.")
    if r <= 0 or r_y <= 0:
        raise ValueError("Radii must be positive integers.")

    r2 = r * r
    ry2 = r_y * r_y
    points = []
    seen = set()

    def plot(x, y):
        """Plot (x, y) and its reflections about the centre."""
        symmetric_points = (
            (xc + x, yc + y),
            (xc - x, yc + y),
            (xc + x, yc - y),
            (xc - x, yc - y),
        )
        for px, py in symmetric_points:
            canvas.set_pixel(px, py, colour)
            if (px, py) not in seen:
                seen.add((px, py))
                points.append((px, py))

    x = 0
    y = r_y
    p1 = ry2 - r2 * r_y + 0.25 * r2

    if verbose:
        print("Region 1")
        print(f"p1 = {p1:g}")
        print(f"  ({x}, {y}), p1 = {p1:g}")

    plot(x, y)

    # Region 1: the ellipse is flatter here, so x is the main direction.
    while 2 * ry2 * x < 2 * r2 * y:
        if p1 < 0:
            x += 1
            p1 += 2 * ry2 * x + ry2
        else:
            x += 1
            y -= 1
            p1 += 2 * ry2 * x - 2 * r2 * y + ry2

        plot(x, y)
        if verbose:
            print(f"  ({x}, {y}), p1 = {p1:g}")

    # Region 2: the ellipse is steeper here, so y is the main direction.
    p2 = ry2 * (x + 0.5) ** 2 + r2 * (y - 1) ** 2 - r2 * ry2
    if verbose:
        print("Region 2")
        print(f"p2 = {p2:g}")

    while y > 0:
        if p2 > 0:
            y -= 1
            p2 += r2 - 2 * r2 * y
        else:
            x += 1
            y -= 1
            p2 += 2 * ry2 * x - 2 * r2 * y + r2

        plot(x, y)
        if verbose:
            print(f"  ({x}, {y}), p2 = {p2:g}")

    # A very flat ellipse can reach y = 0 in region 1 before x = r.
    # Plot the remaining horizontal axis pixels so the outline is closed.
    while y == 0 and x < r:
        x += 1
        plot(x, 0)
        if verbose:
            print(f"  ({x}, {y}), axis completion")

    return points


def midpoint_circle(canvas, xc, yc, radius, colour=(0, 0, 0), verbose=False):
    """Draw a circle by calling the ellipse algorithm with r = r_y."""
    return midpoint_ellipse(
        canvas, xc, yc, radius, radius, colour=colour, verbose=verbose
    )


__all__ = ["Canvas", "midpoint_ellipse", "midpoint_circle"]
