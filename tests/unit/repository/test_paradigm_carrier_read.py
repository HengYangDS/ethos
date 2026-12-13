"""The repair plan reads a carrier only from a regular file no link leads to, and creates none."""

import os
from typing import TYPE_CHECKING

import pytest

from ethos.repository.paradigm.gap import ParadigmGap
from ethos.repository.paradigm.gap import tracked_text
from ethos.repository.paradigm.repair import ON_REQUEST
from ethos.repository.paradigm.repair import carrier_text
from ethos.repository.paradigm.repair import paradigm_repair_plan

if TYPE_CHECKING:
    from pathlib import Path

_PATH = "conf/settings.toml"


@pytest.mark.parametrize("kind", ["link-on-the-way", "pipe", "directory"])
def test_a_carrier_is_read_only_from_a_regular_file(tmp_path: Path, kind: str) -> None:
    """Git tracks a link, not the text it leads to, and a pipe may never end: none is text."""
    carrier = tmp_path / _PATH
    if kind == "link-on-the-way":
        write = tmp_path / "real" / "settings.toml"
        write.parent.mkdir()
        write.write_text("x = 1\n", encoding="utf-8")
        carrier.parent.symlink_to(write.parent)
    else:
        carrier.parent.mkdir()
        if kind == "pipe":
            os.mkfifo(carrier)
        else:
            carrier.mkdir()
        # The reports read neither, so they name the carrier unread instead of waiting on it.
        assert tracked_text(tmp_path, _PATH, frozenset({_PATH})) is None
    with pytest.raises(OSError, match=_PATH):
        carrier_text(tmp_path, _PATH)


def test_the_fill_creates_no_file(tmp_path: Path) -> None:
    """A gap that names a value for a file gone by the time the plan reads it asks for nothing."""
    gap = ParadigmGap("release-age", "pyproject.toml:tool.uv.exclude-newer=24 hours", "fill")
    fill = ("release-age", ON_REQUEST["release-age"](tmp_path))
    assert paradigm_repair_plan(tmp_path, [gap], [fill]).edits == ()
