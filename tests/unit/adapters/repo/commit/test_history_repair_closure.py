"""History repair closure: shared corrected objects validate and superseded history is refused."""

import subprocess

import pytest

import ethos.adapters.mutation.accepted.signature as repair
import ethos.adapters.repo.git as git_adapter
from ethos.adapters.repo.commit.history import observe_history_repair_mapping
from ethos.adapters.repo.commit.history import prepare_history_repair
from ethos.adapters.repo.commit.history import replacement_payload
from ethos.adapters.repo.commit.integration import commit_range_admission_report
from ethos.adapters.repo.commit.signature import superseded_history_gaps
from ethos.adapters.repo.git import ancestry
from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.git_object import unsigned_commit_payload
from tests.support.fixture_signer import configure_fixture_signer
from tests.support.governed_repository import git
from tests.support.governed_repository import init_git_repo
from tests.support.signature import repair_fixture_history
from tests.support.signature import signature_repository
from tests.unit.adapters.repo.commit.support import commit_named

WRONG = {"name": "Wrong", "email": "wrong@example.invalid"}
RIGHT = {"name": "ETHOS Test", "email": "test@example.invalid"}


def _pre_and_post_repair_merge(tmp_path):
    """Rebuild the DDWG shape: old merges pre-repair history with an already corrected object."""
    repo = init_git_repo(tmp_path / "repo")
    configure_fixture_signer(repo, own=tmp_path)
    root = git(repo, "rev-parse", "HEAD")
    (repo / "value").write_text("preserved\n")
    git(repo, "add", "value")
    tree = git(repo, "write-tree")
    selected = run_git(
        repo,
        "commit-tree",
        tree,
        "-p",
        root,
        "-m",
        "fix: wrong attribution",
        env={"GIT_AUTHOR_NAME": WRONG["name"], "GIT_AUTHOR_EMAIL": WRONG["email"]},
    ).stdout.strip()
    corrections = {selected: {"author": {"expected": WRONG, "replacement": RIGHT}}}
    first = prepare_history_repair(repo, selected, corrections=corrections)
    corrected = first["mapping"][selected]
    descendant = git(repo, "commit-tree", tree, "-p", selected, "-m", "fix: descendant")
    old = git(
        repo,
        "commit-tree",
        tree,
        "-p",
        descendant,
        "-p",
        corrected,
        "-m",
        "fix: pre-repair and repaired merge",
    )
    return repo, old, selected, descendant, corrected, corrections


def _own_payload_commit(repo, payload):
    written = run_git(
        repo, "hash-object", "-t", "commit", "-w", "--stdin", stdin=payload, text=False
    )
    assert written.returncode == 0, written.stderr
    return written.stdout.decode().strip()


def test_repair_accepts_a_replacement_already_on_old_ancestry(tmp_path):
    """A corrected object shared with earlier repair lineage may already be an ancestor of old."""
    repo, old, selected, descendant, corrected, corrections = _pre_and_post_repair_merge(tmp_path)
    prepared = prepare_history_repair(repo, old, corrections=corrections, recover=True)
    mapping = prepared["mapping"]
    assert mapping[selected] == corrected
    assert set(mapping) == {selected, descendant, old}
    assert prepared["replacement"] == mapping[old]


@pytest.mark.parametrize("graph", ["preloaded", "on_demand"])
def test_repair_rejects_changed_payload_on_old_ancestry_replacement(tmp_path, graph):
    """An old-ancestry replacement with a changed payload is refused, preloaded or on demand."""
    repo, old, selected, descendant, corrected, corrections = _pre_and_post_repair_merge(tmp_path)
    payloads = {
        oid: unsigned_commit_payload(run_git(repo, "cat-file", "commit", oid, text=False).stdout)
        for oid in (selected, descendant, old)
    }
    root = git(repo, "rev-parse", f"{selected}^")
    expected = replacement_payload(
        repo, payloads[selected], parents=(root,), correction=corrections[selected]
    )
    tampered = _own_payload_commit(
        repo, expected.replace(b"fix: wrong attribution", b"fix: changed message", 1)
    )
    replaced_descendant = _own_payload_commit(
        repo,
        replacement_payload(repo, payloads[descendant], parents=(tampered,), correction=None),
    )
    if graph == "preloaded":
        # The range walk loads the tampered object, so the preloaded payload must be compared.
        head_old = old
        head_new = _own_payload_commit(
            repo,
            replacement_payload(
                repo,
                payloads[old],
                parents=(replaced_descendant, corrected),
                correction=None,
            ),
        )
    else:
        # Both heads descend from the tampered object, so only the on-demand read can reject it.
        head_old = _own_payload_commit(
            repo,
            replacement_payload(
                repo, payloads[old], parents=(descendant, tampered), correction=None
            ),
        )
        head_new = _own_payload_commit(
            repo,
            replacement_payload(
                repo, payloads[old], parents=(replaced_descendant, tampered), correction=None
            ),
        )
    with pytest.raises(ValueError, match="history_repair_payload_changed"):
        observe_history_repair_mapping(repo, head_old, head_new, corrections=corrections)


