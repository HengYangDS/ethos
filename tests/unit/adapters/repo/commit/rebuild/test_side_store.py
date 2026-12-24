"""The side repository that keeps a rebuild's originals."""

import stat
from typing import TYPE_CHECKING

import pytest

from ethos.adapters.repo.commit.rebuild.side_store import keep_originals
from ethos.adapters.repo.commit.rebuild.side_store import require_originals
from ethos.adapters.repo.commit.rebuild.side_store import side_repository
from ethos.contracts.outcome import OutcomeError
from tests.support.governed_repository import git
from tests.support.rebuild import peer_history

if TYPE_CHECKING:
    from pathlib import Path


def _bundled(tmp_path: Path, *refs: str) -> tuple[Path, Path, dict[str, str]]:
    repo, base = peer_history(tmp_path)
    git(repo, "tag", "-a", "v1", "-m", "release", base)
    backup = tmp_path / "originals.bundle"
    git(repo, "bundle", "create", str(backup), *refs)
    olds = {name: git(repo, "rev-parse", name) for name in ("refs/heads/dev", "refs/tags/v1")}
    return repo, backup, olds


def test_the_originals_outlive_collection_on_both_sides(tmp_path: Path) -> None:
    """Every old value has its own ref in a repository that only the owner can read."""
    repo, backup, olds = _bundled(tmp_path, "dev", "v1")

    kept = keep_originals(repo, "one", backup, olds)

    assert stat.S_IMODE(kept.stat().st_mode) == stat.S_IMODE(kept.parent.stat().st_mode) == 0o700
    assert not list(kept.glob("hooks/*"))
    assert git(kept, "remote") == ""
    git(repo, "tag", "-d", "v1")
    git(repo, "update-ref", "refs/heads/dev", olds["refs/heads/dev"] + "~1")
    for side in (repo, kept):
        git(side, "reflog", "expire", "--expire=now", "--all")
        git(side, "gc", "-q", "--prune=now")
    require_originals(repo, "one", olds)
    assert git(kept, "cat-file", "-t", olds["refs/tags/v1"]) == "tag"
    assert keep_originals(repo, "one", backup, olds) == kept

    (kept / "objects/info/alternates").write_text(f"{repo}/.git/objects\n")
    with pytest.raises(OutcomeError, match="rebuild_originals_borrowed"):
        require_originals(repo, "one", olds)


@pytest.mark.parametrize("damage", ["empty", "packs"])
def test_a_broken_side_repository_never_passes_for_the_originals(
    tmp_path: Path, damage: str
) -> None:
    """An empty directory must not let the repository around it answer, nor a ref its object."""
    repo, backup, olds = _bundled(tmp_path, "dev", "v1")
    kept = side_repository(repo, "one")
    if damage == "empty":
        kept.mkdir(parents=True)
    else:
        keep_originals(repo, "one", backup, olds)
        for pack in kept.glob("objects/pack/*"):
            pack.chmod(0o600)
            pack.unlink()

    for check in (keep_originals, lambda *args: require_originals(*args[:2], args[3])):
        with pytest.raises(OutcomeError, match="rebuild_originals_missing"):
            check(repo, "one", backup, olds)


def test_a_bundle_without_every_old_value_leaves_no_side_repository(tmp_path: Path) -> None:
    """The restore is judged alone, so an object that only the repository holds is missing."""
    repo, backup, olds = _bundled(tmp_path, "dev")

    with pytest.raises(OutcomeError, match="history_repair_backup_not_recoverable"):
        keep_originals(repo, "one", backup, olds)

    assert list((repo / ".git/ethos/rebuild/one").iterdir()) == []
    with pytest.raises(OutcomeError, match="rebuild_originals_missing"):
        require_originals(repo, "one", olds)
