#!/usr/bin/env python
"""Displays info about variables or objects on the console.

First you need to create an instance of the class DebugOutput, as in:

    d = DebugOutput()

The output includes module name is available, the calling method and line number; it can
also show timestamps if told so

With the created instance just add something to be output; a variable, a string, an object

    ...
    foo = 'bar'
    ...

d.info(foo, show_type=True)
will output

    [   my_module_name|my_function:133] <class 'str'> bar

d.info(foo)
will output

    [   my_module_name|my_function:133] bar


Other included methods are: data, status, success, error, warn, warning
"""

import os
import inspect
import datetime
import sys
from .ansi_colors import Colors


# Absolute, case-normalized path of this file. Any stack frame originating here
# is internal to the logger and is skipped when locating the real caller.
_SRCFILE = os.path.normcase(os.path.abspath(__file__))


# Module-level constants for default values
DEFAULT_METHOD_PADDING = 20  # left padding for method's name
TAG_WIDTH = 25  # default tag width; longer tags are truncated unless a wider value is passed to __init__

# Color is emitted only when stdout is a real terminal AND the user hasn't
# opted out via NO_COLOR. Per the NO_COLOR standard (https://no-color.org/),
# the variable disables color whenever it is present, regardless of its value.
_IS_TTY = hasattr(sys.stdout, 'isatty') and sys.stdout.isatty()
_USE_COLOR = _IS_TTY and 'NO_COLOR' not in os.environ

