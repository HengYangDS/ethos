"""Judge edits of a throwaway repository through public patch admission."""

from difflib import unified_diff
from typing import TYPE_CHECKING

from ethos.adapters.admission.patch_admission import patch_admission
from tests.support.governed_repository import git
from tests.support.governed_repository import write_tree

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path


def unified_patch(postimages: Mapping[str, tuple[str, str]]) -> str:
    """Return the Git patch that turns each path's first text into its second."""
    return "".join(
        f"diff --git a/{path} b/{path}\n"
        + "".join(
            unified_diff(
                before.splitlines(keepends=True),
                after.splitlines(keepends=True),
                fromfile=f"a/{path}" if before else "/dev/null",
                tofile=f"b/{path}" if after else "/dev/null",
            )
        )
        for path, (before, after) in postimages.items()
    )


def baseline_tree(repo: Path, files: Mapping[str, str]) -> str:
    """Stage the files as a new repository's whole content and return their tree."""
    write_tree(repo, files)
    git(repo, "init", "-b", "dev")
    git(repo, "add", ".")
    return git(repo, "write-tree")


def admit_edits(
    repo: Path, baseline: str, postimages: Mapping[str, tuple[str, str]]
) -> dict[str, object]:
    """Return the public admission of the edits against one baseline tree."""
    return patch_admission(
        root=repo,
        requested_paths=tuple(postimages),
        baseline_head=baseline,
        patch=unified_patch(postimages),
    )
