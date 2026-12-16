"""Tests for 3 x 3 homogeneous transformations.

Run from the repository root:

    python -m unittest discover -s Task4/tests -v
"""

import math
import os
import sys
import unittest

_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from Task4 import transformations
from Task4.transformations import (
    apply_transform,
    apply_transform_to_points,
    identity_matrix,
    inverse_composite_transform,
    matrix_inverse,
    matrix_multiply,
    reflect_about_line,
    reflect_about_vertical_line,
    reflection_x_matrix,
    reflection_y_matrix,
    rotation_matrix,
    scaling_matrix,
    shearing_matrix,
    translation_matrix,
)


def algebraic_reflection(m, c, point):
    """Reflect a point about y = m*x + c without using the module matrices.

    The line is a*x + b*y + d = 0 with a = m, b = -1 and d = c.
    """
    x, y = point
    a = m
    b = -1.0
    d = c
    norm = a * a + b * b
    distance_term = a * x + b * y + d
    return (
        x - 2.0 * a * distance_term / norm,
        y - 2.0 * b * distance_term / norm,
    )


class TransformationTestCase(unittest.TestCase):
    def assert_close_matrix(self, actual, expected, places=9):
        self.assertEqual(len(actual), len(expected))
        for row_index, expected_row in enumerate(expected):
            self.assertEqual(len(actual[row_index]), len(expected_row))
            for column_index, expected_value in enumerate(expected_row):
                self.assertAlmostEqual(
                    actual[row_index][column_index],
                    expected_value,
                    places=places,
                )

    def assert_close_point(self, actual, expected, places=9):
        self.assertEqual(len(actual), 2)
        self.assertAlmostEqual(actual[0], expected[0], places=places)
        self.assertAlmostEqual(actual[1], expected[1], places=places)

    def assert_close_identity(self, matrix, places=9):
        self.assert_close_matrix(matrix, identity_matrix(), places=places)


class TestTranslation(TransformationTestCase):
    def test_positive_translation(self):
        matrix = translation_matrix(5, 3)
        self.assert_close_matrix(
            matrix,
            [
                [1, 0, 5],
                [0, 1, 3],
                [0, 0, 1],
            ],
        )
        self.assert_close_point(apply_transform(matrix, (2, 4)), (7, 7))

    def test_negative_translation(self):
        matrix = translation_matrix(-2, -1)
        self.assert_close_point(apply_transform(matrix, (3, 3)), (1, 2))

    def test_zero_translation(self):
        matrix = translation_matrix(0, 0)
        self.assert_close_matrix(matrix, identity_matrix())
        self.assert_close_point(apply_transform(matrix, (5, 6)), (5, 6))

    def test_translation_of_multiple_points(self):
        matrix = translation_matrix(2, -1)
        points = [(0, 0), (1, 2), (-3, 4)]
        transformed = apply_transform_to_points(matrix, points)
        self.assertEqual(len(transformed), 3)
        self.assert_close_point(transformed[0], (2, -1))
        self.assert_close_point(transformed[1], (3, 1))
        self.assert_close_point(transformed[2], (-1, 3))
        self.assertEqual(points, [(0, 0), (1, 2), (-3, 4)])


class TestRotation(TransformationTestCase):
    def test_zero_degrees(self):
        matrix = rotation_matrix(0, degrees=True)
        self.assert_close_matrix(matrix, identity_matrix())
        self.assert_close_point(apply_transform(matrix, (3, -4)), (3, -4))

    def test_ninety_degrees_is_counterclockwise(self):
        matrix = rotation_matrix(90, degrees=True)
        # (1, 0) moves to (0, 1): from the positive x-axis towards positive y.
        self.assert_close_point(apply_transform(matrix, (1, 0)), (0, 1))
        self.assert_close_point(apply_transform(matrix, (0, 1)), (-1, 0))

    def test_one_hundred_eighty_degrees(self):
        matrix = rotation_matrix(180, degrees=True)
        self.assert_close_point(apply_transform(matrix, (2, -3)), (-2, 3))

    def test_two_hundred_seventy_degrees(self):
        matrix = rotation_matrix(270, degrees=True)
        self.assert_close_point(apply_transform(matrix, (1, 0)), (0, -1))
        negative = rotation_matrix(-90, degrees=True)
        self.assert_close_matrix(matrix, negative)

    def test_negative_rotation(self):
        matrix = rotation_matrix(-90, degrees=True)
        self.assert_close_point(apply_transform(matrix, (1, 0)), (0, -1))

    def test_radians_match_degrees(self):
        from_degrees = rotation_matrix(90, degrees=True)
        from_radians = rotation_matrix(math.pi / 2)
        self.assert_close_matrix(from_degrees, from_radians)

    def test_full_turn_is_the_identity(self):
        self.assert_close_matrix(rotation_matrix(360, degrees=True), identity_matrix())

    def test_small_angle_is_not_rounded(self):
        result = apply_transform(rotation_matrix(1, degrees=True), (1, 0))
        self.assertIsInstance(result[0], float)
        self.assertIsInstance(result[1], float)
        self.assertAlmostEqual(result[0], math.cos(math.radians(1)), places=12)
        self.assertAlmostEqual(result[1], math.sin(math.radians(1)), places=12)


