# Task 4A — 2D transformation matrices

Mathematical foundation for COME5101 geometric transformations. Every public operation builds or applies a 3 × 3 homogeneous matrix. The module does not draw pixels, does not open a canvas, and does not implement the solar-system animation or the ellipse algorithm.

Task 2 can import it to rotate plotted ellipse points. The rest of Task 4 can import it for hierarchical motion. Both callers share one convention.

## File structure

```text
Task4/
├── __init__.py
├── transformations.py
├── README.md
└── tests/
    ├── __init__.py
    └── test_transformations.py
```

There are no third-party dependencies. Matrix arithmetic is ordinary Python so the group can explain every multiplication.

## Convention

This convention is used by every function in `transformations.py`.

* A point is a **column** vector. Cartesian `(x, y)` becomes homogeneous `(x, y, 1)`.
* A transform is applied by matrix multiplication on the left: `P_new = M * P`.
* X increases to the right. Y increases upwards. That matches the Task 1 canvas, which converts mathematical y to image rows. This module never performs that conversion.
* A positive angle is counterclockwise from the positive x-axis. The point `(1, 0)` goes towards `(0, 1)`.
* Sines and cosines use radians. `rotation_matrix(angle)` treats `angle` as radians. `rotation_matrix(angle, degrees=True)` converts degrees with `radians = degrees * pi / 180` and then uses the same matrix.
* Products apply from **right to left**. In `A * B * C`, the point meets `C` first, then `B`, then `A`.

```text
P = [[x],
     [y],
     [1]]

P_new = M * P
```

The identity matrix leaves a point unchanged:

```text
I = [[1, 0, 0],
     [0, 1, 0],
     [0, 0, 1]]
```

## Translation

`translation_matrix(tx, ty)` returns

```text
T(tx, ty) = [[1, 0, tx],
             [0, 1, ty],
             [0, 0, 1]]
```

The new point is `(x + tx, y + ty)`. Positive, negative and zero offsets are all valid. Zero translation is the identity.

## Rotation

`rotation_matrix(angle, degrees=False)` returns a counterclockwise rotation about the origin:

```text
R(theta) = [[cos(theta), -sin(theta), 0],
            [sin(theta),  cos(theta), 0],
            [0,            0,          1]]
```

`rotation_matrix(90, degrees=True)` is a quarter turn counterclockwise. `rotation_matrix(-90, degrees=True)` is the opposite turn. `0°`, `180°`, `270°` and `360°` are covered by the tests. Trigonometric entries are floating-point values. `cos(90°)` is about `6.12e-17`, not a stored zero. Comparisons use a tolerance.

To rotate ellipse points about a centre `(cx, cy)`, as Task 2 needs, build the product so the point is moved to the origin, rotated, then moved back:

```text
M = T(cx, cy) * R(theta) * T(-cx, -cy)
```

The rightmost matrix runs first.

## Scaling

`scaling_matrix(sx, sy)` returns

```text
S(sx, sy) = [[sx, 0,  0],
             [0,  sy, 0],
             [0,  0,  1]]
```

* `sx == sy` is uniform scaling. `sx != sy` is non-uniform scaling.
* A factor with absolute value greater than 1 enlarges that axis.
* A factor strictly between 0 and 1 reduces that axis.
* A negative factor reflects that axis while scaling it. `scaling_matrix(-1, 1)` reflects across the y-axis.
* A zero factor is allowed as a forward transform. It flattens that axis. The determinant is `sx * sy`, so the matrix has no inverse. `matrix_inverse` raises `ValueError`.

## Shearing

`shearing_matrix(shx, shy)` returns

```text
H(shx, shy) = [[1,   shx, 0],
               [shy, 1,   0],
               [0,   0,   1]]
```

`shx` is the horizontal shear. The new x is `x + shx * y`. Positive `shx` moves points above the x-axis to the right and points below the x-axis to the left.

`shy` is the vertical shear. The new y is `y + shy * x`. Positive `shy` moves points to the right of the y-axis upwards and points to the left of the y-axis downwards.

Either factor may be zero. Both zero gives the identity. The determinant is `1 - shx * shy`. When that value is zero, for example `shx = 2` and `shy = 0.5`, the matrix has no inverse.

