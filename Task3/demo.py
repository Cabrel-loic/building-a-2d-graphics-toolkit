"""Generate Task 3 polygon-filling demonstrations from the repository root."""

import os
import sys

_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from Task1.shared_canvas import Canvas
from Task3.polygon import (
    draw_polygon_outline,
    five_pointed_star,
    scanline_fill,
    seed_fill_non_recursive,
)


HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "outputs")
WIDTH = 600
HEIGHT = 600


def create_canvas():
    return Canvas(
        WIDTH,
        HEIGHT,
        background=(255, 255, 255),
        origin_x=WIDTH // 2,
        origin_y=HEIGHT // 2,
    )


def render_points(filename, vertices, fill_rule, pattern="solid",
                  pattern_size=16, fill_color=(30, 144, 255)):
    canvas = create_canvas()
    points = scanline_fill(
        vertices,
        pattern=pattern,
        fill_rule=fill_rule,
        pattern_size=pattern_size,
    )
    for x, y in points:
        canvas.set_pixel(x, y, fill_color)
    draw_polygon_outline(canvas, vertices, (0, 0, 0), width=2)
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, filename)
    canvas.save_canvas(path)
    return path


def draw_seed_fill(vertices):
    canvas = create_canvas()
    boundary = (0, 0, 0)
    fill = (153, 50, 204)
    draw_polygon_outline(canvas, vertices, boundary, width=3)
    seed_fill_non_recursive(canvas, 0, 0, boundary, fill)
    draw_polygon_outline(canvas, vertices, boundary, width=3)

    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "star_seed_fill.png")
    canvas.save_canvas(path)
    return path


def main():
    vertices = five_pointed_star(0, 0, 200)
    demos = [
        ("star_solid.png", "even_odd", "solid", 16, (30, 144, 255)),
        ("star_checkerboard.png", "even_odd", "checkerboard", 16, (46, 139, 87)),
        ("star_diagonal.png", "even_odd", "diagonal", 16, (178, 34, 34)),
        ("star_even_odd.png", "even_odd", "solid", 16, (30, 144, 255)),
        ("star_nonzero_winding.png", "nonzero_winding", "solid", 16, (30, 144, 255)),
    ]
    for filename, rule, pattern, size, colour in demos:
        print(render_points(filename, vertices, rule, pattern, size, colour))
    print(draw_seed_fill(vertices))
    print("Saved all Task 3 demonstration images.")


if __name__ == "__main__":
    main()
