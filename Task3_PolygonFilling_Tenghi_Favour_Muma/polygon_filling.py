"""
Task 3 — Polygon Filling
=========================

This module implements a scan‑line polygon filler that works with the
shared :class:`Canvas` class from Task 1.  The canvas uses
mathematical coordinates where *y* increases upwards, as required by the
assignment.

Key features
------------
* **Scan‑line algorithm** with an Edge Table (ET) and an Active Edge Table (AET).
* Support for both the *even‑odd* and the *non‑zero winding* fill rules.
* Three fill patterns – solid, checkerboard and diagonal – that are applied
  during the scan‑line pass.
* A non‑recursive, stack‑based seed‑fill routine that can be used for
  arbitrary shapes.
* The polygon outline is drawn with the Bresenham line algorithm from
  Task 1, ensuring that all drawing is done via :py:meth:`Canvas.set_pixel`.

All rendering is performed on the :class:`Canvas` instance and the final
image is saved as a PNG file.  No Pillow drawing primitives are used –
this satisfies the "no built‑in drawing" requirement.
"""

from math import sin, cos, radians

# Import the shared tools from Task 1
from bresenham import bresenham_line
from canvas import Canvas

# ---------------------------------------------------------------------------
# Helper functions for edge table construction
# ---------------------------------------------------------------------------

def build_edge_table(vertices):
    """Return an Edge Table mapping y_min to a list of edges.

    Each edge record is a dictionary with the following keys:
    * ``y_max``   – the maximum y of the edge (exclusive)
    * ``x``       – current x intersection (starts at x_at_ymin)
    * ``slope``   – dx/dy for the edge (used to step x each scan‑line)
    * ``direction`` – +1 for an upward edge, -1 for a downward edge
    """
    et = {}
    n = len(vertices)
    for i in range(n):
        x0, y0 = vertices[i]
        x1, y1 = vertices[(i + 1) % n]
        # Skip horizontal edges – they never contribute to AET
        if y0 == y1:
            continue
        # Normalise so that y0 < y1
        if y0 < y1:
            y_min, y_max = y0, y1
            x_at_ymin = x0
            direction = 1  # upward
        else:
            y_min, y_max = y1, y0
            x_at_ymin = x1
            direction = -1  # downward
        dx = x1 - x0
        dy = y1 - y0
        slope = dx / dy  # dx/dy – how x changes per scan‑line
        edge = {
            "y_max": y_max,
            "x": float(x_at_ymin),
            "slope": slope,
            "direction": direction,
        }
        et.setdefault(y_min, []).append(edge)
    # Sort each bucket by current x for deterministic AET ordering
    for bucket in et.values():
        bucket.sort(key=lambda e: e["x"])
    return et

# ---------------------------------------------------------------------------
# Scan‑line fill implementation
# ---------------------------------------------------------------------------

def scanline_fill(canvas, vertices, pattern="solid", fill_rule="even_odd",
                   pattern_size=8, colour=(0, 0, 0), bg_colour=(255, 255, 255)):
    """Return a list of pixel coordinates that should be coloured.

    Parameters
    ----------
    canvas : :class:`Canvas`
        Canvas used for coordinate conversion and bounds checking.
    vertices : list of (x, y)
        Polygon vertices in mathematical coordinates.
    pattern : str
        One of ``"solid"``, ``"checkerboard"`` or ``"diagonal"``.
    fill_rule : str
        ``"even_odd"`` or ``"nonzero_winding"``.
    pattern_size : int
        Tile size for checkerboard/diagonal patterns.
    colour : tuple
        RGB colour to use for the fill.
    bg_colour : tuple
        Background colour (used only for pattern contrast).

    Returns
    -------
    list of (x, y)
        The set of pixels that should be coloured.
    """
    if len(vertices) < 3:
        return []

    et = build_edge_table(vertices)
    if not et:
        return []

    y_min = min(et.keys())
    y_max = max(edge["y_max"] for bucket in et.values() for edge in bucket)

    aet = []  # Active Edge Table – list of edges
    filled_points = []

    for y in range(y_min, y_max + 1):
        # 1. Add edges that start at this scan‑line
        if y in et:
            aet.extend(et[y])
        # 2. Remove edges whose maximum y has been passed
        aet = [e for e in aet if e["y_max"] > y]
        # 3. Sort AET by current x value
        aet.sort(key=lambda e: e["x"])

        # Extract intersection x values and directions
        xs = [int(round(e["x"])) for e in aet]
        directions = [e["direction"] for e in aet]

        if fill_rule == "nonzero_winding":
            # Apply the non‑zero winding rule
            winding = 0
            inside = False
            start_x = None
            for i, x in enumerate(xs):
                winding += directions[i]
                if winding != 0 and not inside:
                    # Entered interior
                    inside = True
                    start_x = x
                elif winding == 0 and inside:
                    # Exited interior – fill span [start_x, x-1]
                    for px in range(start_x, x):
                        if _apply_pattern(px, y, pattern, pattern_size, bg_colour):
                            filled_points.append((px, y))
                    inside = False
        else:  # even‑odd rule – simply pair intersections
            for i in range(0, len(xs) - 1, 2):
                x_start = xs[i]
                x_end = xs[i + 1]
                for px in range(x_start, x_end + 1):
                    if _apply_pattern(px, y, pattern, pattern_size, bg_colour):
                        filled_points.append((px, y))

        # 4. Move each edge's x intersection to the next scan‑line
        for e in aet:
            e["x"] += e["slope"]

    return filled_points

# ---------------------------------------------------------------------------
# Pattern helper
# ---------------------------------------------------------------------------

