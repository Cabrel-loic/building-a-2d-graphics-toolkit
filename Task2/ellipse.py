"""Midpoint ellipse rasterization using the shared Task 1 canvas."""

from collections.abc import Sequence


class EllipseResult(list):
    """Complete symmetric ellipse points plus algorithm diagnostics."""

    def __init__(self, complete_points, initial_point, region1, region2,
                 initial_p1, initial_p2):
        super().__init__(complete_points)
        self.initial_point = initial_point
        self.region1 = region1
        self.region2 = region2
        self.initial_p1 = initial_p1
        self.initial_p2 = initial_p2


def _validate_positive_integer(value, name):
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an integer.")
    if value <= 0:
        raise ValueError(f"{name} must be a positive integer.")
    return value


def _validate_integer(value, name):
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an integer.")
    return value


def calculate_midpoint_ellipse(xc, yc, rx, ry):
    """Calculate the complete ellipse boundary without drawing or using Pillow."""
    xc = _validate_integer(xc, "xc")
    yc = _validate_integer(yc, "yc")
    rx = _validate_positive_integer(rx, "rx")
    ry = _validate_positive_integer(ry, "ry")

    rx2 = rx * rx
    ry2 = ry * ry

    x = 0
    y = ry
    dx = 2 * ry2 * x
    dy = 2 * rx2 * y

    # Use quarter-units for exact integer arithmetic.
    p1 = 4 * ry2 - 4 * rx2 * ry + rx2
    initial_p1 = p1 / 4
    first_quadrant = [(0, ry)]
    region1 = []
    region2 = []

    while dx < dy:
        x += 1
        dx = 2 * ry2 * x
        if p1 < 0:
            p1 = p1 + 4 * ry2 * (2 * x + 1)
        else:
            p1 = p1 + 4 * ry2 * (2 * x + 1) - 8 * rx2 * y + 4 * rx2
            y -= 1
            dy = 2 * rx2 * y
        region1.append((x, y))
        first_quadrant.append((x, y))

    p2 = ry2 * (2 * x + 1) * (2 * x + 1)
    p2 += 4 * rx2 * (y - 1) * (y - 1)
    p2 -= 4 * rx2 * ry2
    initial_p2 = p2 / 4

    first_region2 = True
    while y >= 0:
        if first_region2:
            first_region2 = False
            if p2 < 0:
                x += 1
                p2 += 8 * ry2 * x
            y -= 1
            p2 += 4 * rx2 * (-2 * y + 1)
            if y >= 0:
                region2.append((x, y))
                first_quadrant.append((x, y))
            continue
        if p2 >= 0:
            y -= 1
            if y >= 0:
                p2 += 4 * rx2 * (-2 * y + 1)
        else:
            x += 1
            dx = 2 * ry2 * x
            p2 += 8 * ry2 * x
        if y >= 0:
            region2.append((x, y))
            first_quadrant.append((x, y))

    complete = []
    seen = set()
    for xq, yq in first_quadrant:
        symmetry = (
            (xc + xq, yc + yq),
            (xc - xq, yc + yq),
            (xc + xq, yc - yq),
            (xc - xq, yc - yq),
        )
        for point in symmetry:
            if point not in seen:
                seen.add(point)
                complete.append(point)
    if rx == ry:
        extra = []
        for xq, yq in complete:
            for point in (
                (xc + (yq - yc), yc + (xq - xc)),
                (xc - (yq - yc), yc + (xq - xc)),
                (xc + (yq - yc), yc - (xq - xc)),
                (xc - (yq - yc), yc - (xq - xc)),
            ):
                if point not in seen:
                    seen.add(point)
                    extra.append(point)
        complete.extend(extra)

    if not isinstance(initial_p1, int):
        initial_p1 = int(initial_p1)
    return EllipseResult(
        complete,
        (xc, yc + ry),
        region1,
        region2,
        initial_p1,
        initial_p2,
    )


def midpoint_ellipse(canvas, xc, yc, rx, ry, colour=(0, 0, 0), plot=True):
    """Draw an ellipse with the midpoint algorithm through Canvas.set_pixel."""
    result = calculate_midpoint_ellipse(xc, yc, rx, ry)
    if plot:
        for x, y in result:
            canvas.set_pixel(x, y, colour)
    return result
