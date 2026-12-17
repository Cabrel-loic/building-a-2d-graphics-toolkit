"""Shared pixel canvas using mathematical coordinates (y increases upwards).

Pillow is used only to create the image, set/read individual pixels, display,
and save the image. No built-in line or shape drawing functions are used.
"""

from PIL import Image


class Canvas:
    def __init__(self, width, height, background=(255, 255, 255),
                 origin_x=0, origin_y=None):
        if width <= 0 or height <= 0:
            raise ValueError("Canvas width and height must be positive integers.")

        self.width = int(width)
        self.height = int(height)
        self.origin_x = int(origin_x)
        # Default mathematical origin is bottom-left.
        self.origin_y = self.height - 1 if origin_y is None else int(origin_y)
        self.background = self._validate_colour(background)
        self.image = Image.new("RGB", (self.width, self.height), self.background)

    @staticmethod
    def _validate_colour(colour):
        """Accept an RGB tuple/list such as (255, 0, 0)."""
        if (not isinstance(colour, (tuple, list)) or len(colour) != 3
                or any(not isinstance(v, int) or v < 0 or v > 255 for v in colour)):
            raise ValueError("Colour must be an RGB tuple/list of three integers from 0 to 255.")
        return tuple(colour)

    def convert_coordinates(self, x, y):
        """Convert mathematical (x,y), with y-up, to image (column,row), with y-down."""
        return self.origin_x + int(x), self.origin_y - int(y)

    def set_pixel(self, x, y, colour=(0, 0, 0)):
        """Set one mathematical pixel. Return True if inside the canvas, else False."""
        colour = self._validate_colour(colour)
        px, py = self.convert_coordinates(x, y)
        if 0 <= px < self.width and 0 <= py < self.height:
            self.image.putpixel((px, py), colour)
            return True
        return False

    def get_pixel(self, x, y):
        """Read one mathematical pixel; return None if outside the canvas."""
        px, py = self.convert_coordinates(x, y)
        if 0 <= px < self.width and 0 <= py < self.height:
            return self.image.getpixel((px, py))
        return None

    def clear_canvas(self, colour=None):
        """Fill the entire canvas with the supplied colour or original background."""
        fill = self.background if colour is None else self._validate_colour(colour)
        self.image = Image.new("RGB", (self.width, self.height), fill)

    def display_canvas(self):
        self.image.show()

    def save_canvas(self, filename="output.png"):
        self.image.save(filename)

    def image_coordinates(self, x, y):
        """Public helper useful for tests/debugging."""
        return self.convert_coordinates(x, y)