## Matrix multiplication

`matrix_multiply(A, B)` returns a new matrix equal to `A * B`. `A` and `B` are not modified.

The matrices must be rectangular, and the column count of `A` must equal the row count of `B`. Two 3 × 3 transforms multiply to a 3 × 3 matrix. A 3 × 3 matrix can also multiply a 3 × 1 column.

For a column point, `(A * B) * P` applies `B` first and `A` second. That order is the one the rest of the toolkit must keep. Swapping the factors moves the point somewhere else.

Example, starting from `(1, 0)`:

| Product | What happens first | Result |
|---|---|---|
| `R(90°) * T(1, 0)` | translate to `(2, 0)` | `(0, 2)` |
| `T(1, 0) * R(90°)` | rotate to `(0, 1)` | `(1, 1)` |

Pseudocode:

```text
function matrix_multiply(A, B):
    copy A and B into new numeric tables
    if columns(A) != rows(B):
        raise an error naming both sizes
    product is a new matrix with rows(A) rows and columns(B) columns
    for each row i of A:
        for each column j of B:
            product[i][j] = sum over k of A[i][k] * B[k][j]
    return product
```

## Composite transformations

A composite is a product of the basic matrices, written so the first motion sits on the right. Three motions `A`, then `B`, then `C` in that time order are the matrix

```text
M = C * B * A
```

`inverse_composite_transform([C, B, A])` inverts that same product. The list is stored in left-to-right matrix order, which is the reverse of the time order.

The three-factor test builds `S(2, 2) * R(90°) * T(1, 0)` and checks that `(1, 0)` becomes `(0, 4)`: translate to `(2, 0)`, rotate to `(0, 2)`, then scale to `(0, 4)`.

## Matrix inversion

`matrix_inverse(M)` returns the inverse of one invertible 3 × 3 matrix. The input is not modified.

The implementation uses the determinant and the adjugate. The adjugate is the transpose of the cofactor matrix. A determinant within `1e-12` of zero is rejected with `ValueError`. The function does not return a substitute matrix.

Useful closed forms, which the general routine reproduces within floating-point error:

| Matrix | Inverse |
|---|---|
| `T(tx, ty)` | `T(-tx, -ty)` |
| `R(theta)` | `R(-theta)` |
| `S(sx, sy)` with both factors nonzero | `S(1/sx, 1/sy)` |
| `H(shx, shy)` with `det = 1 - shx*shy != 0` | `[[1, -shx, 0], [-shy, 1, 0], [0, 0, det]] / det` |

`M * M^{-1}` and `M^{-1} * M` both equal the identity for every invertible sample in the tests. A zero scale, a shear with `shx * shy = 1`, and any other singular 3 × 3 matrix raise `ValueError`.

The general division can produce `-0.0` in an entry whose exact value is zero. In Python `-0.0 == 0.0`. Callers that print an inverse of a translation may see those signed zeros.

Pseudocode:

```text
function matrix_inverse(M):
    copy M and require a 3 x 3 numeric matrix
    det = a(ei - fh) - b(di - fg) + c(dh - eg)
    if abs(det) <= 1e-12:
        raise "singular, no inverse"
    build the 3 x 3 cofactor matrix
        cofactor(r, c) = (-1)^(r+c) * determinant of the 2 x 2 minor
    adjugate = transpose of the cofactor matrix
    return adjugate / det as a new matrix
```

## Inverse of a composite transformation

`inverse_composite_transform(matrices)` takes the factors in the order they are written in the product. For

```text
M = A * B * C
```

pass `[A, B, C]`. The inverse is

```text
M^{-1} = C^{-1} * B^{-1} * A^{-1}
```

The code reverses the list and inverts each factor. It does not invert the factors and then multiply them in the original order. Those two matrices differ, and the tests check both the reversed product and a point that travels forward and back.

A singular factor raises `ValueError` and names that factor's index. An empty list is rejected.

Pseudocode:

```text
function inverse_composite_transform(matrices):
    if matrices is empty:
        raise an error
    copy each entry and require each one to be 3 x 3
    result = I
    for each matrix from the last factor back to the first:
        result = result * inverse(matrix)
    return result
```

