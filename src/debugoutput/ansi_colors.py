"""
print("\033[1;32;40m Bright Green  \n")

The above ANSI escape code will set the text colour to bright green. The format is;
    \033[  Escape code, this is always the same  (OSX \x1b)
    1 = Style, 1 for normal.
    32 = Text colour, 32 for bright green.
    40m = Background colour, 40 is for black.
"""

class Colors:
    ESCAPE_CODE = '\x1b['
    SEPARATOR = ';'
    GRAPHIC_MODE_ON = 'm'

    GRAY = '30'
    RED = '31'
    GREEN = '32'
    YELLOW = '33'
    BLUE = '34'
    VIOLET = '35'
    CYAN = '36'
    WHITE = '37'

    BG_BLACK = '40'
    BG_RED = '41'
    BG_GREEN = '42'
    BG_YELLOW = '43'
    BG_BLUE = '44'
    BG_VIOLET = '45'
    BG_CYAN = '46'
    BG_GRAY = '47'
    BG_WHITE = '47'

    """ no attributes """
    FONT_NORMAL = '0'

    FONT_BOLD = '1'
    FONT_FADED = '2'
    FONT_NOT_BOLD = '22'
    FONT_ITALIC = '3'
    FONT_NOT_ITALIC = '23'
    FONT_UNDERLINE = '4'
    FONT_NOT_UNDERLINE = '24'

    """ All atributes off """
    RESET = '0'
    """ TODO: Remove this """
    RESET_COLOR = '0m'

    def __init__(self):
        pass
