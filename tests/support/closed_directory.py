"""The mark of a test that needs a directory which its owner cannot search."""

import os

import pytest

NEEDS_A_CLOSED_DIRECTORY = pytest.mark.skipif(
    os.geteuid() == 0,
    reason="a directory that its owner cannot search needs a user who is not the superuser",
)