def _history_repair(tmp_path):
    repo, old, candidate = signature_repository(tmp_path, coupled=True)
    (repo / "peer.txt").write_text("Peer content\n")
    git(repo, "add", "peer.txt")
    with pytest.MonkeyPatch.context() as authored:
        authored.setenv("GIT_AUTHOR_NAME", WRONG["name"])
        authored.setenv("GIT_AUTHOR_EMAIL", WRONG["email"])
        git(repo, "commit", "-S", "-m", "fix: legacy peer prefix")
    original = git(repo, "rev-parse", "HEAD")
    git(candidate, "reset", "--hard", original)
    git(repo, "update-ref", "refs/heads/main", original, old)
    repaired = repair_fixture_history(
        repo,
        tmp_path / "original.bundle",
        corrections={original: {"author": {"expected": WRONG, "replacement": RIGHT}}},
    )
    return repo, original, repaired


def _introduced(repo, head, *excluded):
    walk = run_git(repo, "rev-list", head, *(f"^{base}" for base in excluded))
    return tuple(walk.stdout.splitlines())


def test_superseded_history_blocks_a_descendant_of_a_corrected_object(tmp_path):
    """A merge re-importing pre-repair lane history is refused once the peer has the repair."""
    repo, original, repaired = _history_repair(tmp_path)
    tree = git(repo, "rev-parse", f"{original}^{{tree}}")
    lane = git(repo, "commit-tree", "-S", tree, "-p", original, "-m", "fix: lane on old history")
    merge = git(
        repo,
        "commit-tree",
        "-S",
        tree,
        "-p",
        lane,
        "-p",
        repaired,
        "-m",
        "chore: merge old lane into repaired dev",
    )
    introduced = _introduced(repo, merge, repaired)
    assert superseded_history_gaps(repo, merge, introduced=introduced) == [
        f"commit_range_superseded_history:{original}"
    ]
    report = commit_range_admission_report(
        repo,
        target_ref="refs/heads/dev",
        proposed_head=merge,
        remote_head=repaired,
        remote_name="origin",
    )
    assert report["verdict"] == "block", report
    gaps = report["required_gaps"]
    assert isinstance(gaps, list)
    assert f"commit_range_superseded_history:{original}" in gaps
    assert superseded_history_gaps(repo, repaired, introduced=_introduced(repo, repaired)) == []
    assert superseded_history_gaps(repo, repaired, introduced=()) == []
    clean = git(
        repo,
        "commit-tree",
        "-S",
        f"{repaired}^{{tree}}",
        "-p",
        repaired,
        "-m",
        "fix: forward",
    )
    assert superseded_history_gaps(repo, clean, introduced=_introduced(repo, clean)) == []
    assert superseded_history_gaps(repo, clean, introduced=_introduced(repo, clean, repaired)) == []
    admitted = commit_range_admission_report(
        repo,
        target_ref="refs/heads/dev",
        proposed_head=clean,
        remote_head=repaired,
        remote_name="origin",
    )
    assert admitted["verdict"] == "pass", admitted


def test_superseded_history_blocks_a_descendant_of_a_plain_replaced_object(tmp_path):
    """A merge re-importing plain identity-replaced history is refused the same way."""
    repo, old, _ = signature_repository(tmp_path)
    applied = repair.repair_signature(root=repo, expect_head=old, apply=True, authorized=True)
    assert applied["verdict"] == "pass", applied
    new = applied["head"]
    assert isinstance(new, str)
    assert new != old
    tree = git(repo, "rev-parse", f"{old}^{{tree}}")
    lane = git(repo, "commit-tree", "-S", tree, "-p", old, "-m", "fix: lane on old identity")
    merge = git(
        repo,
        "commit-tree",
        "-S",
        tree,
        "-p",
        lane,
        "-p",
        new,
        "-m",
        "chore: merge old lane into repaired dev",
    )
    assert superseded_history_gaps(repo, merge, introduced=_introduced(repo, merge, new)) == [
        f"commit_range_superseded_history:{old}"
    ]
    report = commit_range_admission_report(
        repo,
        target_ref="refs/heads/dev",
        proposed_head=merge,
        remote_head=new,
        remote_name="origin",
    )
    assert report["verdict"] == "block", report
    gaps = report["required_gaps"]
    assert isinstance(gaps, list)
    assert f"commit_range_superseded_history:{old}" in gaps


