# Task 2 - Midpoint Ellipse Algorithm

This task implements ellipses, circles as an ellipse special case, ellipse
rotation, and a filled atom nucleus. It reuses the Task 1 `Canvas` and Task 4
homogeneous transformation functions.

## Requirements

- X increases right; y increases upward.
- Every boundary and nucleus pixel is written through `Canvas.set_pixel()`.
- No drawing or ellipse/circle built-in is used.
- Ellipse radii must be positive integers.
- Circle radii use the same ellipse algorithm with `rx == ry`.
- Rotations use the existing Task 4 matrices and rotate around a common centre.

## Midpoint ellipse algorithm

The implementation uses Region 1 and Region 2:

```text
rx2 = rx * rx
ry2 = ry * ry
x = 0
y = ry
dx = 2 * ry2 * x
dy = 2 * rx2 * y
p1 = ry2 - rx2 * ry + rx2 / 4

while dx < dy:
    choose (x + 1, y) or (x + 1, y - 1)
    update dx, dy, p1

p2 = ry2 * (x + 1/2)^2 + rx2 * (y - 1)^2 - rx2 * ry2

while y >= 0:
    choose (x + 1, y) or (x, y - 1)
    update p2
```

All decision parameters are represented as exact quarter-unit integers inside
the implementation, so comparisons and increments remain integer-only.

For every first-quadrant point `(x, y)`, four-way symmetry produces:

```text
(xc + x, yc + y)
(xc - x, yc + y)
(xc + x, yc - y)
(xc - x, yc - y)
```

The implementation does not plot duplicate points for axes or the centre.

## Lecturer test

For `rx = 8`, `ry = 6`, and `(xc, yc) = (0, 0)`:

- Initial `p1 = -332`
- Initial point `(0, 6)`
- Region 1: `(1,6) (2,6) (3,6) (4,5) (5,5) (6,4) (7,3)`
- Region 2: `(8,2) (8,1) (8,0)`

## Rotation

For each ellipse point, rotation around `(cx, cy)` uses:

```text
M = T(cx, cy) * R(angle) * T(-cx, -cy)
```

Task 2 calls `translation_matrix`, `rotation_matrix(..., degrees=True)`,
`matrix_multiply`, and `apply_transform_to_points` from
`Task4.transformations`. Floating-point results are rounded to the nearest
integer; exact halves are rounded away from zero. This is documented and
consistent for positive and negative coordinates.

## Nucleus

The nucleus is filled by iterating over its integer bounding square and testing

```text
(x - cx)^2 + (y - cy)^2 <= radius^2
```

## File structure

```text
Task2/
  ellipse.py
  atom.py
  demo.py
  README.md
  tests/
  outputs/
```

## Dependencies

- Python 3.8 or newer
- Pillow

Install from the repository root:

```bash
python -m pip install -r Task1/requirements.txt
```

## Tests

Run from the repository root:

```bash
python -m unittest discover -s Task2/tests -v
```

Run the complete project tests:

```bash
python -m unittest discover -s Task1 -p "test*.py" -v
python -m unittest discover -s Task2/tests -v
python -m unittest discover -s Task4/tests -v
```

## Demonstrations

### Generate all Task 2 output images

From the repository root, run:

```bash
python -m Task2.demo
```

This creates every generated PNG in `Task2/outputs/`. The output images are
generated files and are intentionally excluded from Git.

## Test results

The Task 2 suite contains 15 automated tests. The final run passed all 15 tests.

Outputs:

- `Task2/outputs/ellipse_demo.png`
- `Task2/outputs/circle_demo.png`
- `Task2/outputs/lecturer_test_ellipse.png`
- `Task2/outputs/ellipse_0_degrees.png`
- `Task2/outputs/ellipse_60_degrees.png`
- `Task2/outputs/ellipse_120_degrees.png`
- `Task2/outputs/atom.png`
