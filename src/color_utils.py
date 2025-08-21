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

    see: Pre-defined color names https://www.tcl.tk/man/tcl/TkCmd/colors.html
        systemWindowBackgroundColor -> ?, ?, ?, True OSX Mojave
    @param root: tk root
    @param text:
    @return: rgb tuple: int + Success: Bool
    """
    if not text:
        return 0, 0, 0, False

    success = True
    r, g, b = 0, 0, 0
    try:
        if text[0] == '#':
            length = len(text)
            if length == 4 or length == 7:
                r, g, b = ImageColor.getcolor(text, "RGB")
            else:
                return 0, 0, 0, False
        else:
            r16, g16, b16 = root.winfo_rgb(text)
            r = r16 // 256
            g = g16 // 256
            b = b16 // 256
    except:
        success = False
    return r, g, b, success


def is_dark_theme(root, style):
    """
    Uses the background color of a button as an indicator of light/dark mode.
    This is vulnerable to any custom updates to the button background or 'unusual' theme color schemes.
    @param root: tk root
    @param style:
    @return: Bool - True is Dark
    """
    # Can return literal e.g. '#d9d9d9', or 'name' e.g. Mac with aqua theme 'systemWindowBackgroundColor'
    bk = style.lookup('TButton', 'background')
    print(bk)

    result = False
    r, g, b, success = color_string_to_rgb8(root, bk)

    if success:
        result = is_color_dark(r, g, b)

    return result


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
