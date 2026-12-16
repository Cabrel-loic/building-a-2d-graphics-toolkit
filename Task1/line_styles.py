"""Dashed, dotted and thick lines built on Bresenham's integer algorithm.

Every coloured pixel is written with canvas.set_pixel(). The centre line is
always the pixel list returned by bresenham_line().
"""

from bresenham import bresenham_line


def validate_bit_pattern(pattern):
    """Return pattern when it is a non-empty string of 0s and 1s that draws something."""
    if not isinstance(pattern, str) or pattern == "":
        raise ValueError("Bit pattern must be a non-empty string of 0s and 1s.")
    if any(bit not in "01" for bit in pattern):
        raise ValueError("Bit pattern must contain only the characters '0' and '1'.")
    if "1" not in pattern:
        raise ValueError("Bit pattern must contain at least one '1'.")
    return pattern


def draw_patterned_line(canvas, x1, y1, x2, y2, pattern, colour=(0, 0, 0)):
    """Colour Bresenham pixels selected by a repeating bit pattern.

    Pixel i along the line, starting at (x1, y1), is drawn when
    pattern[i % len(pattern)] == '1' and skipped when it is '0'.
    Returns the pixels that were actually written.
    """
    pattern = validate_bit_pattern(pattern)
    centres = bresenham_line(canvas, x1, y1, x2, y2, plot=False)
    drawn = []
    for index, (x, y) in enumerate(centres):
        if pattern[index % len(pattern)] == "1" and canvas.set_pixel(x, y, colour):
            drawn.append((x, y))
    return drawn


def draw_dashed_line(canvas, x1, y1, x2, y2, pattern="11110000", colour=(0, 0, 0)):
    """Draw a dashed line. The default pattern is four pixels on, four pixels off."""
    return draw_patterned_line(canvas, x1, y1, x2, y2, pattern, colour)


def draw_dotted_line(canvas, x1, y1, x2, y2, pattern="10001000", colour=(0, 0, 0)):
    """Draw a dotted line by plotting the pattern's '1' pixels. No circles are used."""
    return draw_patterned_line(canvas, x1, y1, x2, y2, pattern, colour)


def _require_positive_int(value, name):
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError(f"{name} must be a positive integer.")
    return value


def thickness_offsets(width):
    """Offsets of a perpendicular span of the given width, centred on the Bresenham pixel.

    Odd widths are symmetric about the centre pixel:
        width 1 -> [0]
        width 3 -> [-1, 0, 1]
        width 5 -> [-2, -1, 0, 1, 2]

    Even widths place the extra pixel on the negative side of the
    perpendicular axis (negative y on a shallow line, negative x on a steep line):
        width 2 -> [-1, 0]
        width 4 -> [-2, -1, 0, 1]
    """
    width = _require_positive_int(width, "width")
    half = width // 2
    return range(-half, width - half)


def draw_thick_line(canvas, x1, y1, x2, y2, width=3, colour=(0, 0, 0)):
    """Draw a line of `width` pixels as spans perpendicular to the major axis.

    The major axis is x when abs(dx) >= abs(dy), including exact diagonals
    and single points. Each Bresenham pixel then grows into a vertical span.
    The major axis is y when abs(dy) > abs(dx), and each pixel grows into a
    horizontal span. Width 1 is an ordinary Bresenham line.

    Pixels that fall outside the canvas are skipped. Returns the pixels written.
    """
    offsets = list(thickness_offsets(width))
    centres = bresenham_line(canvas, x1, y1, x2, y2, plot=False)
    steep = abs(y2 - y1) > abs(x2 - x1)
    drawn = []
    for x, y in centres:
        for offset in offsets:
            px, py = (x + offset, y) if steep else (x, y + offset)
            if canvas.set_pixel(px, py, colour):
                drawn.append((px, py))
    return drawn