class TestScaling(TransformationTestCase):
    def test_uniform_scaling(self):
        matrix = scaling_matrix(2, 2)
        self.assert_close_point(apply_transform(matrix, (1.5, -2)), (3, -4))

    def test_non_uniform_scaling(self):
        matrix = scaling_matrix(2, 3)
        self.assert_close_matrix(
            matrix,
            [
                [2, 0, 0],
                [0, 3, 0],
                [0, 0, 1],
            ],
        )
        self.assert_close_point(apply_transform(matrix, (1, 1)), (2, 3))

    def test_enlargement(self):
        matrix = scaling_matrix(4, 4)
        self.assert_close_point(apply_transform(matrix, (0.5, -0.25)), (2, -1))

    def test_reduction(self):
        matrix = scaling_matrix(0.5, 0.25)
        self.assert_close_point(apply_transform(matrix, (4, 8)), (2, 2))

    def test_negative_scaling(self):
        matrix = scaling_matrix(-2, 3)
        self.assert_close_point(apply_transform(matrix, (1, 1)), (-2, 3))

    def test_zero_scale_transforms_and_is_singular(self):
        matrix = scaling_matrix(0, 2)
        self.assert_close_point(apply_transform(matrix, (3, 4)), (0, 8))
        with self.assertRaises(ValueError) as caught:
            matrix_inverse(matrix)
        self.assertIn("singular", str(caught.exception).lower())

    def test_zero_scale_in_either_factor_is_singular(self):
        with self.assertRaises(ValueError):
            matrix_inverse(scaling_matrix(5, 0))


class TestShearing(TransformationTestCase):
    def test_horizontal_shear(self):
        matrix = shearing_matrix(2, 0)
        self.assert_close_matrix(
            matrix,
            [
                [1, 2, 0],
                [0, 1, 0],
                [0, 0, 1],
            ],
        )
        # x' = x + shx * y = 3 + 2 * 4
        self.assert_close_point(apply_transform(matrix, (3, 4)), (11, 4))

    def test_vertical_shear(self):
        matrix = shearing_matrix(0, 2)
        # y' = y + shy * x = 4 + 2 * 3
        self.assert_close_point(apply_transform(matrix, (3, 4)), (3, 10))

    def test_combined_shear(self):
        matrix = shearing_matrix(1, 1)
        # x' = 3 + 1 * 4, y' = 4 + 1 * 3
        self.assert_close_point(apply_transform(matrix, (3, 4)), (7, 7))

    def test_zero_shear(self):
        self.assert_close_matrix(shearing_matrix(0, 0), identity_matrix())
        self.assert_close_point(apply_transform(shearing_matrix(0, 0), (6, -2)), (6, -2))


