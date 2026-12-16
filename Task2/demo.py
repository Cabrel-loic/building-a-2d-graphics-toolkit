"""Generate the Task 2 ellipse, circle, rotation and atom demonstrations."""

import os
import sys

_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from Task1.shared_canvas import Canvas
from Task2.atom import draw_atom, plot_rotated_ellipse
from Task2.ellipse import calculate_midpoint_ellipse, midpoint_ellipse


HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "outputs")


def save(canvas, name):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name)
    canvas.save_canvas(path)
    print(path)


def ellipse_demo():
    canvas = Canvas(700, 700, background=(248, 249, 252),
                    origin_x=350, origin_y=350)
    midpoint_ellipse(canvas, 0, 0, 20, 10, (180, 40, 40))
    save(canvas, "ellipse_demo.png")


def circle_demo():
    canvas = Canvas(700, 700, background=(248, 249, 252),
                    origin_x=350, origin_y=350)
    midpoint_ellipse(canvas, -180, 0, 10, 10, (180, 40, 40))
    midpoint_ellipse(canvas, 180, 0, 20, 20, (40, 120, 180))
    save(canvas, "circle_demo.png")


def lecturer_demo():
    canvas = Canvas(500, 500, background=(248, 249, 252),
                    origin_x=250, origin_y=250)
    points = midpoint_ellipse(canvas, 0, 0, 8, 6, (220, 40, 40))
    for x, y in points:
        canvas.set_pixel(x, y, (220, 40, 40))
    save(canvas, "lecturer_test_ellipse.png")


def rotated_demo():
    centre = (0, 0)
    original = calculate_midpoint_ellipse(*centre, 20, 10)
    for angle, name, colour in (
        (0, "ellipse_0_degrees.png", (220, 40, 40)),
        (60, "ellipse_60_degrees.png", (30, 140, 70)),
        (120, "ellipse_120_degrees.png", (40, 70, 190)),
    ):
        canvas = Canvas(700, 700, background=(248, 249, 252),
                        origin_x=350, origin_y=350)
        plot_rotated_ellipse(canvas, original, angle, centre, colour)
        save(canvas, name)


def atom_demo():
    canvas = Canvas(700, 700, background=(248, 249, 252),
                    origin_x=350, origin_y=350)
    draw_atom(canvas, 0, 0, 20, 10, nucleus_radius=5)
    save(canvas, "atom.png")


def main():
    ellipse_demo()
    circle_demo()
    lecturer_demo()
    rotated_demo()
    atom_demo()
    print("Saved all Task 2 demonstration images.")


if __name__ == "__main__":
    main()
