"""What a release reports: the tag it derives, and an effect already held or still owed."""

from pathlib import Path
from typing import TYPE_CHECKING
from typing import Any
from unittest.mock import Mock

import pytest

import ethos.adapters.mutation.accepted.release as release_owner
import ethos.adapters.repo.git_ref_worktrees as ref_worktrees
from ethos.adapters.repo.git import git_common_dir
from tests.support.governed_repository import git
from tests.unit.cli.land.publication.support import accepted_release_fixture
from tests.unit.cli.land.publication.support import release_cli

if TYPE_CHECKING:
    from ethos.contracts.semantic import Attestation


def test_an_aligned_release_derives_its_tag_and_a_repeat_reports_unchanged(
    tmp_path: Path,
) -> None:
    """A request that names no tag releases under the committed version's tag, once."""
    repo, _main, _old, head = accepted_release_fixture(tmp_path, release_mirror="accepted_ff")
    refs = git(repo, "show-ref")

    preview = release_cli(repo, head, head, tag="")
    assert (preview["verdict"], preview["state"]) == ("pass", "ready_to_release"), preview
    assert preview["data"]["tag"] == "v1.2.3"
    assert "--tag v1.2.3" in preview["next_action"]
    assert git(repo, "show-ref") == refs

    applied = release_cli(repo, head, head, "--apply", "--authorize", tag="")
    assert (applied["verdict"], applied["state"]) == ("pass", "released"), applied
    assert git(repo, "rev-parse", "refs/tags/v1.2.3^{commit}") == head
    refs = git(repo, "show-ref")

    again = release_cli(repo, head, head, tag="")
    assert (again["verdict"], again["state"], again["next_action"]) == (
        "pass",
        "unchanged",
        "",
    )
    repeat = release_cli(repo, head, head, "--apply", "--authorize", tag="")
    assert (repeat["verdict"], repeat["state"]) == ("pass", "unchanged"), repeat
    assert repeat["next_action"] == ""
    assert repeat["next"]["kind"] == "done"
    assert repeat["data"]["attestation"]["id"] == applied["data"]["attestation"]["id"]
    assert git(repo, "show-ref") == refs


def test_a_repeated_release_reports_the_effect_already_held(tmp_path: Path) -> None:
    """A repeat of a released request reads its refs, reports unchanged and applies nothing."""
    repo, _main, old, head = accepted_release_fixture(tmp_path, release_mirror="independent")

    first = release_cli(repo, head, old, "--apply", "--authorize", tag="")
    assert (first["verdict"], first["state"]) == ("pass", "released"), first
    refs = git(repo, "show-ref")

    preview = release_cli(repo, head, old, tag="")
    repeat = release_cli(repo, head, old, "--apply", "--authorize", tag="")

    assert (preview["verdict"], preview["state"]) == ("pass", "unchanged"), preview
    assert "transition_plan" not in preview["data"]
    assert (repeat["verdict"], repeat["state"]) == ("pass", "unchanged"), repeat
    assert repeat["next_action"] == ""
    assert repeat["next"]["kind"] == "done"
    # The held repeat applies nothing; it still reports the one effect it already holds.
    assert repeat["data"]["attestation"]["id"] == first["data"]["attestation"]["id"]
    assert git(repo, "show-ref") == refs


