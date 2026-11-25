from PIL import ImageColor, ImageGrab


def luminance_from_rgb8(r, g, b):
    """
    The loadings for the r, g, b weightings is hotly contested:
    https://stackoverflow.com/questions/596216/formula-to-determine-perceived-brightness-of-rgb-color
    @param r: 0-255
    @param g: 0-255
    @param b: 0-255
    @return: 0 - 255
    """
    import math
    lum = math.sqrt((0.299 * r * r) + (0.587 * g * g) + (0.114 * b * b))
    return lum


def is_color_dark(r, g, b):
    lum = luminance_from_rgb8(r, g, b)
    return lum < 127


def color_string_to_rgb8(root, text):
    """
    #ff0000     -> 255, 0, 0, True
    #0f0        -> 0, 255, 0, True
    yellow      -> 255, 255, 0, True
    non-color   -> 0, 0, 0, False (False = failure)

    Named colours are resolved by Qt (SVG colour names).
    @param root: unused (kept for API compatibility - was the tk root)
    @param text:
    @return: rgb tuple: int + Success: Bool
    """
    if not text:
        return 0, 0, 0, False

    if text[0] == '#' and len(text) not in (4, 7):
        return 0, 0, 0, False

    from PySide6.QtGui import QColor
    color = QColor(text)
    if not color.isValid():
        return 0, 0, 0, False
    return color.red(), color.green(), color.blue(), True


def is_dark_theme(root=None, style=None):
    """
    Uses the (Qt) window colour as an indicator of light/dark mode.
    @return: Bool - True is Dark
    """
    from PySide6.QtGui import QGuiApplication
    app = QGuiApplication.instance()
    if app is None:
        return False
    c = app.palette().window().color()
    return is_color_dark(c.red(), c.green(), c.blue())


def grab_screen_color(x, y):
    """
    Grab the color of the pixel at (x, y) on the screen. *** UNTESTED ***
    Source:
    https://www.reddit.com/r/Python/comments/jks6sp/made_a_color_picker_to_get_any_color_on_the_screen/
    @param x:
    @param y:
    @return:
    """
    im = ImageGrab.grab(bbox=(x, y, x + 1, y + 1))
    rgbim = im.convert('RGB')
    r, g, b = rgbim.getpixel((0, 0))
    print('rgb value: ', (r, g, b))


def hex_to_rgba_tuple(color: str):
    """
    Convert a hex color string to an RGBA tuple.
    Skips leading '#' if present, and expands shorthand hex notation.
    If the hex color is 3 or 4 characters long, it expands to 6 or 8 characters respectively.
    If the hex color is 6 characters long, it assumes full opacity (alpha = 255).
    If the hex color is 8 characters long, it includes the alpha channel.
    Raises ValueError if the hex color length is not 3, 4, 6, or 8 characters.

    :param color: Hex color string, e.g. '#ff0000' or 'ff0000'
    :return: Tuple of (R, G, B)
    """
    if color.startswith('#'):
        color = color[1:]

    length = len(color)

    if length not in (3, 4, 6, 8):
        raise ValueError(f"Invalid hex color length: {length}. Expected 3, 4, 6, or 8 characters.")

    if length == 3 or length == 4:
        # Expand shorthand hex (e.g. 'f00' to 'ff0000')
        color = ''.join(c * 2 for c in color)

    if len(color) == 6:
        # If no alpha channel is provided, assume fully opaque
        color += 'ff'

    return tuple(int(color[i:i + 2], 16) for i in (0, 2, 4, 6))