class TestMatrixMultiplication(TransformationTestCase):
    def test_multiplication_by_identity(self):
        translation = translation_matrix(4, -5)
        self.assert_close_matrix(matrix_multiply(identity_matrix(), translation), translation)
        self.assert_close_matrix(matrix_multiply(translation, identity_matrix()), translation)

    def test_known_numeric_product(self):
        left = [
            [1, 2, 0],
            [3, 4, 0],
            [0, 0, 1],
        ]
        right = [
            [5, 0, 1],
            [0, 6, 2],
            [0, 0, 1],
        ]
        self.assert_close_matrix(
            matrix_multiply(left, right),
            [
                [5, 12, 5],
                [15, 24, 11],
                [0, 0, 1],
            ],
        )

    def test_composition_of_two_transformations(self):
        translate_then_rotate = matrix_multiply(
            rotation_matrix(90, degrees=True),
            translation_matrix(1, 0),
        )
        self.assert_close_point(apply_transform(translate_then_rotate, (1, 0)), (0, 2))

    def test_composition_of_three_transformations(self):
        combined = matrix_multiply(
            scaling_matrix(2, 2),
            matrix_multiply(
                rotation_matrix(90, degrees=True),
                translation_matrix(1, 0),
            ),
        )
        # (1, 0) -> (2, 0) -> (0, 2) -> (0, 4)
        self.assert_close_point(apply_transform(combined, (1, 0)), (0, 4))

    def test_right_matrix_is_applied_first(self):
        translate = translation_matrix(1, 0)
        rotate = rotation_matrix(90, degrees=True)
        translate_then_rotate = matrix_multiply(rotate, translate)
        rotate_then_translate = matrix_multiply(translate, rotate)
        self.assert_close_point(apply_transform(translate_then_rotate, (1, 0)), (0, 2))
        self.assert_close_point(apply_transform(rotate_then_translate, (1, 0)), (1, 1))

    def test_inputs_remain_unchanged(self):
        left = [
            [1.0, 2.0, 3.0],
            [4.0, 5.0, 6.0],
            [7.0, 8.0, 9.0],
        ]
        right = [
            [9.0, 8.0, 7.0],
            [6.0, 5.0, 4.0],
            [3.0, 2.0, 1.0],
        ]
        left_before = [row[:] for row in left]
        right_before = [row[:] for row in right]
        product = matrix_multiply(left, right)
        product[0][0] = 12345.0
        self.assertEqual(left, left_before)
        self.assertEqual(right, right_before)

    def test_incompatible_dimensions_are_rejected(self):
        with self.assertRaises(ValueError):
            matrix_multiply([[1, 0], [0, 1]], identity_matrix())

    def test_matrix_times_column(self):
        product = matrix_multiply(translation_matrix(5, 3), [[2], [4], [1]])
        self.assert_close_matrix(product, [[7], [7], [1]])


