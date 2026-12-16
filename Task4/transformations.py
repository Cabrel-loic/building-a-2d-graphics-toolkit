"""2D geometric transformations using 3 x 3 homogeneous matrices.

Convention
----------
Every point is a column vector::

    P = [[x],
         [y],
         [1]]

A matrix transforms that point by ``P_new = M * P``.

* X increases to the right.
* Y increases upwards.
* A positive angle rotates counterclockwise from the positive x-axis.
* Sines and cosines are evaluated in radians.
* ``rotation_matrix(angle, degrees=True)`` accepts an angle in degrees.

Products apply from right to left. ``(A * B) * P`` applies B first, then A.
The same rule builds every composite matrix in this module, including
reflection about a line.

This module only calculates matrices and points. It does not draw pixels
and it does not import the canvas.
"""

import math
from collections.abc import Sequence


# A determinant this close to zero is treated as singular.
_SINGULAR_TOLERANCE = 1e-12

# A homogeneous w this close to zero is not a Cartesian point.
_HOMOGENEOUS_TOLERANCE = 1e-12


def _require_finite_number(value, name):
    """Return value as a float, or raise if it is not a finite real number."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be an int or float, got {type(value).__name__}.")
    if not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number, got {value}.")
    return float(value)


def _require_matrix(matrix, name="matrix"):
    """Copy a rectangular numeric matrix into a new list of lists of floats."""
    if isinstance(matrix, (str, bytes)) or not isinstance(matrix, Sequence) or len(matrix) == 0:
        raise TypeError(f"{name} must be a non-empty rectangular matrix.")

    rows = []
    width = None
    for row_index, row in enumerate(matrix):
        if isinstance(row, (str, bytes)) or not isinstance(row, Sequence) or len(row) == 0:
            raise TypeError(f"{name} row {row_index} must be a non-empty sequence of numbers.")
        if width is None:
            width = len(row)
        elif len(row) != width:
            raise ValueError(
                f"{name} must be rectangular: row 0 has {width} columns, "
                f"row {row_index} has {len(row)}."
            )
        rows.append(
            [
                _require_finite_number(entry, f"{name}[{row_index}][{column_index}]")
                for column_index, entry in enumerate(row)
            ]
        )
    return rows


def _require_3x3(matrix, name="matrix"):
    """Copy a matrix and require it to be 3 x 3."""
    rows = _require_matrix(matrix, name)
    if len(rows) != 3 or len(rows[0]) != 3:
        raise ValueError(f"{name} must be a 3 x 3 matrix, got {len(rows)} x {len(rows[0])}.")
    return rows


def _require_point(point):
    """Return a Cartesian point as two floats."""
    if isinstance(point, (str, bytes)) or not isinstance(point, Sequence):
        raise TypeError("point must be a sequence of two coordinates (x, y).")
    if len(point) != 2:
        raise ValueError("point must contain exactly two coordinates (x, y).")
    x = _require_finite_number(point[0], "x")
    y = _require_finite_number(point[1], "y")
    return x, y


def _determinant_3x3(matrix):
    """Return the determinant of a 3 x 3 matrix that has already been validated."""
    a, b, c = matrix[0]
    d, e, f = matrix[1]
    g, h, i = matrix[2]
    return (
        a * (e * i - f * h)
        - b * (d * i - f * g)
        + c * (d * h - e * g)
    )


def identity_matrix():
    """Return a new 3 x 3 identity matrix.

    Multiplying by this matrix leaves a point where it is.
    """
    return [
        [1.0, 0.0, 0.0],
        [0.0, 1.0, 0.0],
        [0.0, 0.0, 1.0],
    ]


def translation_matrix(tx, ty):
    """Return the matrix that adds tx to x and ty to y.

    ::

        T(tx, ty) = [[1, 0, tx],
                     [0, 1, ty],
                     [0, 0, 1]]

    tx and ty may be positive, negative or zero. A new matrix is returned.
    """
    tx = _require_finite_number(tx, "tx")
    ty = _require_finite_number(ty, "ty")
    return [
        [1.0, 0.0, tx],
        [0.0, 1.0, ty],
        [0.0, 0.0, 1.0],
    ]


def rotation_matrix(angle, degrees=False):
    """Return a counterclockwise rotation about the origin.

    ``angle`` is in radians. Pass ``degrees=True`` when ``angle`` is in
    degrees. The conversion is ``radians = degrees * pi / 180``.

    ::

        R(theta) = [[cos(theta), -sin(theta), 0],
                    [sin(theta),  cos(theta), 0],
                    [0,            0,          1]]

    A positive angle moves the point (1, 0) towards (0, 1). A negative
    angle rotates the other way. The inputs are trigonometric, so the
    entries are floating-point values.
    """
    if not isinstance(degrees, bool):
        raise TypeError("degrees must be True or False.")
    angle = _require_finite_number(angle, "angle")
    if degrees:
        angle = math.radians(angle)

    cosine = math.cos(angle)
    sine = math.sin(angle)
    return [
        [cosine, -sine, 0.0],
        [sine, cosine, 0.0],
        [0.0, 0.0, 1.0],
    ]


def scaling_matrix(sx, sy):
    """Return a scale about the origin by sx horizontally and sy vertically.

    ::

        S(sx, sy) = [[sx, 0,  0],
                     [0,  sy, 0],
                     [0,  0,  1]]

    Equal factors are uniform scaling. Different factors are non-uniform
    scaling. A factor whose absolute value is greater than 1 enlarges that
    axis. A factor between -1 and 1, excluding the endpoints, reduces it.
    A negative factor reflects that axis as it scales.

    A factor of zero is a valid forward transformation: it flattens that
    axis onto the other axis. The determinant is ``sx * sy``, so a zero
    factor makes the matrix singular and ``matrix_inverse`` rejects it.
    """
    sx = _require_finite_number(sx, "sx")
    sy = _require_finite_number(sy, "sy")
    return [
        [sx, 0.0, 0.0],
        [0.0, sy, 0.0],
        [0.0, 0.0, 1.0],
    ]


def shearing_matrix(shx, shy):
    """Return a shear about the origin.

    ::

        H(shx, shy) = [[1,   shx, 0],
                       [shy, 1,   0],
                       [0,   0,   1]]

    ``shx`` is the horizontal shear. The new x is ``x + shx * y``.
    A positive ``shx`` moves points above the x-axis to the right and
    points below the x-axis to the left.

    ``shy`` is the vertical shear. The new y is ``y + shy * x``.
    A positive ``shy`` moves points to the right of the y-axis upwards
    and points to the left of the y-axis downwards.

    Either factor may be zero. When both are zero the matrix is the
    identity. The determinant is ``1 - shx * shy``. The matrix has no
    inverse when that value is zero.
    """
    shx = _require_finite_number(shx, "shx")
    shy = _require_finite_number(shy, "shy")
    return [
        [1.0, shx, 0.0],
        [shy, 1.0, 0.0],
        [0.0, 0.0, 1.0],
    ]


def reflection_x_matrix():
    """Return reflection across the x-axis, ``Ref_x``.

    The point (x, y) becomes (x, -y). This is the reflection used inside
    ``reflect_about_line``.
    """
    return [
        [1.0, 0.0, 0.0],
        [0.0, -1.0, 0.0],
        [0.0, 0.0, 1.0],
    ]


def reflection_y_matrix():
    """Return reflection across the y-axis, ``Ref_y``.

    The point (x, y) becomes (-x, y). The y-axis is the vertical line
    ``x = 0``, so it is not produced by ``reflect_about_line``.
    """
    return [
        [-1.0, 0.0, 0.0],
        [0.0, 1.0, 0.0],
        [0.0, 0.0, 1.0],
    ]


def matrix_multiply(a, b):
    """Return a new matrix equal to ``A * B``.

    A and B must be rectangular and the number of columns of A must equal
    the number of rows of B. Two 3 x 3 transformation matrices multiply to
    another 3 x 3 matrix. A 3 x 3 matrix times a 3 x 1 column also works.

    For a column vector, ``(A * B) * P`` applies B first and A second.
    The matrices passed in are not changed.
    """
    left = _require_matrix(a, "A")
    right = _require_matrix(b, "B")
    left_columns = len(left[0])
    right_rows = len(right)
    if left_columns != right_rows:
        raise ValueError(
            "Cannot multiply these matrices: "
            f"A is {len(left)} x {left_columns} and B is {right_rows} x {len(right[0])}."
        )

    right_columns = len(right[0])
    product = []
    for i in range(len(left)):
        row = []
        for j in range(right_columns):
            total = 0.0
            for k in range(left_columns):
                total += left[i][k] * right[k][j]
            row.append(total)
        product.append(row)
    return product


def matrix_inverse(matrix):
    """Return the inverse of an invertible 3 x 3 matrix.

    The inverse is ``(1 / det) * adjugate(M)``, where the adjugate is the
    transpose of the cofactor matrix. The original matrix is not changed.

    Raises ``ValueError`` when the determinant is within
    ``1e-12`` of zero. A singular matrix is not replaced with a guess.
    """
    rows = _require_3x3(matrix, "matrix")
    determinant = _determinant_3x3(rows)
    if abs(determinant) <= _SINGULAR_TOLERANCE:
        raise ValueError(
            "The matrix is singular and has no inverse "
            f"(determinant {determinant} is within {_SINGULAR_TOLERANCE} of 0)."
        )

    a, b, c = rows[0]
    d, e, f = rows[1]
    g, h, i = rows[2]

    # Cofactor of row r, column c is (-1)^(r+c) times the 2 x 2 minor.
    cofactor_00 = e * i - f * h
    cofactor_01 = -(d * i - f * g)
    cofactor_02 = d * h - e * g
    cofactor_10 = -(b * i - c * h)
    cofactor_11 = a * i - c * g
    cofactor_12 = -(a * h - b * g)
    cofactor_20 = b * f - c * e
    cofactor_21 = -(a * f - c * d)
    cofactor_22 = a * e - b * d

    # Transpose the cofactors, then divide by the determinant.
    adjugate = [
        [cofactor_00, cofactor_10, cofactor_20],
        [cofactor_01, cofactor_11, cofactor_21],
        [cofactor_02, cofactor_12, cofactor_22],
    ]
    return [
        [entry / determinant for entry in row]
        for row in adjugate
    ]


def inverse_composite_transform(matrices):
    """Return the inverse of a product by reversing the inverses.

    ``matrices`` is a list or tuple ``[A, B, C, ...]`` meaning the product
    is ``M = A * B * C * ...`` (each matrix is applied after the one on
    its right). The inverse is::

        M^{-1} = ... * C^{-1} * B^{-1} * A^{-1}

    The individual inverses are multiplied in the opposite order from the
    original list. Inverting each matrix and keeping the original order
    is not the same operation.

    Raises ``ValueError`` when the list is empty or any matrix has no
    inverse. Earlier matrices are not inverted silently when a later one
    is singular.
    """
    if isinstance(matrices, (str, bytes)) or not isinstance(matrices, Sequence):
        raise TypeError("matrices must be a list or tuple of 3 x 3 matrices.")
    if len(matrices) == 0:
        raise ValueError("matrices must contain at least one transformation.")

    validated = [
        _require_3x3(matrix, f"matrices[{index}]")
        for index, matrix in enumerate(matrices)
    ]

    # Walk from the rightmost factor back to the leftmost, multiplying
    # each inverse onto the right of the result.
    result = identity_matrix()
    for index in range(len(validated) - 1, -1, -1):
        try:
            inverted = matrix_inverse(validated[index])
        except ValueError as error:
            raise ValueError(f"matrices[{index}] has no inverse. {error}") from error
        result = matrix_multiply(result, inverted)
    return result


def apply_transform(matrix, point):
    """Apply a 3 x 3 matrix to one Cartesian point.

    The point ``(x, y)`` is converted to the column ``[x, y, 1]``,
    multiplied by ``matrix``, and converted back by dividing by the
    homogeneous coordinate w. The returned pair is not rounded.

    Raises ``ValueError`` when w is within ``1e-12`` of zero, because
    that result is not a Cartesian point.
    """
    rows = _require_3x3(matrix, "matrix")
    x, y = _require_point(point)
    transformed = matrix_multiply(rows, [[x], [y], [1.0]])
    w = transformed[2][0]
    if abs(w) <= _HOMOGENEOUS_TOLERANCE:
        raise ValueError(
            "The homogeneous coordinate is zero, so the result is not a Cartesian point."
        )
    return (transformed[0][0] / w, transformed[1][0] / w)


def apply_transform_to_points(matrix, points):
    """Apply one 3 x 3 matrix to each Cartesian point, in order.

    ``points`` is a sequence of ``(x, y)`` pairs. The result is a new list
    of the same length. This is the operation Task 2 needs when it rotates
    every plotted ellipse point. The matrix and the input points are not
    modified.
    """
    if isinstance(points, (str, bytes)) or not isinstance(points, Sequence):
        raise TypeError("points must be a sequence of (x, y) points.")
    rows = _require_3x3(matrix, "matrix")
    return [apply_transform(rows, point) for point in points]


def reflect_about_line(m, c):
    """Return reflection about the line ``y = m*x + c``.

    The lecturer's composite, with ``theta = atan(m)``, is::

        M = T(0, c) * R(theta) * Ref_x * R(-theta) * T(0, -c)

    Column vectors apply that product from right to left:

    1. Translate by ``(0, -c)`` so the line passes through the origin.
    2. Rotate by ``-theta`` so the line lies on the x-axis.
    3. Reflect across the x-axis.
    4. Rotate by ``+theta`` to put the line back.
    5. Translate by ``(0, c)`` to restore the intercept.

    ``m`` must be a finite slope. A vertical line has no finite ``m`` and
    cannot be written as ``y = m*x + c``. Use ``reflect_about_vertical_line``
    for a line ``x = k``. A very steep but finite slope is accepted and
    becomes less accurate as ``m`` grows, because ``atan`` flattens near
    a right angle.

    Applying the returned matrix twice restores the original point, apart
    from floating-point error.
    """
    if isinstance(m, bool) or not isinstance(m, (int, float)):
        raise TypeError(f"m must be an int or float, got {type(m).__name__}.")
    if not math.isfinite(m):
        raise ValueError(
            "Slope m must be finite. A vertical line cannot be written as "
            "y = mx + c. Reflect about the vertical line x = k with "
            "reflect_about_vertical_line(k)."
        )
    slope = float(m)
    intercept = _require_finite_number(c, "c")
    theta = math.atan(slope)

    # Build T(0, c) * R(theta) * Ref_x * R(-theta) * T(0, -c)
    # by multiplying each factor onto the left of the product so far.
    product = translation_matrix(0.0, -intercept)
    product = matrix_multiply(rotation_matrix(-theta), product)
    product = matrix_multiply(reflection_x_matrix(), product)
    product = matrix_multiply(rotation_matrix(theta), product)
    product = matrix_multiply(translation_matrix(0.0, intercept), product)
    return product


def reflect_about_vertical_line(k):
    """Return reflection about the vertical line ``x = k``.

    A vertical line has undefined slope, so ``reflect_about_line`` cannot
    represent it. The matching composite is::

        M = T(k, 0) * Ref_y * T(-k, 0)

    ``reflect_about_vertical_line(0)`` reflects about the y-axis.
    The point ``(x, y)`` becomes ``(2*k - x, y)``.
    """
    offset = _require_finite_number(k, "k")
    product = translation_matrix(-offset, 0.0)
    product = matrix_multiply(reflection_y_matrix(), product)
    product = matrix_multiply(translation_matrix(offset, 0.0), product)
    return product