def test_superseded_history_keeps_the_other_range_gaps(tmp_path):
    """A superseded-history refusal still names the range's signature gap."""
    repo, original, repaired = _history_repair(tmp_path)
    tree = git(repo, "rev-parse", f"{original}^{{tree}}")
    lane = git(repo, "commit-tree", "-S", tree, "-p", original, "-m", "fix: lane on old history")
    merge = git(
        repo,
        "commit-tree",
        "-S",
        tree,
        "-p",
        lane,
        "-p",
        repaired,
        "-m",
        "chore: merge old lane into repaired dev",
    )
    unsigned = git(repo, "commit-tree", tree, "-p", merge, "-m", "fix: unsigned after merge")
    report = commit_range_admission_report(
        repo,
        target_ref="refs/heads/dev",
        proposed_head=unsigned,
        remote_head=repaired,
        remote_name="origin",
    )
    assert report["verdict"] == "block", report
    gaps = report["required_gaps"]
    assert isinstance(gaps, list)
    assert f"commit_range_superseded_history:{original}" in gaps
    assert f"commit_signature_missing:{unsigned}" in gaps


def test_unreadable_range_blocks_the_repaired_history_shortcut(tmp_path):
    """A failed range walk refuses the repaired-history shortcut instead of admitting it."""
    repo, original, repaired = _history_repair(tmp_path)
    admitted = commit_range_admission_report(
        repo,
        target_ref="refs/heads/dev",
        proposed_head=repaired,
        remote_head=original,
        remote_name="origin",
    )
    assert admitted["state"] == "repaired_history", admitted
    report = commit_range_admission_report(
        repo,
        target_ref="refs/heads/dev",
        proposed_head=repaired,
        remote_head=original,
        remote_name="origin",
        accepted_history=("missing-accepted-revision",),
    )
    assert report["verdict"] == "block", report
    assert report["required_gaps"] == [f"commit_range_unreadable:{original}:{repaired}"]


def test_unreadable_range_keeps_the_policy_gap(tmp_path):
    """A failed range walk and an invalid candidate policy are both reported."""
    repo = init_git_repo(tmp_path / "repo")
    baseline = git(repo, "rev-parse", "HEAD")
    proposed = commit_named(repo, "fix: policy", "policy", policy="[commit_policy\n")
    report = commit_range_admission_report(
        repo,
        target_ref="refs/heads/dev",
        proposed_head=proposed,
        remote_head=baseline,
        remote_name="origin",
        accepted_history=("missing-accepted-revision",),
    )
    assert report["verdict"] == "block", report
    gaps = report["required_gaps"]
    assert isinstance(gaps, list)
    assert gaps[0].startswith("commit_policy_toml_invalid:")
    assert gaps[1:] == [f"commit_range_unreadable:{baseline}:{proposed}"]


def test_inconclusive_ancestry_probe_keeps_the_repair_suspected(tmp_path, monkeypatch):
    """An unanswered merge-base probe validates the repair instead of skipping it."""
    repo, original, repaired = _history_repair(tmp_path)
    tree = git(repo, "rev-parse", f"{original}^{{tree}}")
    lane = git(repo, "commit-tree", "-S", tree, "-p", original, "-m", "fix: lane on old history")
    merge = git(
        repo,
        "commit-tree",
        "-S",
        tree,
        "-p",
        lane,
        "-p",
        repaired,
        "-m",
        "chore: merge old lane into repaired dev",
    )
    introduced = _introduced(repo, merge, repaired)
    original_run_git = git_adapter.run_git

    def probe_failed(root, *args, **kwargs):
        if args[:2] == ("merge-base", "--is-ancestor"):
            return subprocess.CompletedProcess(args, 2, "", "probe failed")
        return original_run_git(root, *args, **kwargs)

    monkeypatch.setattr(git_adapter, "run_git", probe_failed)
    assert superseded_history_gaps(repo, merge, introduced=introduced) == [
        f"commit_range_superseded_history:{original}"
    ]


def test_ancestry_separates_a_failed_probe_from_a_negative_answer(tmp_path):
    """The Git owner answers reachable, not reachable, or no answer at all."""
    repo = init_git_repo(tmp_path / "repo")
    first = git(repo, "rev-parse", "HEAD")
    second = commit_named(repo, "fix: second", "second")
    assert ancestry(repo, first, second) is True
    assert ancestry(repo, second, first) is False
    assert ancestry(repo, first, "missing-object") is None
