"""Generate the Task 1 demonstration images. Run: python demo.py

Images are written to outputs/ and no window is opened.
"""

import os

from bresenham import bresenham_line
from graph_paper import save_graph_paper
from line_styles import draw_dashed_line, draw_dotted_line, draw_thick_line
from shared_canvas import Canvas


HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "outputs")

WIDTH_1 = (35, 35, 35)
WIDTH_3 = (18, 72, 150)
WIDTH_5 = (165, 32, 42)
GREEN = (20, 125, 75)
PURPLE = (120, 50, 160)
ORANGE = (180, 95, 20)
TEAL = (16, 120, 140)


def save(canvas, name):
    path = os.path.join(OUT, name)
    canvas.save_canvas(path)
    print(path)
    return path


def mark(canvas, x, y, colour, radius=3):
    """Fill a small square by hand so the line ends are easy to see."""
    for dx in range(-radius, radius + 1):
        for dy in range(-radius, radius + 1):
            canvas.set_pixel(x + dx, y + dy, colour)


def fill_cell(canvas, mx, my, colour, cell):
    """Colour one enlarged pixel of the lecturer example."""
    inset = 3
    for x in range(mx * cell + inset, (mx + 1) * cell - inset):
        for y in range(my * cell + inset, (my + 1) * cell - inset):
            canvas.set_pixel(x, y, colour)


def draw_octants():
    canvas = Canvas(680, 680, origin_x=340, origin_y=340)
    bresenham_line(canvas, -300, 0, 300, 0, colour=(225, 225, 225))
    bresenham_line(canvas, 0, -300, 0, 300, colour=(225, 225, 225))

    colours = [
        (200, 30, 30), (214, 110, 18), (170, 140, 20), (24, 140, 72),
        (16, 130, 150), (36, 78, 190), (110, 48, 180), (180, 36, 110),
    ]
    endpoints = [
        (250, 90), (90, 250), (-90, 250), (-250, 90),
        (-250, -90), (-90, -250), (90, -250), (250, -90),
    ]
    for colour, end in zip(colours, endpoints):
        bresenham_line(canvas, 0, 0, end[0], end[1], colour=colour)
        mark(canvas, end[0], end[1], colour)
    save(canvas, "bresenham_demo.png")


def draw_lecturer_example():
    """Magnify the exact (5, 5) -> (17, 12) line so the staircase is visible."""
    print("Lecturer example: Bresenham from (5, 5) to (17, 12)")
    trace = Canvas(40, 40)
    points = bresenham_line(trace, 5, 5, 17, 12, verbose=True)

    cell = 28
    cells = 21  # mathematical coordinates 0..20 on both axes
    size = cells * cell
    canvas = Canvas(size, size, background=(248, 249, 252))
    grid = (220, 226, 234)
    for k in range(cells + 1):
        position = min(k * cell, size - 1)
        for t in range(size):
            canvas.set_pixel(position, t, grid)
            canvas.set_pixel(t, position, grid)

    body = (30, 70, 150)
    for x, y in points:
        colour = (20, 140, 70) if (x, y) == points[0] else body
        if (x, y) == points[-1]:
            colour = (185, 40, 40)
        fill_cell(canvas, x, y, colour, cell)
    save(canvas, "bresenham_lecturer.png")


def draw_dashed():
    canvas = Canvas(900, 720, origin_x=450, origin_y=360)
    draw_dashed_line(canvas, -400, 240, 80, 240, pattern="11110000", colour=WIDTH_1)
    draw_dashed_line(canvas, -400, 150, 80, 150, pattern="11001100", colour=WIDTH_3)
    draw_dashed_line(canvas, -400, 60, 80, 60, pattern="111000", colour=WIDTH_5)
    draw_dashed_line(canvas, 170, -250, 170, 250, pattern="11110000", colour=GREEN)
    draw_dashed_line(canvas, 310, -220, 390, 250, pattern="110000", colour=TEAL)
    draw_dashed_line(canvas, -400, -180, -50, 20, pattern="11110000", colour=PURPLE)
    draw_dashed_line(canvas, 30, 20, 250, -210, pattern="101010", colour=ORANGE)
    draw_dashed_line(canvas, 30, -300, 400, -240, pattern="11110000", colour=WIDTH_5)
    save(canvas, "dashed_lines.png")


def draw_dotted():
    canvas = Canvas(900, 720, origin_x=450, origin_y=360)
    draw_dotted_line(canvas, -400, 240, 80, 240, pattern="10001000", colour=WIDTH_1)
    draw_dotted_line(canvas, -400, 150, 80, 150, pattern="10000000", colour=WIDTH_3)
    draw_dotted_line(canvas, -400, 60, 80, 60, pattern="10100000", colour=WIDTH_5)
    draw_dotted_line(canvas, 170, -250, 170, 250, colour=GREEN)
    draw_dotted_line(canvas, 310, -220, 390, 250, pattern="10000000", colour=TEAL)
    draw_dotted_line(canvas, -400, -180, -50, 20, colour=PURPLE)
    draw_dotted_line(canvas, 30, 20, 250, -210, pattern="11000000", colour=ORANGE)
    draw_dotted_line(canvas, 30, -300, 400, -240, pattern="10001000", colour=WIDTH_5)
    save(canvas, "dotted_lines.png")


def draw_thick():
    canvas = Canvas(1100, 820, origin_x=550, origin_y=410)
    samples = [
        (-450, 300, -60, 300, 1, WIDTH_1),
        (-450, 210, -60, 210, 3, WIDTH_3),
        (-450, 110, -60, 110, 5, WIDTH_5),
        (280, -280, 280, 280, 1, WIDTH_1),
        (360, -280, 360, 280, 3, WIDTH_3),
        (450, -280, 450, 280, 5, WIDTH_5),
        (-450, -180, -160, 70, 3, WIDTH_3),
        (-80, -20, 220, -200, 5, WIDTH_5),
        (-450, -310, -60, -240, 5, WIDTH_5),
        (70, 50, 140, 300, 3, WIDTH_3),
        (170, 50, 250, 300, 5, WIDTH_5),
        (20, -300, 55, -90, 1, WIDTH_1),
    ]
    for x1, y1, x2, y2, width, colour in samples:
        draw_thick_line(canvas, x1, y1, x2, y2, width=width, colour=colour)
    save(canvas, "thick_lines.png")


def main():
    os.makedirs(OUT, exist_ok=True)
    draw_octants()
    draw_lecturer_example()
    draw_dashed()
    draw_dotted()
    draw_thick()
    path = os.path.join(OUT, "graph_paper.png")
    save_graph_paper(path)
    print(path)
    print("Saved all Task 1 demonstration images.")


if __name__ == "__main__":
    main()