def _apply_pattern(x, y, pattern, pattern_size, bg_colour):
    """Return True if the pixel at (x, y) should be coloured for the pattern.

    The background colour is used to create contrast for checkerboard and
    diagonal patterns when the canvas background is not white.
    """
    if pattern == "solid":
        return True
    if pattern == "checkerboard":
        return ((x // pattern_size) + (y // pattern_size)) % 2 == 0
    if pattern == "diagonal":
        return (x + y) % pattern_size < pattern_size // 2
    return True

# ---------------------------------------------------------------------------
# Non‑recursive seed‑fill (stack based)
# ---------------------------------------------------------------------------

def seed_fill_non_recursive(seed_x, seed_y, boundary_colour, fill_colour,
                              canvas, get_pixel, set_pixel):
    """Stack‑based flood fill starting from (seed_x, seed_y).

    Parameters
    ----------
    seed_x, seed_y : int
        Starting pixel (mathematical coordinates).
    boundary_colour : tuple
        RGB colour that acts as the boundary.
    fill_colour : tuple
        RGB colour to fill with.
    canvas : :class:`Canvas`
        Canvas used for bounds checking.
    get_pixel, set_pixel : callables
        Functions that read/write pixels on the canvas.
    """
    filled = []
    stack = [(seed_x, seed_y)]

    while stack:
        x, y = stack.pop()
        if not (0 <= x < canvas.width and 0 <= y < canvas.height):
            continue
        current = get_pixel(x, y)
        if current is None or current == boundary_colour or current == fill_colour:
            continue
        set_pixel(x, y, fill_colour)
        filled.append((x, y))
        # Push neighbours
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            stack.append((x + dx, y + dy))
    return filled

# ---------------------------------------------------------------------------
# Polygon outline drawing using Bresenham
# ---------------------------------------------------------------------------

def draw_polygon_outline(canvas, vertices, colour=(0, 0, 0)):
    """Draw the polygon outline on the canvas using Bresenham lines."""
    n = len(vertices)
    for i in range(n):
        x0, y0 = vertices[i]
        x1, y1 = vertices[(i + 1) % n]
        bresenham_line(canvas, x0, y0, x1, y1, colour=colour, plot=True)

# ---------------------------------------------------------------------------
# Main demonstration
# ---------------------------------------------------------------------------

def main():
    # Canvas dimensions
    width, height = 600, 600
    canvas = Canvas(width, height, background=(255, 255, 255))

    # Five‑pointed star – use the same geometry as the original assignment
    cx, cy = width // 2, height // 2
    outer_radius = 200
    # Inner radius using the golden ratio approximation
    inner_radius = int(outer_radius * 0.382)

    def star_vertices(cx, cy, outer, inner):
        verts = []
        for i in range(10):
            angle = radians(-90 + i * 36)
            r = outer if i % 2 == 0 else inner
            x = int(round(cx + r * cos(angle)))
            y = int(round(cy + r * sin(angle)))
            verts.append((x, y))
        return verts

    star = star_vertices(cx, cy, outer_radius, inner_radius)

    # ------------------------------------------------------------------
    # 1. Solid fill
    # ------------------------------------------------------------------
    solid_pts = scanline_fill(canvas, star, pattern="solid",
                              fill_rule="even_odd", colour=(30, 144, 255))
    for x, y in solid_pts:
        canvas.set_pixel(x, y, (30, 144, 255))
    draw_polygon_outline(canvas, star, colour=(0, 0, 0))
    canvas.save_canvas("star_solid.png")
    canvas.display_canvas()
    print("[OK] star_solid.png")

    # ------------------------------------------------------------------
    # 2. Checkerboard fill
    # ------------------------------------------------------------------
    canvas.clear_canvas()
    checker_pts = scanline_fill(canvas, star, pattern="checkerboard",
                                fill_rule="even_odd", pattern_size=16,
                                colour=(46, 139, 87), bg_colour=(240, 240, 240))
    for x, y in checker_pts:
        canvas.set_pixel(x, y, (46, 139, 87))
    draw_polygon_outline(canvas, star, colour=(0, 0, 0))
    canvas.save_canvas("star_checkerboard.png")
    canvas.display_canvas()
    print("[OK] star_checkerboard.png")

    # ------------------------------------------------------------------
    # 3. Diagonal fill
    # ------------------------------------------------------------------
    canvas.clear_canvas()
    diag_pts = scanline_fill(canvas, star, pattern="diagonal",
                             fill_rule="even_odd", pattern_size=16,
                             colour=(178, 34, 34))
    for x, y in diag_pts:
        canvas.set_pixel(x, y, (178, 34, 34))
    draw_polygon_outline(canvas, star, colour=(0, 0, 0))
    canvas.save_canvas("star_diagonal.png")
    canvas.display_canvas()
    print("[OK] star_diagonal.png")

    # ------------------------------------------------------------------
    # 4. Non‑recursive seed‑fill demo (non‑zero winding rule)
    # ------------------------------------------------------------------
    canvas.clear_canvas()
    # Draw the star outline first – it will act as the boundary
    draw_polygon_outline(canvas, star, colour=(0, 0, 0))
    # Define helper functions that use the shared Canvas
    def get_pixel(x, y):
        return canvas.get_pixel(x, y)
    def set_pixel(x, y, color):
        canvas.set_pixel(x, y, color)
    boundary_rgb = (0, 0, 0)
    fill_rgb = (153, 50, 204)  # purple
    seed_pts = seed_fill_non_recursive(cx, cy, boundary_rgb, fill_rgb,
                                       canvas, get_pixel, set_pixel)
    canvas.save_canvas("star_seed_fill.png")
    canvas.display_canvas()
    print("[OK] star_seed_fill.png")

    print("\nAll output PNGs saved in the current directory.")


if __name__ == "__main__":
    main()