def test_a_partially_synced_release_resumes_its_remaining_worktree(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """One worktree's sync may run while another's is interrupted; the release finishes both."""
    repo, _main, old, head = accepted_release_fixture(tmp_path, release_mirror="independent")
    trailing = tmp_path / "release-trailing"
    synced = tmp_path / "release-synced"
    git(repo, "worktree", "add", "--force", str(trailing), "main")
    git(repo, "worktree", "add", "--force", str(synced), "main")
    settle = ref_worktrees.sync_worktree

    def fail_trailing(root: Path, path: Path, **kwargs: Any) -> Attestation:
        if path.resolve() == trailing.resolve():
            message = "fixture_worktree_sync_failed"
            raise ValueError(message)
        return settle(root, path, **kwargs)

    with monkeypatch.context() as interrupted_sync:
        interrupted_sync.setattr(ref_worktrees, "sync_worktree", fail_trailing)
        interrupted = release_cli(repo, head, old, "--apply", "--authorize", tag="", blocked=True)
    assert interrupted["required_gaps"] == ["release_worktree_sync_pending"], interrupted
    assert git(synced, "rev-parse", "HEAD") == head

    preview = release_cli(repo, head, old, tag="")
    assert (preview["verdict"], preview["state"]) == ("pass", "ready_to_release"), preview
    resumed = release_cli(repo, head, old, "--apply", "--authorize", tag="")
    assert (resumed["verdict"], resumed["state"]) == ("pass", "released"), resumed
    for path in (trailing, synced):
        assert git(path, "rev-parse", "HEAD") == head
        assert git(path, "status", "--short") == ""


def test_a_tagged_aligned_release_keeps_the_tag_effect_state(tmp_path: Path) -> None:
    """A tag is an update even when the release ref already equals the requested object."""
    repo, _main, _old, head = accepted_release_fixture(tmp_path, release_mirror="accepted_ff")

    preview = release_cli(repo, head, head, tag="v1.2.3")
    applied = release_cli(repo, head, head, "--apply", "--authorize", tag="v1.2.3")

    assert (preview["verdict"], preview["state"]) == ("pass", "ready_to_release"), preview
    assert (applied["verdict"], applied["state"]) == ("pass", "released"), applied
    assert applied["data"]["tag_oid"] == git(repo, "rev-parse", "refs/tags/v1.2.3")


@pytest.mark.parametrize(
    "gap",
    [
        "authorization",
        "dirty",
        "source",
        "main",
        "tag",
        "occupied",
        "version",
        "proof",
        "path",
    ],
)
@pytest.mark.parametrize("release_mirror", ["independent", "accepted_ff"])
def test_release_public_rejection_preserves_all_refs(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    gap: str,
    release_mirror: str,
) -> None:
    """Each independent precondition fails before signing or moving any source."""
    repo, main, old, head = accepted_release_fixture(tmp_path, release_mirror=release_mirror)
    previous = head if release_mirror == "accepted_ff" else old
    if gap == "proof":
        git(repo, "update-ref", "-d", "refs/ethos/attestations-set")
    if gap == "occupied":
        git(repo, "tag", "-s", "-m", "v1.2.3", "v1.2.3", old)
    if gap == "version":
        missing = Mock(side_effect=ValueError("release_version_source_missing"))
        monkeypatch.setattr(release_owner, "release_tag_name", missing)
    refs = git(repo, "show-ref")
    if gap == "dirty":
        (main / "untracked").write_text("preserve me")
    if gap == "main":
        previous = old if release_mirror == "accepted_ff" else "1" * 40
    external = tmp_path / "outside-request-owner"
    if gap == "path":
        external.mkdir()
        request_root = Path(git_common_dir(repo)) / "ethos/requests/release"
        request_root.parent.mkdir(parents=True, exist_ok=True)
        request_root.symlink_to(external, target_is_directory=True)
    result = release_cli(
        repo,
        old if gap == "source" else head,
        previous,
        "--apply",
        *(("--authorize",) if gap != "authorization" else ()),
        tag={"tag": "v9.9.9", "version": ""}.get(gap, "v1.2.3"),
        blocked=True,
    )
    assert result["required_gaps"], result
    named = {
        "tag": "release_tag_version_mismatch",
        "occupied": "release_tag_already_exists",
        "version": "release_version_source_missing",
    }
    if gap in named:
        assert result["required_gaps"] == [named[gap]]
    if gap == "path":
        assert result["required_gaps"] == ["release_request_unsafe"]
        assert not tuple(external.iterdir())
    if gap == "main" and release_mirror == "accepted_ff":
        assert result["required_gaps"] == ["release_mirror_requires_accepted_closeout"]
        assert "land --closeout" in result["next_action"]
    assert git(repo, "show-ref") == refs
