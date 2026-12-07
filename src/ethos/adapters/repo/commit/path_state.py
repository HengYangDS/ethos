"""Read one path's state at a commit, under literal pathspecs.

The reader reports what a commit's tree holds at one relative path, with no glob interpretation
and no path escape: a caller's path text is data, never a pattern.
"""

import posixpath
from typing import TYPE_CHECKING

from ethos.adapters.repo.git import run_git

if TYPE_CHECKING:
    from pathlib import Path


def committed_path_state(root: Path, commit: str, value: str) -> str:
    """Return '' for one regular file at a relative path of a commit's tree, else what is wrong."""
    path = posixpath.normpath(value)
    if "\0" in value or path in {".", ".."} or path.startswith(("/", "../")):
        return "missing" if "\0" in value else "not_regular" if path == "." else "path_escape"
    read = run_git(
        root,
        "--literal-pathspecs",
        "ls-tree",
        "-z",
        commit,
        "--",
        path,
        check=False,
        observation=True,
    )
    mode, _, name = (read.stdout if read.returncode == 0 else "").rstrip("\0").partition("\t")
    if name != path:
        return "not_regular" if name else "missing"
    return "" if mode.split()[0] in {"100644", "100755"} else "not_regular"
