"""Keep a rebuild's originals in an owner-only side repository in the Git common directory.

It is the restore that proved the backup bundle: a bare repository with no hook, no remote and no
alternates, where every declared old value has its own ref, so no collection on either side drops
one. It appears whole or not at all, and ETHOS never deletes it.
"""

import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

from ethos.adapters.repo.commit.history import restore_backup
from ethos.adapters.repo.git import git_common_dir
from ethos.adapters.repo.git import ref_head
from ethos.adapters.repo.git import run_git
from ethos.contracts.outcome import require

if TYPE_CHECKING:
    from collections.abc import Mapping


def side_repository(root: Path, identity: str) -> Path:
    """Return where the originals of one rebuild are kept."""
    return Path(git_common_dir(root), "ethos", "rebuild", identity, "originals.git")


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
    require_originals(root, identity, olds)
    return kept


def require_originals(root: Path, identity: str, olds: Mapping[str, str]) -> None:
    """Refuse a side repository that borrows objects, or that lost one of the old values."""
    kept = side_repository(root, identity)
    require(not (kept / "objects/info/alternates").exists(), "rebuild_originals_borrowed")
    require(
        kept.is_dir() and all(ref_head(kept, ref) == oid for ref, oid in olds.items()),
        "rebuild_originals_missing",
    )
