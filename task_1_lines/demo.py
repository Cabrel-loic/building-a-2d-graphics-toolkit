"""Small demonstration: run from the project root with:
    py -3.14 task_1_lines/demo.py
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from shared import Canvas  # noqa: E402
from bresenham import bresenham_line  # noqa: E402

# 500 x 500 canvas with the mathematical origin at its centre.
canvas = Canvas(500, 500, origin_x=250, origin_y=250)

# Draw eight lines from the centre, one in each octant.
endpoints = [
    (220, 100), (100, 220), (-100, 220), (-220, 100),
    (-220, -100), (-100, -220), (100, -220), (220, -100)
]

for endpoint in endpoints:
    bresenham_line(canvas, 0, 0, endpoint[0], endpoint[1],
                   colour=(0, 0, 0))

# Lecturer's exact example in red so it is easy to identify.
bresenham_line(canvas, 5, 5, 17, 12, colour=(255, 0, 0), verbose=True)

canvas.save_canvas("bresenham_demo.png")
print("Saved drawing as bresenham_demo.png")
canvas.display_canvas()
