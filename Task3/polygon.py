"""ET/AET polygon filling and span-based seed filling."""

import math
from collections import defaultdict
from collections.abc import Sequence

from Task1.bresenham import bresenham_line


def _validate_integer(value, name):
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an integer.")
    return value


def _validate_vertices(vertices):
    if isinstance(vertices, (str, bytes)) or not isinstance(vertices, Sequence):
        raise TypeError("vertices must be a sequence of (x, y) points.")
    if len(vertices) < 3:
        raise ValueError("A polygon requires at least three vertices.")

    result = []
    for index, vertex in enumerate(vertices):
        if isinstance(vertex, (str, bytes)) or not isinstance(vertex, Sequence) or len(vertex) != 2:
            raise TypeError(f"vertices[{index}] must be an (x, y) point.")
        x = _validate_integer(vertex[0], f"vertices[{index}] x")
        y = _validate_integer(vertex[1], f"vertices[{index}] y")
        result.append((x, y))
    return result


def make_edge(y_min, y_max, x_at_ymin, slope_inverse):
    """Create an edge table record as [y_max, x, inverse_slope, direction]."""
    return [y_max, float(x_at_ymin), float(slope_inverse), 1 if y_max > y_min else -1]


def build_edge_table(vertices):
    """Build a y-bucketed Edge Table from integer polygon vertices."""
    vertices = _validate_vertices(vertices)
    edge_table = defaultdict(list)

    for index, (x0, y0) in enumerate(vertices):
        x1, y1 = vertices[(index + 1) % len(vertices)]
        if y0 == y1:
            continue

        if y0 < y1:
            y_min, y_max = y0, y1
            x_at_ymin = x0
            dx = x1 - x0
            dy = y1 - y0
            direction = 1
        else:
            y_min, y_max = y1, y0
            x_at_ymin = x1
            dx = x0 - x1
            dy = y0 - y1
            direction = -1

        edge = [y_max, float(x_at_ymin), dx / dy, direction]
        edge_table[y_min].append(edge)

    for bucket in edge_table.values():
        bucket.sort(key=lambda edge: (edge[1], edge[2], edge[3]))
    return edge_table


def _even_odd_intersection_spans(aet, y):
    del y
    intersections = sorted(round(edge[1]) for edge in aet)
    spans = []
    for index in range(0, len(intersections) - 1, 2):
        spans.append((intersections[index], intersections[index + 1]))
    return spans


def _nonzero_winding_spans(aet, y):
    del y
    crossings = []
    for edge in aet:
        x = round(edge[1])
        crossings.append((x, edge[3]))
    crossings.sort(key=lambda crossing: (crossing[0], crossing[1]))

    winding = 0
    inside_start = None
    spans = []
    for x, direction in crossings:
        old_winding = winding
        winding += direction

        if old_winding == 0 and winding != 0:
            inside_start = x
        elif inside_start is not None and winding == 0:
            spans.append((inside_start, x))
            inside_start = None
    return spans


