"""The Markdown list rule that `pre-commit` admits on staged index blobs."""

from typing import TYPE_CHECKING

import pytest

from tests.unit.adapters.repo.hook.staged import assert_staged

if TYPE_CHECKING:
    from pathlib import Path

_LOOSE = "# Notes\n\n- one\n\n- two\n"
_TIGHT = "# Notes\n\n- one\n- two\n"
_RECORDS = 'profile_id = "records"\nrecord_roots = [\n  "kept/",\n]\n'


@pytest.mark.parametrize(
    ("staged", "unstaged", "gap"),
    [
        ({"notes.md": _LOOSE}, {}, "notes.md:5"),
        ({"notes.md": _TIGHT}, {"notes.md": _LOOSE}, ""),
        ({".gitattributes": "notes.md linguist-vendored\n", "notes.md": _LOOSE}, {}, ""),
        ({"openspec/changes/archive/2026-09-01-old/notes.md": _LOOSE}, {}, ""),
        ({"docs/archive/notes.md": _LOOSE, "evidence/run/notes.md": _LOOSE}, {}, ""),
        ({".ethos/profile.toml": _RECORDS, "kept/notes.md": _LOOSE}, {}, "kept/notes.md:5"),
    ],
    ids=["stray-blank", "worktree-only", "received", "archived-record", "retained", "declared"],
)
def test_pre_commit_admits_the_list_rule_on_staged_markdown(
    repo: Path,
    capsys: pytest.CaptureFixture[str],
    staged: dict[str, str],
    unstaged: dict[str, str],
    gap: str,
) -> None:
    """The staged bytes decide; received files and the paradigm's records keep their own bytes.

    A staged file under a record root that a profile declares is new or changed, so it is judged.
    """
    assert_staged(repo, capsys, staged, unstaged, gap and f"pre_commit_markdown_spacing:{gap}")