class TestInversion(TransformationTestCase):
    def test_translation_inverse(self):
        matrix = translation_matrix(4, -2)
        self.assert_close_matrix(matrix_inverse(matrix), translation_matrix(-4, 2))
        before = [row[:] for row in matrix]
        matrix_inverse(matrix)
        self.assertEqual(matrix, before)

    def test_rotation_inverse(self):
        matrix = rotation_matrix(35, degrees=True)
        self.assert_close_matrix(matrix_inverse(matrix), rotation_matrix(-35, degrees=True))

    def test_scaling_inverse(self):
        matrix = scaling_matrix(-2, 4)
        self.assert_close_matrix(matrix_inverse(matrix), scaling_matrix(-0.5, 0.25))

    def test_shearing_inverse(self):
        matrix = shearing_matrix(0.3, -0.4)
        determinant = 1.0 - 0.3 * -0.4
        expected = [
            [1.0 / determinant, -0.3 / determinant, 0.0],
            [0.4 / determinant, 1.0 / determinant, 0.0],
            [0.0, 0.0, 1.0],
        ]
        self.assert_close_matrix(matrix_inverse(matrix), expected)

    def test_matrix_times_its_inverse_is_identity(self):
        samples = [
            translation_matrix(-6, 2.5),
            rotation_matrix(127, degrees=True),
            scaling_matrix(1.5, -0.5),
            shearing_matrix(-0.2, 0.7),
            [
                [1.0, 2.0, 3.0],
                [0.0, 1.0, 4.0],
                [5.0, 6.0, 0.0],
            ],
        ]
        for matrix in samples:
            with self.subTest(matrix=matrix):
                self.assert_close_identity(matrix_multiply(matrix, matrix_inverse(matrix)))
                self.assert_close_identity(matrix_multiply(matrix_inverse(matrix), matrix))

    def test_singular_matrix_is_rejected(self):
        singular = [
            [1.0, 2.0, 3.0],
            [2.0, 4.0, 6.0],
            [0.0, 0.0, 1.0],
        ]
        with self.assertRaises(ValueError) as caught:
            matrix_inverse(singular)
        self.assertIn("singular", str(caught.exception).lower())

    def test_non_invertible_shear_is_rejected(self):
        # det = 1 - shx * shy = 1 - 2 * 0.5 = 0
        with self.assertRaises(ValueError):
            matrix_inverse(shearing_matrix(2, 0.5))

    def test_inverse_composite_reverses_order(self):
        first = translation_matrix(2, -3)
        second = rotation_matrix(90, degrees=True)
        third = scaling_matrix(2, 0.5)
        factors = [first, second, third]

        forward = matrix_multiply(first, matrix_multiply(second, third))
        inverse = inverse_composite_transform(factors)
        self.assert_close_identity(matrix_multiply(forward, inverse))
        self.assert_close_identity(matrix_multiply(inverse, forward))

        reversed_inverses = matrix_multiply(
            matrix_inverse(third),
            matrix_multiply(matrix_inverse(second), matrix_inverse(first)),
        )
        original_order_inverses = matrix_multiply(
            matrix_inverse(first),
            matrix_multiply(matrix_inverse(second), matrix_inverse(third)),
        )
        self.assert_close_matrix(inverse, reversed_inverses)
        self.assertGreater(
            abs(inverse[0][2] - original_order_inverses[0][2]),
            1e-6,
        )

        start = (4, -2)
        moved = apply_transform(forward, start)
        restored = apply_transform(inverse, moved)
        self.assert_close_point(restored, start)

    def test_singular_composite_is_rejected(self):
        with self.assertRaises(ValueError) as caught:
            inverse_composite_transform(
                [translation_matrix(1, 1), scaling_matrix(0, 2)]
            )
        self.assertIn("singular", str(caught.exception).lower())

    def test_empty_composite_is_rejected(self):
        with self.assertRaises(ValueError):
            inverse_composite_transform([])


class TestPointTransformation(TransformationTestCase):
    def test_documented_translation_example(self):
        matrix = [
            [1, 0, 5],
            [0, 1, 3],
            [0, 0, 1],
        ]
        self.assert_close_point(apply_transform(matrix, (2, 4)), (7, 7))

    def test_multiple_points_keep_order(self):
        matrix = rotation_matrix(180, degrees=True)
        points = [(1, 2), (0, 0), (-1, 4)]
        transformed = apply_transform_to_points(matrix, points)
        self.assert_close_point(transformed[0], (-1, -2))
        self.assert_close_point(transformed[1], (0, 0))
        self.assert_close_point(transformed[2], (1, -4))

    def test_homogeneous_coordinate_is_validated(self):
        # Bottom row sends w to 0 for every Cartesian point.
        invalid = [
            [1.0, 0.0, 0.0],
            [0.0, 1.0, 0.0],
            [0.0, 0.0, 0.0],
        ]
        with self.assertRaises(ValueError) as caught:
            apply_transform(invalid, (1, 1))
        self.assertIn("homogeneous", str(caught.exception).lower())

    def test_point_must_have_two_coordinates(self):
        with self.assertRaises(ValueError):
            apply_transform(identity_matrix(), (1, 2, 3))