## Applying a matrix to a point

`apply_transform(matrix, point)` accepts a Cartesian pair such as `(2, 4)`, appends the homogeneous 1, multiplies, and divides by `w`. The example

```python
apply_transform([[1, 0, 5], [0, 1, 3], [0, 0, 1]], (2, 4))
```

returns `(7.0, 7.0)`. Results stay floating-point. They are not rounded to integers.

`apply_transform_to_points(matrix, points)` does the same for a sequence of points and returns a new list in the same order. Task 2 can pass every ellipse pixel through one rotation this way. The input sequence is not modified.

If `w` is within `1e-12` of zero, the result is not a Cartesian point and the function raises `ValueError`.

Pseudocode:

```text
function apply_transform(M, point):
    require M to be 3 x 3
    require point to be (x, y)
    column = [[x], [y], [1]]
    transformed = M * column
    w = transformed[2][0]
    if abs(w) <= 1e-12:
        raise an error
    return (transformed[0][0] / w, transformed[1][0] / w)

function apply_transform_to_points(M, points):
    return a new list of apply_transform(M, point) for each point, in order
```

## Reflection about an arbitrary line

`reflect_about_line(m, c)` reflects about the line `y = m*x + c`.

Let `theta = atan(m)`. The lecturer's product is

```text
M = T(0, c) * R(theta) * Ref_x * R(-theta) * T(0, -c)
```

`Ref_x` is `reflection_x_matrix()`:

```text
Ref_x = [[1,  0, 0],
         [0, -1, 0],
         [0,  0, 1]]
```

The five factors are multiplied in that written order, so a column vector experiences them from right to left:

1. Translate by `(0, -c)` so the intercept sits on the origin.
2. Rotate by `-theta` so the line lies on the x-axis.
3. Reflect across the x-axis.
4. Rotate by `+theta` to restore the line's angle.
5. Translate by `(0, c)` to restore the intercept.

The function returns that 3 × 3 product. It does not store the lecturer's sample matrix as a constant.

`m` must be finite. A vertical line has no finite slope, so it cannot be written as `y = m*x + c`. `reflect_about_line(math.inf, c)` raises `ValueError` instead of building a wrong matrix. A very large finite slope is still accepted, and it becomes less accurate as `atan` flattens towards a right angle.

Vertical lines use a separate composite. `reflect_about_vertical_line(k)` reflects about `x = k`:

```text
M = T(k, 0) * Ref_y * T(-k, 0)
```

`Ref_y` is `reflection_y_matrix()`, which sends `(x, y)` to `(-x, y)`. `reflect_about_vertical_line(0)` is reflection about the y-axis. The image of `(x, y)` in the line `x = k` is `(2*k - x, y)`.

Horizontal lines, including the x-axis, do have a slope. `reflect_about_line(0, c)` reflects about `y = c`, and `reflect_about_line(0, 0)` equals `Ref_x`.

Applying a reflection matrix twice returns the original point, apart from floating-point error.

Pseudocode:

```text
function reflect_about_line(m, c):
    if m is not a finite number:
        raise an error and point the caller to reflect_about_vertical_line
    theta = atan(m)                  # radians
    product = T(0, -c)
    product = R(-theta) * product
    product = Ref_x * product
    product = R(theta) * product
    product = T(0, c) * product
    return product
```

## Lecturer's reflection test

Reflect `(4, 1)` about `y = x + 1`, which is `m = 1` and `c = 1`.

The composite above produces this matrix. The largest absolute difference from the exact matrix below, on the machine used for the tests, was about `2.22e-16`.

```text
[[0, 1, -1],
 [1, 0,  1],
 [0, 0,  1]]
```

`apply_transform` of that matrix on `(4, 1)` returns a point within `1e-15` of `(0, 5)`. Applying the same matrix again returns a point within `1e-15` of `(4, 1)`.

The unit test rebuilds `T(0, 1) * R(atan(1)) * Ref_x * R(-atan(1)) * T(0, -1)` with the public functions and compares it with `reflect_about_line(1, 1)`. It also checks the same reflection against an independent line formula, `a*x + b*y + d = 0`, so the expected point is not only a copy of the matrix code.

