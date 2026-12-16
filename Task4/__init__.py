"""Homogeneous 2D transformations for the graphics toolkit.

The functions live in ``Task4.transformations``. This package calculates
matrices and points. It does not draw pixels and it does not import the canvas.
"""

from .transformations import (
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

__all__ = [
    "apply_transform",
    "apply_transform_to_points",
    "identity_matrix",
    "inverse_composite_transform",
    "matrix_inverse",
    "matrix_multiply",
    "reflect_about_line",
    "reflect_about_vertical_line",
    "reflection_x_matrix",
    "reflection_y_matrix",
    "rotation_matrix",
    "scaling_matrix",
    "shearing_matrix",
    "translation_matrix",
]
