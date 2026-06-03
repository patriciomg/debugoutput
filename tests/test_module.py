#!/usr/bin/env python
"""Helper module for testing debug_output context detection."""

from debugoutput import DebugOutput

d = DebugOutput(tag_width=80)  # wide enough that 'test_module|test_function' isn't truncated


def test_function():
    """A function to test context detection from another module."""
    d.info("Test message from helper module")
