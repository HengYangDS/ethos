"""Split from test_content: the reviewed lane index, bound by what it stages."""

import hashlib
import json
import os
import traceback
from pathlib import Path

import pytest

import ethos.adapters.mutation.lane_retirement.content as content
from ethos.contracts.outcome import OutcomeError
from tests.support.governed_repository import git
from tests.support.lane_scenarios import apply_retirement_receipt
from tests.support.lane_scenarios import derive_abandonment


def test_a_refreshed_stat_cache_does_not_void_the_reviewed_receipt(divergent_lane):
    """Git rewrites its index whenever it refreshes the stat cache; the staged entries remain."""
    repo, lane = divergent_lane
    derived = derive_abandonment(repo, review_content=True)
    assert derived["verdict"] == "pass", derived
    receipt = derived["receipt"]
    assert isinstance(receipt, dict)
    index = Path(git(lane, "rev-parse", "--path-format=absolute", "--git-path", "index"))
    identity = index.stat().st_ino

    git(lane, "status", "--porcelain")

    assert index.stat().st_ino != identity, "the fixture did not rewrite the index"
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

    (lane / "late.txt").write_text("staged after review\n")
    git(lane, "add", "late.txt")

    refused = apply_retirement_receipt(repo, receipt)
    assert refused["required_gaps"] == ["retirement_content_drift"], refused
    assert lane.is_dir()
    assert (lane / "late.txt").read_text() == "staged after review\n"
    assert git(repo, "show-ref") == before


def test_removal_rechecks_the_index_without_rereading_its_entries(divergent_lane, monkeypatch):
    """While the index file stays put, removal re-admits it by stat and never re-reads it."""
    repo, _lane = divergent_lane
    derived = derive_abandonment(repo, review_content=True)
    assert derived["verdict"] == "pass", derived
    receipt = derived["receipt"]
    assert isinstance(receipt, dict)
    git_runs = content.run_git
    callers: list[str] = []
    stamps: list[str] = []

    def counting_git(root, *arguments, **keywords):
        if "ls-files" in arguments:
            callers.append(traceback.extract_stack(limit=2)[-2].name)
            info = os.lstat(Path(root) / "index")
            stamps.append(f"{info.st_dev}:{info.st_ino}:{info.st_size}:{info.st_mtime_ns}")
        return git_runs(root, *arguments, **keywords)

    monkeypatch.setattr(content, "run_git", counting_git)

    retired = apply_retirement_receipt(repo, receipt)

    assert retired["state"] == "retired", json.dumps(retired, indent=2)
    assert callers, "the retirement never read the staged listing"
    assert "require_staged" not in callers, callers
    assert len(set(stamps)) == 1, stamps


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

    git(lane, "status", "--porcelain")

    with pytest.raises(OutcomeError) as refused:
        content.verify_reviewed_content(lane, expected)
    assert refused.value.outcome.gaps == ("retirement_content_drift",)