class TestReflection(TransformationTestCase):
    def test_lecturer_point(self):
        matrix = reflect_about_line(1, 1)
        self.assert_close_point(apply_transform(matrix, (4, 1)), (0, 5))

    def test_lecturer_composite_matrix(self):
        theta = math.atan(1)
        composed = translation_matrix(0, 1)
        composed = matrix_multiply(composed, rotation_matrix(theta))
        composed = matrix_multiply(composed, reflection_x_matrix())
        composed = matrix_multiply(composed, rotation_matrix(-theta))
        composed = matrix_multiply(composed, translation_matrix(0, -1))

        result = reflect_about_line(1, 1)
        expected = [
            [0, 1, -1],
            [1, 0, 1],
            [0, 0, 1],
        ]
        self.assert_close_matrix(result, composed)
        self.assert_close_matrix(result, expected)

    def test_reflecting_the_lecturer_point_again(self):
        matrix = reflect_about_line(1, 1)
        once = apply_transform(matrix, (4, 1))
        twice = apply_transform(matrix, once)
        self.assert_close_point(once, (0, 5))
        self.assert_close_point(twice, (4, 1))

    def test_point_on_the_line_stays_put(self):
        matrix = reflect_about_line(1, 1)
        self.assert_close_point(apply_transform(matrix, (0, 1)), (0, 1))
        self.assert_close_point(apply_transform(matrix, (2, 3)), (2, 3))

    def test_horizontal_line(self):
        matrix = reflect_about_line(0, 3)
        # y' = 2 * 3 - y
        self.assert_close_point(apply_transform(matrix, (1, 1)), (1, 5))
        self.assert_close_point(apply_transform(matrix, (4, 3)), (4, 3))

    def test_x_axis(self):
        matrix = reflect_about_line(0, 0)
        self.assert_close_matrix(matrix, reflection_x_matrix())
        self.assert_close_point(apply_transform(matrix, (2, 4)), (2, -4))

    def test_y_axis(self):
        matrix = reflect_about_vertical_line(0)
        self.assert_close_matrix(matrix, reflection_y_matrix())
        self.assert_close_point(apply_transform(matrix, (2, 4)), (-2, 4))
        self.assert_close_point(apply_transform(matrix, apply_transform(matrix, (2, 4))), (2, 4))

    def test_vertical_line(self):
        matrix = reflect_about_vertical_line(4)
        self.assert_close_point(apply_transform(matrix, (1, 2)), (7, 2))
        self.assert_close_point(apply_transform(matrix, (4, -5)), (4, -5))

    def test_positive_slope(self):
        matrix = reflect_about_line(1, 0)
        self.assert_close_point(apply_transform(matrix, (3, 1)), (1, 3))
        steep = reflect_about_line(0.5, -2)
        for point in [(0, 0), (4, 1), (-3, 2), (2, -1)]:
            self.assert_close_point(
                apply_transform(steep, point),
                algebraic_reflection(0.5, -2, point),
            )

    def test_negative_slope(self):
        matrix = reflect_about_line(-1, 0)
        self.assert_close_point(apply_transform(matrix, (3, 1)), (-1, -3))
        other = reflect_about_line(-2, 0.5)
        for point in [(0, 0), (4, 1), (-3, 2), (1, -4)]:
            expected = algebraic_reflection(-2, 0.5, point)
            self.assert_close_point(apply_transform(other, point), expected)
            self.assert_close_point(
                apply_transform(other, apply_transform(other, point)),
                point,
            )

    def test_infinite_slope_is_rejected(self):
        with self.assertRaises(ValueError) as caught:
            reflect_about_line(math.inf, 0)
        message = str(caught.exception).lower()
        self.assertIn("vertical", message)
        self.assertIn("finite", message)

    def test_reflection_twice_matches_algebraic_formula(self):
        matrix = reflect_about_line(1, 1)
        for point in [(4, 1), (0, 5), (-2, 3), (5, -4)]:
            once = apply_transform(matrix, point)
            self.assert_close_point(once, algebraic_reflection(1, 1, point))
            self.assert_close_point(apply_transform(matrix, once), point)


class TestModuleBoundaries(TransformationTestCase):
    def test_no_canvas_or_third_party_dependency(self):
        import inspect

        source = inspect.getsource(transformations)
        self.assertNotIn("shared_canvas", source)
        self.assertNotIn("numpy", source)
        self.assertNotIn("PIL", source)

    def test_task2_style_import(self):
        from Task4.transformations import (
            apply_transform as imported_apply,
            matrix_multiply as imported_multiply,
            rotation_matrix as imported_rotation,
        )

        centre_x, centre_y = 10, -4
        orbit = matrix_multiply(
            translation_matrix(centre_x, centre_y),
            matrix_multiply(
                imported_rotation(60, degrees=True),
                translation_matrix(-centre_x, -centre_y),
            ),
        )
        moved = imported_apply(orbit, (centre_x + 1, centre_y))
        angle = math.radians(60)
        expected = (
            centre_x + math.cos(angle),
            centre_y + math.sin(angle),
        )
        self.assert_close_point(moved, expected)


if __name__ == "__main__":
    unittest.main()
