"""Split from test_content: the reviewed lane index, bound by what it stages."""

import hashlib
import json
import os
from pathlib import Path

import pytest

import ethos.adapters.mutation.lane_retirement.content as content
from ethos.adapters.process import run_command
from ethos.contracts.outcome import OutcomeError
from tests.support.fixture_signer import GIT_SECONDS
from tests.support.governed_repository import git
from tests.support.lane_scenarios import apply_retirement_receipt
from tests.support.lane_scenarios import derive_abandonment


def _force_index_rewrite(lane: Path) -> None:
    """Make Git rewrite the lane's index after a stat refresh, whatever the host's load.

    `git status` writes the index only when it may take its optional lock and the refresh changed
    an entry or an entry is racily clean, one whose recorded time is not older than the index
    file's. The helper allows the lock and gives the index a tracked file's own time, which makes
    that entry racy; a time of zero would not, since Git reads it as unknown.
    """
    index = Path(git(lane, "rev-parse", "--path-format=absolute", "--git-path", "index"))
    identity = index.stat().st_ino
    tracked = (lane / git(lane, "ls-files").splitlines()[0]).lstat().st_mtime_ns
    os.utime(index, ns=(tracked, tracked))

    run_command(
        lane,
        ("git", "-c", "core.hooksPath=.git/test-hooks", "status", "--porcelain"),
        env={"GIT_OPTIONAL_LOCKS": "1"},
        check=True,
        timeout=GIT_SECONDS,
    )

    assert index.stat().st_ino != identity, "Git did not rewrite the index"


def test_a_refreshed_stat_cache_does_not_void_the_reviewed_receipt(divergent_lane):
    """When Git rewrites its index after a stat refresh, the staged entries remain."""
    repo, lane = divergent_lane
    derived = derive_abandonment(repo, review_content=True)
    assert derived["verdict"] == "pass", derived
    receipt = derived["receipt"]
    assert isinstance(receipt, dict)

    _force_index_rewrite(lane)

    retired = apply_retirement_receipt(repo, receipt)
    assert retired["state"] == "retired", json.dumps(retired, indent=2)
    assert not lane.exists()


def test_a_replaced_index_file_with_the_same_entries_keeps_the_receipt(divergent_lane):
    """The index is bound by what it stages, not by the file's own identity or bytes on disk."""
    repo, lane = divergent_lane
    derived = derive_abandonment(repo, review_content=True)
    assert derived["verdict"] == "pass", derived
    receipt = derived["receipt"]
    assert isinstance(receipt, dict)
    index = Path(git(lane, "rev-parse", "--path-format=absolute", "--git-path", "index"))
    retained = repo.parent / "retained-index"
    identity = index.stat().st_ino

    index.rename(retained)
    index.write_bytes(retained.read_bytes())

    assert index.stat().st_ino != identity
    retired = apply_retirement_receipt(repo, receipt)
    assert retired["state"] == "retired", json.dumps(retired, indent=2)
    assert not lane.exists()


def test_a_staged_change_after_review_refuses_the_receipt(divergent_lane):
    """A staged set nobody reviewed is a different index, whatever its file's identity says."""
    repo, lane = divergent_lane
    derived = derive_abandonment(repo, review_content=True)
    assert derived["verdict"] == "pass", derived
    receipt = derived["receipt"]
    assert isinstance(receipt, dict)
    before = git(repo, "show-ref")

    git(lane, "update-index", "--chmod=+x", "abandoned.txt")

    refused = apply_retirement_receipt(repo, receipt)
    assert refused["required_gaps"] == ["retirement_content_drift"], refused
    assert lane.is_dir()
    assert (lane / "abandoned.txt").read_text() == "abandoned\n"
    assert git(repo, "show-ref") == before


def test_removal_reads_the_staged_listing_once_per_admission(divergent_lane, monkeypatch):
    """Removal reads the lane's listings a fixed number of times, never once per removed node."""
    _repo, lane = divergent_lane
    expected = content.reviewed_content(lane)
    assert len(expected["entries"]) > 2, expected["entries"]
    reads: list[Path] = []
    git_runs = content.run_git

    def counting_git(root, *arguments, **keywords):
        if "ls-files" in arguments:
            reads.append(Path(root))
        return git_runs(root, *arguments, **keywords)

    monkeypatch.setattr(content, "run_git", counting_git)

    content.remove_reviewed_content(lane, expected)

    # Three reads of the lane's Git view, all per admission and none per removed node.
    assert len(reads) == 3, reads
    assert not lane.exists()


def test_a_receipt_written_before_staged_binding_binds_the_index_file_exactly(divergent_lane):
    """A stored receipt that names the file's identity and digest keeps exactly that binding."""
    _repo, lane = divergent_lane
    expected = content.reviewed_content(lane)
    index = Path(str(expected["index_path"]))
    observed = index.lstat()
    expected["index"] = {
        "kind": "file",
        "identity": [
            str(value)
            for value in (
                observed.st_dev,
                observed.st_ino,
                observed.st_mode,
                observed.st_uid,
                observed.st_size,
                observed.st_mtime_ns,
                observed.st_ctime_ns,
                observed.st_nlink,
            )
        ],
        "sha256": hashlib.sha256(index.read_bytes()).hexdigest(),
    }

    content.verify_reviewed_content(lane, expected)

    _force_index_rewrite(lane)

    with pytest.raises(OutcomeError) as refused:
        content.verify_reviewed_content(lane, expected)
    assert refused.value.outcome.gaps == ("retirement_content_drift",)
