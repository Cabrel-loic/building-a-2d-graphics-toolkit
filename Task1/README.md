# Task 1 — Styled Lines

Integer-pixel line styles for COME5101 Computer Graphics Systems. Every mark is written with `Canvas.set_pixel()`. Pillow creates the blank image, stores pixels, and saves the result. The code does not call a built-in line, rectangle, circle, polygon, or grid function.

## File structure

```text
Task1/
├── shared_canvas.py    Shared canvas and y-up conversion
├── bresenham.py        Bresenham's algorithm, all eight octants
├── line_styles.py      Dashed, dotted and thick lines
├── graph_paper.py      20 by 20 dotted grid with thick axes
├── test_all.py         Automated tests
├── demo.py             Writes the demonstration images
├── requirements.txt    Pillow
├── README.md
└── outputs/            Generated after demo.py or the graph-paper test
    ├── bresenham_demo.png
    ├── bresenham_lecturer.png
    ├── dashed_lines.png
    ├── dotted_lines.png
    ├── thick_lines.png
    └── graph_paper.png
```

## Requirements and installation

Python 3.8 or newer, and Pillow.

```bash
python -m pip install -r requirements.txt
```

Run the commands from this folder.

## Tests and demonstration

### Generate all Task 1 output images

From the repository root, run:

```bash
python Task1/demo.py
```

This creates every generated PNG in `Task1/outputs/`:

- `bresenham_demo.png`
- `bresenham_lecturer.png`
- `dashed_lines.png`
- `dotted_lines.png`
- `thick_lines.png`
- `graph_paper.png`

The command returns immediately and does not open a window. Output images are
generated files and are intentionally excluded from Git.

### Run the Task 1 tests

From the repository root, run:

```bash
python Task1/test_all.py
```

## Coordinate convention

Mathematical x increases to the right and mathematical y increases upwards. Image rows increase downwards. The conversion is:

```text
image_x = origin_x + x
image_y = origin_y - y
```

The default origin is the bottom-left pixel. On a 500 by 500 canvas, `(0, 0)` maps to image pixel `(0, 499)`. Put the origin in the centre with:

```python
Canvas(500, 500, origin_x=250, origin_y=250)
```

Pixels outside the image are ignored. `set_pixel` returns `False` and `get_pixel` returns `None`.

## Shared canvas

```python
from shared_canvas import Canvas

canvas = Canvas(200, 200, background=(255, 255, 255), origin_x=100, origin_y=100)
canvas.set_pixel(10, 4, (255, 0, 0))
print(canvas.get_pixel(10, 4))
canvas.save_canvas("outputs/one_pixel.png")
```

`clear_canvas()` fills the image with a colour. `image_coordinates(x, y)` returns the image pixel for a mathematical point.

## Bresenham lines

The algorithm uses only integer additions and comparisons. It covers horizontal, vertical, diagonal, shallow and steep lines in both directions, including a single-point line. `verbose=True` prints the decision parameter. `plot=False` returns the same coordinates without writing them.

```python
from bresenham import bresenham_line

points = bresenham_line(canvas, 5, 5, 17, 12, colour=(0, 0, 0), verbose=True)
```

Lecturer's required line, from `(5, 5)` to `(17, 12)`:

```text
dx = 12, dy = 7, p0 = 2
(5,5) (6,6) (7,6) (8,7) (9,7) (10,8) (11,9)
(12,9) (13,10) (14,10) (15,11) (16,11) (17,12)
```

## Dashed and dotted lines

Both styles walk the Bresenham pixels from the first endpoint to the second. Pixel `i` is drawn when `pattern[i % len(pattern)]` is `1` and skipped when it is `0`. A pattern must be a non-empty string of the characters `0` and `1`, and it must contain at least one `1`.

```python
from line_styles import draw_dashed_line, draw_dotted_line

draw_dashed_line(canvas, 0, 0, 40, 10, pattern="11110000", colour=(0, 0, 0))
draw_dotted_line(canvas, 0, 0, 0, 40, pattern="10001000", colour=(180, 40, 40))
```

`11110000` is the default dash: four pixels on, four pixels off. `10001000` is the default dot.

Pseudocode:

```text
points <- Bresenham(x1, y1, x2, y2)
for i from 0 to length(points) - 1:
    if pattern[i mod length(pattern)] = 1:
        set_pixel(points[i], colour)
```

## Thick lines

Thickness is a run of pixels perpendicular to the major axis, not a copy of the same horizontal offset on every line.

- Shallow lines, including exact diagonals and a single point (`abs(dx) >= abs(dy)`): each Bresenham pixel grows up and down in y.
- Steep lines (`abs(dy) > abs(dx)`): each Bresenham pixel grows left and right in x.
- Width 1 is the ordinary Bresenham line.
- Odd widths are symmetric about the centre pixel. Width 3 uses offsets `-1, 0, 1`. Width 5 uses `-2, -1, 0, 1, 2`.
- Even widths keep the centre pixel and put the extra pixel on the negative side. Width 2 uses `-1, 0`. Width 4 uses `-2, -1, 0, 1`.

```python
from line_styles import draw_thick_line

draw_thick_line(canvas, -20, -5, 30, 12, width=5, colour=(0, 0, 0))
```

Pseudocode:

```text
points <- Bresenham(x1, y1, x2, y2)
offsets <- the centred span of width w
for each (x, y) in points:
    for offset in offsets:
        if the line is steep:
            set_pixel(x + offset, y, colour)
        else:
            set_pixel(x, y + offset, colour)
```

## Graph paper

`save_graph_paper("outputs/graph_paper.png")` draws a sheet of 20 by 20 unit cells centred on the origin. Grid lines lie on every integer from -10 to 10, which is 21 lines in each direction. The horizontal axis `y = 0` and the vertical axis `x = 0` are solid and 3 pixels thick. The other lines use the dotted pattern `10001000`. The default spacing is 24 pixels per unit, with a 36-pixel margin, so the thick axes do not cover the neighbouring grid lines.

```python
from graph_paper import draw_graph_paper, make_graph_paper, save_graph_paper

sheet = make_graph_paper()          # 20 by 20 cells, ready to save
save_graph_paper("outputs/graph_paper.png")
draw_graph_paper(existing_canvas)   # draw onto a canvas you already created
```

## What Pillow is used for

Pillow is used to create a blank RGB image, write one pixel, read one pixel, display an image, and save an image. Line geometry, dashes, dots, thickness and the grid are computed in this project.