## Installation and testing

Python 3.8 or newer is enough. No packages need to be installed for this task.

From the repository root:

```bash
python -m unittest discover -s Task4/tests -v
```

`python Task4/tests/test_transformations.py` also works. The tests add the repository root to the import path so `Task4.transformations` can be imported either way.

The tests use `assertAlmostEqual` (9 decimal places, and 12 for the one-degree rotation check) wherever a sine or cosine is involved.

## Usage

Import from the repository root.

```python
from Task4.transformations import (
    identity_matrix,
    translation_matrix,
    rotation_matrix,
    scaling_matrix,
    shearing_matrix,
    reflection_x_matrix,
    reflection_y_matrix,
    matrix_multiply,
    matrix_inverse,
    inverse_composite_transform,
    apply_transform,
    apply_transform_to_points,
    reflect_about_line,
    reflect_about_vertical_line,
)
```

```python
identity_matrix()
# [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]

apply_transform(translation_matrix(5, 3), (2, 4))
# (7.0, 7.0)

apply_transform(rotation_matrix(90, degrees=True), (1, 0))
# about (0.0, 1.0); the x entry is about 6.12e-17

apply_transform(rotation_matrix(math.pi / 2), (1, 0))
# same quarter turn, with the angle supplied in radians

apply_transform(scaling_matrix(2, 0.5), (3, 4))
# (6.0, 2.0)

apply_transform(shearing_matrix(1, 0), (2, 3))
# (5.0, 3.0) because x' = 2 + 1 * 3

reflection_x_matrix()
# [[1.0, 0.0, 0.0], [0.0, -1.0, 0.0], [0.0, 0.0, 1.0]]

reflection_y_matrix()
# [[-1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]

matrix_multiply(rotation_matrix(90, degrees=True), translation_matrix(1, 0))
# translate first, then rotate

matrix_inverse(translation_matrix(5, 3))
# agrees with translation_matrix(-5, -3)

factors = [translation_matrix(2, 0), rotation_matrix(90, degrees=True)]
forward = matrix_multiply(factors[0], factors[1])
back = inverse_composite_transform(factors)
apply_transform(back, apply_transform(forward, (1, 0)))
# (1, 0) rotates to (0, 1), then translates to (2, 1), then returns to (1, 0)

apply_transform_to_points(translation_matrix(1, 1), [(0, 0), (2, 3)])
# [(1.0, 1.0), (3.0, 4.0)]

apply_transform(reflect_about_line(1, 1), (4, 1))
# (0.0, 5.0)

apply_transform(reflect_about_vertical_line(0), (4, 1))
# (-4.0, 1.0)
```

`import math` is required only for the radians call in the snippet above.

### Task 2 import

Rotate the plotted points of an ellipse about the atom's centre. `points` is the list of Cartesian pixels already produced by the ellipse algorithm. This module does not generate those pixels.

```python
from Task4.transformations import (
    rotation_matrix,
    matrix_multiply,
    apply_transform_to_points,
    translation_matrix,
)

def rotate_about_centre(points, degrees, centre_x, centre_y):
    matrix = matrix_multiply(
        translation_matrix(centre_x, centre_y),
        matrix_multiply(
            rotation_matrix(degrees, degrees=True),
            translation_matrix(-centre_x, -centre_y),
        ),
    )
    return apply_transform_to_points(matrix, points)
```

For the atom, call that helper at `0`, `60` and `120` degrees about the same centre. The `0` degree call returns the original points, within floating-point error.

## Limitations

* `reflect_about_line` only accepts a finite slope. Vertical lines go through `reflect_about_vertical_line(k)`.
* Angles passed to `rotation_matrix` are radians unless `degrees=True`.
* A determinant within `1e-12` of zero is treated as singular.
* A homogeneous `w` within `1e-12` of zero is rejected by `apply_transform`.
* Steep finite slopes are numerically weaker than moderate slopes because `atan` changes very little near a vertical line.
* The inverse is the general 3 × 3 cofactor inverse. It can display `-0.0` for an entry that is mathematically zero.
* No drawing, no ellipse rasteriser, and no solar-system frames are included.
