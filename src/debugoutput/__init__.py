"""debugoutput -- a small, colorful console debug logger.

    from debugoutput import DebugOutput
    d = DebugOutput()
    d.info("hello")
"""

from .debug_output import DebugOutput, TAG_WIDTH, DEFAULT_METHOD_PADDING
from .ansi_colors import Colors

__all__ = ["DebugOutput", "Colors", "TAG_WIDTH", "DEFAULT_METHOD_PADDING"]
__version__ = "0.1.0"
