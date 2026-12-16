"""The repair plan reads a carrier only from a regular file no link leads to, and creates none."""

import os
from typing import TYPE_CHECKING

import pytest

from ethos.repository.paradigm.gap import ParadigmGap
from ethos.repository.paradigm.gap import carrier_text
from ethos.repository.paradigm.gap import tracked_text
from ethos.repository.paradigm.repair import ON_REQUEST
from ethos.repository.paradigm.repair import paradigm_repair_plan
from tests.support.governed_repository import write_tree
from tests.support.paradigm import apply_plan
from tests.support.paradigm import repair_plan

if TYPE_CHECKING:
    from pathlib import Path

_PATH = "conf/settings.toml"
_PAGE = "docs/page.md"


@pytest.mark.parametrize("kind", ["link-on-the-way", "pipe", "directory"])
def test_a_carrier_is_read_only_from_a_regular_file(tmp_path: Path, kind: str) -> None:
    """Git tracks a link, not the text it leads to, and a pipe may never end: none is text."""
    carrier = tmp_path / _PATH
    if kind == "link-on-the-way":
        write_tree(tmp_path, {"real/settings.toml": "x = 1\n"})
        carrier.parent.symlink_to(tmp_path / "real")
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


def test_a_byte_order_mark_on_a_carrier_keeps_its_repair(tmp_path: Path) -> None:
    """The repair edits the marked carrier's content as the report reads it and keeps its mark."""
    text = (
        "---\nsubject: sample:page\nrole: reference\nstate: active\nrelations: {}\n---\n\n"
        "# Page\n\nStatus: active.\n"
    )
    plan, files = repair_plan(tmp_path, {_PAGE: "\ufeff" + text})
    expected = "\ufeff" + text.replace("state: active\n", "state: canonical\n", 1).replace(
        "Status: active.", "Status: canonical.", 1
    )
    assert [(edit.before, edit.after) for edit in plan.edits] == [("\ufeff" + text, expected)]
    assert apply_plan(tmp_path, plan, files) == []
