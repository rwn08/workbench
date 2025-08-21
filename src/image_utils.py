from PIL import Image

from color_utils import hex_to_rgba_tuple


def create_checkerboard_image(size: tuple[int, int], c1=(0xa0, 0xa0, 0xa0, 255), c2=(0xd0, 0xd0, 0xd0, 255), c_size=8):
    """
    Create a checkered background image for given size.

    @param size: Size of the image as a tuple (width, height).
    @param c1: Color for the first square (default gray).
    @param c2: Color for the second square (default light gray).
    @param c_size: Size of each square in the checkered pattern (default 8).
    @return: A new image with a checkered background.
    """
    if not isinstance(size, tuple) or len(size) != 2:
        raise ValueError("Size must be a tuple of (width, height)")
    width, height = size

    checkered_bg = Image.new('RGBA', size, c1)
    for y in range(0, height, c_size):
        for x in range(0, width, c_size):
            if (x // c_size + y // c_size) % 2 == 0:
                checkered_bg.paste(c2, (x, y, x + c_size, y + c_size))
    return checkered_bg


def add_padding(image, *, left=0, top=0, right=0, bottom=0,
                color: tuple[int, int, int, int] | str = (255, 255, 255, 0)):
    """
    Add padding around the image.
    @param image: The input image.
    @param padding: The amount of padding to add (in pixels).
    @return: A new image with padding added.
    """
    width, height = image.size

    if isinstance(color, str):
        color = hex_to_rgba_tuple(color)

    new_image = Image.new('RGBA', (width + left + right, height + top + bottom), color)
    new_image.paste(image, (left, top))
    return new_image