def scanline_fill(
    vertices,
    pattern="solid",
    fill_rule="even_odd",
    pattern_size=8,
):
    """Rasterize an ET/AET polygon and return its integer interior points."""
    vertices = _validate_vertices(vertices)
    if pattern not in ("solid", "checkerboard", "diagonal"):
        raise ValueError("pattern must be 'solid', 'checkerboard', or 'diagonal'.")
    if fill_rule not in ("even_odd", "nonzero_winding"):
        raise ValueError("fill_rule must be 'even_odd' or 'nonzero_winding'.")
    if isinstance(pattern_size, bool) or not isinstance(pattern_size, int) or pattern_size <= 0:
        raise ValueError("pattern_size must be a positive integer.")

    edge_table = build_edge_table(vertices)
    if not edge_table:
        return []

    y_min = min(edge_table)
    y_max = max(edge[0] for bucket in edge_table.values() for edge in bucket)
    active_edges = []
    filled = []

    for y in range(y_min, y_max):
        active_edges.extend(edge_table.get(y, ()))
        active_edges = [edge for edge in active_edges if edge[0] > y]
        active_edges.sort(key=lambda edge: (edge[1], edge[2], edge[3]))

        if fill_rule == "even_odd":
            spans = _even_odd_intersection_spans(active_edges, y)
        else:
            spans = _nonzero_winding_spans(active_edges, y)

        for x_start, x_end in spans:
            for x in range(x_start, x_end + 1):
                if pattern == "solid":
                    filled.append((x, y))
                elif pattern == "checkerboard":
                    if ((x // pattern_size) + (y // pattern_size)) % 2 == 0:
                        filled.append((x, y))
                elif pattern == "diagonal":
                    if (x + y) % pattern_size < pattern_size // 2:
                        filled.append((x, y))

        for edge in active_edges:
            edge[1] += edge[2]

    return filled


def seed_fill_non_recursive(
    canvas,
    seed_x,
    seed_y,
    boundary_color,
    fill_color,
):
    """Fill horizontal spans explicitly from a seed, with seeds above and below."""
    seed_x = _validate_integer(seed_x, "seed_x")
    seed_y = _validate_integer(seed_y, "seed_y")

    width = canvas.width
    height = canvas.height
    origin_x = canvas.origin_x
    origin_y = canvas.origin_y

    if not isinstance(boundary_color, (tuple, list)) or len(boundary_color) != 3:
        raise ValueError("boundary_color must be an RGB tuple.")
    if not isinstance(fill_color, (tuple, list)) or len(fill_color) != 3:
        raise ValueError("fill_color must be an RGB tuple.")

    def get_pixel(x, y):
        return canvas.get_pixel(x, y)

    def set_pixel(x, y, colour):
        canvas.set_pixel(x, y, colour)

    filled = []
    stack = [(seed_x, seed_y)]

    while stack:
        x, y = stack.pop()
        if y < origin_y - (height - 1) or y > origin_y:
            continue
        if x < -origin_x or x > width - 1 - origin_x:
            continue

        current = get_pixel(x, y)
        if current == boundary_color or current == fill_color:
            continue

        x_left = x
        while x_left >= -origin_x:
            pixel = get_pixel(x_left, y)
            if pixel == boundary_color or pixel == fill_color:
                break
            x_left -= 1
        x_left += 1

        x_right = x
        while x_right <= width - 1 - origin_x:
            pixel = get_pixel(x_right, y)
            if pixel == boundary_color or pixel == fill_color:
                break
            x_right += 1
        x_right -= 1

        span_changed = False
        for xx in range(x_left, x_right + 1):
            set_pixel(xx, y, fill_color)
            filled.append((xx, y))
            span_changed = True

        if not span_changed:
            continue

        for yy in (y - 1, y + 1):
            xx = x_left
            while xx <= x_right:
                while (
                    xx <= x_right
                    and get_pixel(xx, yy) in (boundary_color, fill_color)
                ):
                    xx += 1
                if xx > x_right:
                    break
                stack.append((xx, yy))
                while (
                    xx <= x_right
                    and get_pixel(xx, yy) not in (boundary_color, fill_color)
                ):
                    xx += 1

    del origin_x, origin_y
    return filled


def five_pointed_star(cx, cy, outer_radius, inner_radius=None, rotation_deg=-90):
    """Generate a five-pointed star as integer (x, y) vertices."""
    cx = _validate_integer(cx, "cx")
    cy = _validate_integer(cy, "cy")
    outer_radius = _validate_integer(outer_radius, "outer_radius")
    if outer_radius <= 0:
        raise ValueError("outer_radius must be positive.")
    if inner_radius is None:
        inner_radius = outer_radius * 0.382
    if isinstance(inner_radius, bool) or not isinstance(inner_radius, (int, float)):
        raise TypeError("inner_radius must be a number.")
    if inner_radius <= 0:
        raise ValueError("inner_radius must be positive.")
    if isinstance(rotation_deg, bool) or not isinstance(rotation_deg, (int, float)):
        raise TypeError("rotation_deg must be a number.")

    vertices = []
    for index in range(10):
        angle = math.radians(rotation_deg + index * 36)
        radius = outer_radius if index % 2 == 0 else inner_radius
        x = cx + radius * math.cos(angle)
        y = cy + radius * math.sin(angle)
        vertices.append((round(x), round(y)))
    return vertices


def draw_polygon_outline(canvas, vertices, outline_color=(0, 0, 0), width=1):
    """Draw a polygon outline using the existing Task 1 Bresenham line."""
    vertices = _validate_vertices(vertices)
    if isinstance(width, bool) or not isinstance(width, int) or width <= 0:
        raise ValueError("width must be a positive integer.")
    for index, (x0, y0) in enumerate(vertices):
        x1, y1 = vertices[(index + 1) % len(vertices)]
        line_points = bresenham_line(
            canvas,
            x0,
            y0,
            x1,
            y1,
            outline_color,
            plot=False,
        )
        radius = width // 2
        for px, py in line_points:
            for dx in range(-radius, radius + 1):
                for dy in range(-radius, radius + 1):
                    canvas.set_pixel(px + dx, py + dy, outline_color)
