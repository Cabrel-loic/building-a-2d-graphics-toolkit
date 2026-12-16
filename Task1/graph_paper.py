"""Graph-paper illustration: a 20 by 20 dotted grid with solid 3-pixel axes.

A 20 by 20 sheet is 20 unit intervals on each axis, centred on the origin.
Grid lines therefore lie on the integers from -10 to 10 inclusive: 21 lines
horizontally and 21 lines vertically. The lines y = 0 and x = 0 are the axes.
They are solid and three pixels thick. Every other grid line is dotted.

Lines run from the negative end toward the positive end, so a dotted pattern
starts at the left of a horizontal line and at the bottom of a vertical line.
Spacing is in canvas pixels per grid unit. It should be larger than the axis
half-width so the thick axes do not cover the neighbouring grid lines.
"""

import os

from line_styles import draw_dotted_line, draw_thick_line


DEFAULT_CELLS = 20
DEFAULT_SPACING = 24
DEFAULT_MARGIN = 36
DEFAULT_AXIS_WIDTH = 3
DOTTED_PATTERN = "10001000"
GRID_COLOUR = (55, 95, 145)
AXIS_COLOUR = (12, 12, 12)
BACKGROUND = (255, 255, 255)


def _require_even_cells(cells):
    if isinstance(cells, bool) or not isinstance(cells, int) or cells < 2 or cells % 2 != 0:
        raise ValueError("cells must be an even integer of at least 2.")
    return cells // 2


def _require_positive_int(value, name):
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError(f"{name} must be a positive integer.")
    return value


def _require_non_negative_int(value, name):
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{name} must be a non-negative integer.")
    return value


def draw_graph_paper(canvas, cells=DEFAULT_CELLS, spacing=DEFAULT_SPACING,
                     axis_width=DEFAULT_AXIS_WIDTH, dotted_pattern=DOTTED_PATTERN,
                     grid_colour=GRID_COLOUR, axis_colour=AXIS_COLOUR):
    """Draw the dotted grid and the solid axes onto an existing canvas.

    The canvas origin should sit on mathematical (0, 0), with enough room
    for coordinates from -half*spacing to +half*spacing, plus the axis thickness.
    """
    half = _require_even_cells(cells)
    spacing = _require_positive_int(spacing, "spacing")
    axis_width = _require_positive_int(axis_width, "axis_width")
    extent = half * spacing

    for step in range(-half, half + 1):
        if step == 0:
            continue
        position = step * spacing
        draw_dotted_line(canvas, -extent, position, extent, position,
                         pattern=dotted_pattern, colour=grid_colour)
        draw_dotted_line(canvas, position, -extent, position, extent,
                         pattern=dotted_pattern, colour=grid_colour)

    # Axes are drawn after the grid so the centre lines stay solid.
    draw_thick_line(canvas, -extent, 0, extent, 0,
                    width=axis_width, colour=axis_colour)
    draw_thick_line(canvas, 0, -extent, 0, extent,
                    width=axis_width, colour=axis_colour)
    return canvas


def make_graph_paper(cells=DEFAULT_CELLS, spacing=DEFAULT_SPACING, margin=DEFAULT_MARGIN,
                     axis_width=DEFAULT_AXIS_WIDTH, dotted_pattern=DOTTED_PATTERN,
                     grid_colour=GRID_COLOUR, axis_colour=AXIS_COLOUR,
                     background=BACKGROUND):
    """Create a canvas and draw a centred sheet of graph paper on it."""
    from shared_canvas import Canvas

    half = _require_even_cells(cells)
    spacing = _require_positive_int(spacing, "spacing")
    margin = _require_non_negative_int(margin, "margin")
    extent = half * spacing
    span = extent + margin
    size = 2 * span + 1
    canvas = Canvas(size, size, background=background, origin_x=span, origin_y=span)
    draw_graph_paper(canvas, cells=cells, spacing=spacing, axis_width=axis_width,
                     dotted_pattern=dotted_pattern, grid_colour=grid_colour,
                     axis_colour=axis_colour)
    return canvas


def save_graph_paper(filename, **kwargs):
    """Draw the default sheet (or kwargs overrides) and save it."""
    directory = os.path.dirname(os.path.abspath(filename))
    if directory:
        os.makedirs(directory, exist_ok=True)
    canvas = make_graph_paper(**kwargs)
    canvas.save_canvas(filename)
    return canvas
