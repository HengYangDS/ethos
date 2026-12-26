"""Keep a rebuild's originals in an owner-only side repository in the Git common directory.

It is the restore that proved the backup bundle: a bare repository with no hook, no remote and no
alternates, where every declared old value has its own ref, so no collection on either side drops
one. It appears whole or not at all, and ETHOS never deletes it.
"""

import os
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

from ethos.adapters.repo.commit.history import restore_backup
from ethos.adapters.repo.git import git_common_dir
from ethos.adapters.repo.git import ref_head
from ethos.adapters.repo.git import run_git
from ethos.contracts.outcome import refuse
from ethos.contracts.outcome import require
from ethos.repository.paradigm.parameters import seconds

if TYPE_CHECKING:
    from collections.abc import Mapping


def side_repository(root: Path, identity: str) -> Path:
    """Return where the originals of one rebuild are kept."""
    return Path(git_common_dir(root), "ethos", "rebuild", identity, "originals.git")


def attached_originals(root: Path) -> dict[str, str] | None:
    """Let one read-only Git process see every rebuild's originals; None where none are kept.

    A process that writes never gets it: Git would skip an object that only the originals hold.
    """
    kept = Path(git_common_dir(root), "ethos", "rebuild").glob("*/originals.git/objects")
    places = os.pathsep.join(sorted(map(str, kept)))
    return {"GIT_ALTERNATE_OBJECT_DIRECTORIES": places} if places else None


def original_object(root: Path, revision: str) -> str:
    """Resolve a revision here, or among the originals once this repository dropped it."""
    found = ref_head(root, revision)
    if not found and (attached := attached_originals(root)):
        found = ref_head(root, revision, environment=attached)
    return found


def keep_originals(root: Path, identity: str, backup: Path, olds: Mapping[str, str]) -> Path:
    """Restore the bundle beside its final place, name every old value there, then move it in."""
    kept = side_repository(root, identity)
    if not kept.exists():
        kept.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="restore-", dir=kept.parent) as staging:
            restored = Path(staging, "originals.git")
            restored.mkdir(mode=0o700)
            restore_backup(root, backup, restored, tuple(dict.fromkeys(olds.values())))
            run_git(restored, "config", "gc.auto", "0")
            created = "".join(f"create {ref} {oid}\n" for ref, oid in olds.items())
            run_git(restored, "update-ref", "--stdin", stdin=created)
            restored.rename(kept)
    require_originals(root, identity, olds, whole=True)
    return kept


def return_originals(root: Path, identity: str, olds: Mapping[str, str]) -> None:
    """Copy every old value and all that it reaches back into the repository; no ref is made."""
    wanted = tuple(dict.fromkeys(olds.values()))
    kept = side_repository(root, identity).as_posix()
    options = ("--no-tags", "--no-write-fetch-head", "--no-auto-maintenance")
    run_git(root, "fetch", *options, kept, *wanted, timeout=seconds("git_history"))


def require_originals(
    root: Path, identity: str, olds: Mapping[str, str], *, whole: bool = False
) -> None:
    """Refuse a side repository that borrows objects, or that lost one of the old values.

    Naming the Git directory keeps an empty or broken one from answering for the repository around
    it, and naming each type reads each object. `whole` also walks all that they reach.
    """
    kept = side_repository(root, identity)
    require(not (kept / "objects/info/alternates").exists(), "rebuild_originals_borrowed")
    listing = ("for-each-ref", "--format=%(refname) %(objectname) %(objecttype)")
    own = "--git-dir=."
    listed = run_git(kept, own, *listing, check=False) if kept.is_dir() else None
    rows = listed.stdout.splitlines() if listed and not listed.returncode else []
    held = dict(row.split(" ")[:2] for row in rows)
    missing = any(held.get(ref) != oid for ref, oid in olds.items())
    if whole and not missing:
        walk = ("fsck", "--connectivity-only", "--no-dangling", *dict.fromkeys(olds.values()))
        checked = run_git(kept, own, *walk, check=False, timeout=seconds("git_history"))
        missing = checked.returncode != 0
    if missing:
        refuse("rebuild_originals_missing", verdict="unknown")