class DebugOutput:
    DEFAULT_METHOD_PADDING = DEFAULT_METHOD_PADDING
    TAG_WIDTH = TAG_WIDTH
    SILENT = False  # no output
    TIMESTAMP = False  # includes datetime on output

    def __init__(
        self,
        tag_width=None,
        method_padding=DEFAULT_METHOD_PADDING,
        silent=SILENT,
        show_timestamp=TIMESTAMP,
    ):
        self.tag_width = tag_width if tag_width is not None else TAG_WIDTH
        self.method_padding = method_padding
        self.silent = silent
        self.show_timestamp = show_timestamp

    def __call__(self, *args, **kwargs):
        """If just calling a class instance as function.
        Ex:
            _d = DebugOutput()
            _d(var1,var2,var3)
            ...
            _d()
        """
        if args:
            for arg in args:
                self.__debug(arg, show_type=True)
        else:
            self.simple()

        if kwargs:
            self.data("kwargs %s" % kwargs)

    def set_theme(self, theme="dark"):
        self.theme = theme

    def colored_text(
        self, font=Colors.FONT_NOT_BOLD, message_color=Colors.WHITE, message=None
    ):
        if message is None:
            return ""

        # Disable colors if not running in a TTY (e.g., in tests or piped output)
        if not _USE_COLOR:
            return message

        # Sequence: ESC[<color>;<font>m  <message>  ESC[0m
        # NOTE: RESET (='0') here, not RESET_COLOR (='0m'); the trailing literal
        # 'm' below already terminates the reset. Using '0m' would emit '0mm'
        # and print a stray 'm' after every segment.
        return "%s%s;%sm%s%s%sm" % (
            Colors.ESCAPE_CODE,
            message_color,
            font,
            message,
            Colors.ESCAPE_CODE,
            Colors.RESET,
        )

    def get_color(
        self,
        font=Colors.FONT_NORMAL,
        message_color=Colors.BG_WHITE,
        background_color=Colors.BG_BLACK,
    ):
        if not _USE_COLOR:
            return ""
        return "%s%s" % (
            Colors.ESCAPE_CODE,
            Colors.SEPARATOR.join(
                [str(font), str(message_color), str(background_color)]
            ),
        )

    def reset_color(self):
        if not _USE_COLOR:
            return ""
        return "%s%s" % (Colors.ESCAPE_CODE, Colors.RESET_COLOR)

    def info(self, message=None, show_type=False):
        self.__debug(message=message, show_type=show_type, message_color=Colors.WHITE)

    def data(self, message=None, show_type=True):
        self.__debug(message=message, show_type=show_type, message_color=Colors.VIOLET)

    def status(self, message=None, show_type=False):
        self.__debug(message=message, show_type=show_type, message_color=Colors.CYAN)

    def error(self, message=None, show_type=False):
        self.__debug(message=message, show_type=show_type, message_color=Colors.RED)

    def success(self, message=None, show_type=False):
        self.__debug(message=message, show_type=show_type, message_color=Colors.GREEN)

    def warn(self, message=None, show_type=False):
        self.__debug(message=message, show_type=show_type, message_color=Colors.YELLOW)

    def warning(self, message=None, show_type=False):
        self.__debug(message=message, show_type=show_type, message_color=Colors.YELLOW)

    def simple(self):
        if self.silent:
            return

        self._update_context()

        print(
            "%s%s%s%s%s"
            % (
                self.colored_text(font=Colors.FONT_FADED, message="["),
                self.colored_text(
                    message_color=Colors.WHITE, message=self.get_method_and_filename()
                ),
                self.colored_text(font=Colors.FONT_FADED, message=":"),
                self.colored_text(
                    font=Colors.FONT_FADED,
                    message_color=Colors.WHITE,
                    message="%3s" % self.line_number,
                ),
                self.colored_text(font=Colors.FONT_FADED, message="]"),
            )
        )

    def help(self):
        print(
            "\nCreate an instance of the class DebugOutput\nas in:\n\td = DebugOutput()\n\n"
        )
        print(
            "The output includes module name is available, the calling method and line number; it can also"
        )
        print("show timestamps if told so.")

        print(
            "\nWith the created instance just add something to be output; a variable, a string, an object"
        )
        print(
            "\n\n%s\n%s\n"
            % (
                self.colored_text(
                    message_color=Colors.CYAN, message="d.info(foo, show_type=True)"
                ),
                "will output",
            )
        )

        foo = "bar"
        self.info(foo, show_type=True)

        print(
            "\n\n%s\n%s\n"
            % (
                self.colored_text(message_color=Colors.CYAN, message="d.info(foo)"),
                "will output",
            )
        )
        self.info(foo)
        print(
            "\nOther included methods are: data, status, success, error, warn, warning\n\n"
        )

    def __debug(self, message=None, show_type=False, message_color=None):
        if self.silent:
            return

        if message_color is None:
            message_color = Colors.WHITE

        if isinstance(message, str) and message.lower() == "help":
            self.help()
            return

        self._update_context()

        if show_type:
            print(
                "%s%s%s%s%s %s %s"
                % (
                    self.colored_text(font=Colors.FONT_FADED, message="["),
                    self.colored_text(
                        message_color=Colors.WHITE,
                        message=self.get_method_and_filename(),
                    ),
                    self.colored_text(font=Colors.FONT_FADED, message=":"),
                    self.colored_text(
                        font=Colors.FONT_FADED,
                        message_color=Colors.WHITE,
                        message="%3s" % self.line_number,
                    ),
                    self.colored_text(font=Colors.FONT_FADED, message="]"),
                    self.colored_text(
                        font=Colors.FONT_FADED,
                        message_color=Colors.WHITE,
                        message=type(message),
                    ),
                    self.colored_text(
                        font=Colors.FONT_NOT_BOLD,
                        message_color=message_color,
                        message=message,
                    ),
                )
            )

        else:
            print(
                "%s%s%s%s%s %s"
                % (
                    self.colored_text(font=Colors.FONT_FADED, message="["),
                    self.colored_text(
                        message_color=Colors.WHITE,
                        message=self.get_method_and_filename(),
                    ),
                    self.colored_text(font=Colors.FONT_FADED, message=":"),
                    self.colored_text(
                        font=Colors.FONT_FADED,
                        message_color=Colors.WHITE,
                        message="%3s" % self.line_number,
                    ),
                    self.colored_text(font=Colors.FONT_FADED, message="]"),
                    self.colored_text(
                        font=Colors.FONT_NOT_BOLD,
                        message_color=message_color,
                        message=message,
                    ),
                )
            )

    def _update_context(self):
        """Set module_name, method_name and line_number to the real call site.

        Walks up from this frame and skips every frame whose source file is this
        one (the logger's own internals), then stops at the first frame outside.
        Skipping by file -- not by method name -- means:
          * any depth of internal nesting works (no fixed number of hops), and
          * a caller whose function happens to be named info/data/status/etc is
            reported correctly instead of being mistaken for an internal frame, and
          * methods that call this directly (e.g. simple()) aren't off by a frame.
        """
        frame = inspect.currentframe()
        try:
            frame = frame.f_back  # step out of _update_context itself
            while frame and os.path.normcase(frame.f_code.co_filename) == _SRCFILE:
                frame = frame.f_back

            if frame is None:  # called from nowhere outside the logger; degrade gracefully
                frame = inspect.currentframe()

            module = inspect.getmodule(frame)
            self.frame = frame
            self.module_name = module.__name__ if module and module.__name__ else "<None>"
            self.method_name = frame.f_code.co_name
            self.line_number = frame.f_lineno
        finally:
            del frame  # avoid a reference cycle through the local frame

    def get_method_name(self):
        if len(self.method_name) > self.tag_width - 2:
            return "%s..." % self.method_name[:self.tag_width - 5]
        return self.method_name.rjust(self.tag_width)

    def get_method_and_filename(self):
        tag = (
            "%s|%s" % (self.module_name, self.method_name)
            if self.module_name
            else self.method_name
        )

        if self.show_timestamp:
            tm = datetime.datetime.now()
            tm_str = "%s-%s-%s %s:%s:%s.%s" % (
                tm.year,
                tm.month,
                tm.day,
                tm.hour,
                tm.minute,
                tm.second,
                str(tm.microsecond)[:3],
            )

            if len(tm_str + tag) > self.tag_width:
                tag = "%s %s" % (tm_str, tag)
            else:
                spaces = " " * abs(len(tm_str + tag) - self.tag_width + 1)
                tag = "%s#%s" % (tm_str, tag)
                tag = spaces.join(tag.split("#"))
            return tag

        if len(tag) > self.tag_width - 2:
            return "%s..." % tag[:self.tag_width - 5]
        return tag.rjust(self.tag_width)
