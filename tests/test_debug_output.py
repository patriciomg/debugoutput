#!/usr/bin/env python
"""Tests for debugoutput.DebugOutput."""

import unittest
import io
import re
from contextlib import redirect_stdout

from debugoutput import DebugOutput, TAG_WIDTH


# Regex pattern to match ANSI escape codes
ANSI_ESCAPE = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')


def strip_ansi(text):
    """Remove ANSI escape codes from a string."""
    return ANSI_ESCAPE.sub('', text)


class TestDebugOutput(unittest.TestCase):
    """The debug call is made directly inside each test method so the logger
    reports this method as the call site. The logger locates the caller by
    skipping frames that live in the package's debug_output.py, so any helper
    or lambda wrapper would (correctly) be reported instead of the test --
    hence the inline calls.
    """

    def capture(self, func, *args, **kwargs):
        """Run func(*args) and return its stdout with ANSI codes stripped.

        NOTE: only use this for assertions that do NOT depend on the reported
        call site (it adds a frame). For call-site assertions, inline the call.
        """
        out = io.StringIO()
        with redirect_stdout(out):
            func(*args, **kwargs)
        return strip_ansi(out.getvalue())

    def test_basic_info_output(self):
        """Test that basic info output contains expected components."""
        d = DebugOutput(silent=False, tag_width=80)

        out = io.StringIO()
        with redirect_stdout(out):
            d.info("test_value")
        result = strip_ansi(out.getvalue())

        self.assertIn("[", result)
        self.assertIn("]", result)
        self.assertIn("test_value", result)
        self.assertIn("test_basic_info_output", result)

    def test_silent_mode(self):
        """Test that silent mode produces no output."""
        d = DebugOutput(silent=True)

        result = self.capture(d.info, "silent_test")
        self.assertEqual(result, "")

    def test_help_method(self):
        """help() prints the help text (only via the explicit method now)."""
        d = DebugOutput(silent=False, tag_width=80)

        result = self.capture(d.help)
        self.assertIn("Create an instance", result)
        self.assertIn("DebugOutput", result)

    def test_help_string_is_logged_not_intercepted(self):
        """Logging the literal word 'help' must log it, not run the help screen."""
        d = DebugOutput(silent=False, tag_width=80)

        out = io.StringIO()
        with redirect_stdout(out):
            d.info("help")
        result = strip_ansi(out.getvalue())

        self.assertIn("help", result)
        self.assertNotIn("Create an instance", result)        # help screen NOT triggered
        self.assertIn("test_help_string_is_logged_not_intercepted", result)

    def test_cross_module_context(self):
        """Test that context is correctly detected from another module."""
        import test_module

        out = io.StringIO()
        with redirect_stdout(out):
            test_module.test_function()
        result = strip_ansi(out.getvalue())

        self.assertIn("test_module", result)
        self.assertIn("test_function", result)

    def test_error_output(self):
        """Test error output formatting."""
        d = DebugOutput(silent=False, tag_width=80)

        out = io.StringIO()
        with redirect_stdout(out):
            d.error("error_value")
        result = strip_ansi(out.getvalue())

        self.assertIn("error_value", result)
        self.assertIn("test_error_output", result)

    def test_success_output(self):
        """Test success output formatting."""
        d = DebugOutput(silent=False, tag_width=80)

        out = io.StringIO()
        with redirect_stdout(out):
            d.success("success_value")
        result = strip_ansi(out.getvalue())

        self.assertIn("success_value", result)
        self.assertIn("test_success_output", result)

    def test_data_output(self):
        """Test data output formatting."""
        d = DebugOutput(silent=False, tag_width=80)

        out = io.StringIO()
        with redirect_stdout(out):
            d.data("data_value")
        result = strip_ansi(out.getvalue())

        self.assertIn("data_value", result)
        self.assertIn("test_data_output", result)

    def test_status_output(self):
        """Test status output formatting."""
        d = DebugOutput(silent=False, tag_width=80)

        out = io.StringIO()
        with redirect_stdout(out):
            d.status("status_value")
        result = strip_ansi(out.getvalue())

        self.assertIn("status_value", result)
        self.assertIn("test_status_output", result)

    def test_warn_output(self):
        """Test warn output formatting."""
        d = DebugOutput(silent=False, tag_width=80)

        out = io.StringIO()
        with redirect_stdout(out):
            d.warn("warn_value")
        result = strip_ansi(out.getvalue())

        self.assertIn("warn_value", result)
        self.assertIn("test_warn_output", result)

    def test_warning_output(self):
        """Test warning output formatting."""
        d = DebugOutput(silent=False, tag_width=80)

        out = io.StringIO()
        with redirect_stdout(out):
            d.warning("warning_value")
        result = strip_ansi(out.getvalue())

        self.assertIn("warning_value", result)
        self.assertIn("test_warning_output", result)

    def test_call_method(self):
        """Test calling the instance as a function."""
        d = DebugOutput(silent=False, tag_width=80)

        out = io.StringIO()
        with redirect_stdout(out):
            d("call_test")
        result = strip_ansi(out.getvalue())

        self.assertIn("call_test", result)
        self.assertIn("test_call_method", result)

    def test_simple_method(self):
        """Test the simple method output (caller must be this test, not off-by-one)."""
        d = DebugOutput(silent=False, tag_width=80)

        out = io.StringIO()
        with redirect_stdout(out):
            d.simple()
        result = strip_ansi(out.getvalue())

        self.assertIn("[", result)
        self.assertIn("]", result)
        self.assertIn("test_simple_method", result)

    def test_user_function_named_like_internal(self):
        """A caller whose function name collides with an internal method name
        (e.g. 'info') must still be reported correctly under file-based skipping."""
        d = DebugOutput(silent=False, tag_width=80)

        def info():  # deliberately shadows the logger's own method name
            out = io.StringIO()
            with redirect_stdout(out):
                d.status("collision_value")
            return strip_ansi(out.getvalue())

        result = info()
        self.assertIn("collision_value", result)
        # The caller frame is the local function literally named 'info'.
        self.assertIn("|info", result)


if __name__ == "__main__":
    unittest.main()
