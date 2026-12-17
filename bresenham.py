"""
Bresenham line algorithm for all eight octants (integer arithmetic only).
"""


def bresenham_line(canvas, x1, y1, x2, y2, colour=(0, 0, 0), verbose=False, plot=True):
    """Draw a line and return its mathematical pixel coordinates.

    Works in every direction: left/right, up/down, shallow/steep, horizontal,
    vertical, diagonal, and a single-point line.

    The decision parameter is printed when verbose=True.
    Set plot=False to calculate the same pixels without writing them. Dashed,
    dotted and thick lines reuse that list and colour pixels themselves.
    """
    # Ensure pixel coordinates are integers, as required by the assignment.
    values = (x1, y1, x2, y2)
    if any(not isinstance(v, int) for v in values):
        raise TypeError("Bresenham endpoints must be integer coordinates.")

    dx = abs(x2 - x1)
    dy = abs(y2 - y1)

    sx = 1 if x2 > x1 else (-1 if x2 < x1 else 0)
    sy = 1 if y2 > y1 else (-1 if y2 < y1 else 0)

    x, y = x1, y1
    points = []

    def visit(px, py):
        points.append((px, py))
        if plot:
            canvas.set_pixel(px, py, colour)

    visit(x, y)

    # Shallow lines: horizontal movement is the major direction.
    if dx >= dy:
        p = 2 * dy - dx
        if verbose:
            print(f"Initial decision parameter p0 = {p}")

        while x != x2:
            if p >= 0:
                y += sy
                p += 2 * (dy - dx)
            else:
                p += 2 * dy

            x += sx
            visit(x, y)
            if verbose:
                print(f"Pixel ({x}, {y}), decision parameter = {p}")

    # Steep lines: vertical movement is the major direction.
    else:
        p = 2 * dx - dy
        if verbose:
            print(f"Initial decision parameter p0 = {p}")

        while y != y2:
            if p >= 0:
                x += sx
                p += 2 * (dx - dy)
            else:
                p += 2 * dx

            y += sy
            visit(x, y)
            if verbose:
                print(f"Pixel ({x}, {y}), decision parameter = {p}")

    return points
