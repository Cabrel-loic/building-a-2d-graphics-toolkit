"""Task 4 of the 2D graphics toolkit.

The matrix functions live in ``Task4.transformations`` and are re-exported
here. The solar-system animation is in ``solar_system``, ``renderer``,
``animation`` and ``demo``. Those modules are not imported here, so loading
this package does not load the canvas.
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
