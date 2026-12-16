# Task 2: Ellipses (Parts 1 and 2)

This folder implements only parts 1 and 2 of Task 2:

1. The midpoint ellipse algorithm for centre `(xc, yc)` and radii `r`, `r_y`,
   using its two regions and four-way symmetry.
2. The circle case, where `r = r_y`.

The Task 2 atom picture (part 3) is not included yet. It needs the Task 4
rotation matrices.

## Files

- `midpoint_ellipse.py` — the midpoint ellipse and circle functions.
- `test_midpoint_ellipse.py` — tests for the lecturer test case, symmetry,
  and the circle case.
- `demo_midpoint_ellipse.py` — saves the test-case drawing, an ellipse
  drawing, and a circle drawing.
- `output/` — generated PNG images and test output.

The code imports `Canvas` from the shared canvas file at:

`shared/shared_canvas.py`

No built-in drawing functions are used. Every pixel is set with
`Canvas.set_pixel`.

## Algorithm pseudocode

```text
MIDPOINT_ELLIPSE(xc, yc, r, r_y)
    x = 0
    y = r_y
    p1 = r_y^2 - r^2 * r_y + 0.25 * r^2
    plot (x, y) and its four reflections about (xc, yc)

    // Region 1: step mainly in x
    while 2 * r_y^2 * x < 2 * r^2 * y
        if p1 < 0
            x = x + 1
            p1 = p1 + 2 * r_y^2 * x + r_y^2
        else
            x = x + 1
            y = y - 1
            p1 = p1 + 2 * r_y^2 * x - 2 * r^2 * y + r_y^2
        plot (x, y) and its four reflections

    // Region 2: step mainly in y
    p2 = r_y^2 * (x + 0.5)^2 + r^2 * (y - 1)^2 - r^2 * r_y^2
    while y > 0
        if p2 > 0
            y = y - 1
            p2 = p2 + r^2 - 2 * r^2 * y
        else
            x = x + 1
            y = y - 1
            p2 = p2 + 2 * r_y^2 * x - 2 * r^2 * y + r^2
        plot (x, y) and its four reflections
```

The four reflected pixels for a calculated point `(x, y)` are:

```text
(xc + x, yc + y), (xc - x, yc + y),
(xc + x, yc - y), (xc - x, yc - y)
```

A circle is drawn by calling the same function with `r = r_y`:

```text
MIDPOINT_CIRCLE(xc, yc, radius)
    return MIDPOINT_ELLIPSE(xc, yc, radius, radius)
```

## Lecturer test case

Centre `(0, 0)`, `r = 8`, `r_y = 6`.

- Initial region 1 parameter: `p1 = -332`.
- Region 1 first-quadrant points:
  `(0,6) (1,6) (2,6) (3,6) (4,5) (5,5) (6,4) (7,3)`.
  The assignment lists the new points after the initial point: `(1,6)` to `(7,3)`.
- Region 2 first-quadrant points: `(8,2) (8,1) (8,0)`.

The tests check this exact sequence.

## How to run

Install Pillow once:

```bash
py -3.14 -m pip install pillow
```

From the project root:

```bash
py -3.14 task_2_ellipses/test_midpoint_ellipse.py
py -3.14 task_2_ellipses/demo_midpoint_ellipse.py
```

From inside the `task_2_ellipses` folder:

```bash
py -3.14 test_midpoint_ellipse.py
py -3.14 demo_midpoint_ellipse.py
```

## Output images

- `output/test_case_ellipse_8x6.png` — exact lecturer test case.
- `output/ellipse_demo.png` — ellipse with `r = 160`, `r_y = 100`.
- `output/circle_demo.png` — circle with `r = r_y = 120`.
