"""History repair closure: shared corrected objects validate and superseded history is refused."""

import subprocess

import pytest

import ethos.adapters.repo.git as git_adapter
from ethos.adapters.repo.commit.admission import revision_policy_gaps
from ethos.adapters.repo.commit.history import conserved_payload_commits
from ethos.adapters.repo.commit.history import observe_history_repair_mapping
from ethos.adapters.repo.commit.history import prepare_history_repair
from ethos.adapters.repo.commit.history import replacement_payload
from ethos.adapters.repo.commit.integration import commit_range_admission_report
from ethos.adapters.repo.commit.repaired import conserved_set
from ethos.adapters.repo.commit.repaired import superseded_history_gaps
from ethos.adapters.repo.git import ancestry
from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.git_object import unsigned_commit_payload
from ethos.application.hook.admission import admit_commit_range
from ethos.contracts.operations.hook import CommitRangeRequest
from tests.support.fixture_signer import configure_fixture_signer
from tests.support.governed_repository import commit_fixture
from tests.support.governed_repository import git
from tests.support.governed_repository import init_git_repo
from tests.support.signature import repair_fixture_history
from tests.support.signature import resign
from tests.support.signature import signature_repository
from tests.unit.adapters.repo.commit.support import commit_named
from tests.unit.adapters.repo.commit.support import policy_text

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


def _reimported(repo, original, repaired):
    """Merge a lane that still descends from the replaced object into the repaired history."""
    tree = git(repo, "rev-parse", f"{original}^{{tree}}")
    lane = git(repo, "commit-tree", "-S", tree, "-p", original, "-m", "fix: lane on old history")
    parents = ("-p", lane, "-p", repaired)
    return git(repo, "commit-tree", "-S", tree, *parents, "-m", "chore: merge old lane into dev")


def _admission(repo, proposed, peer, **options):
    """Judge one push of the proposed head to the peer's accepted branch."""
    return commit_range_admission_report(
        repo,
        target_ref="refs/heads/dev",
        proposed_head=proposed,
        remote_head=peer,
        remote_name="origin",
        **options,
    )


def test_superseded_history_blocks_a_descendant_of_a_corrected_object(tmp_path):
    """A merge re-importing pre-repair lane history is refused once the peer has the repair."""
    repo, original, repaired = _history_repair(tmp_path)
    merge = _reimported(repo, original, repaired)
    introduced = _introduced(repo, merge, repaired)
    assert superseded_history_gaps(repo, merge, introduced=introduced) == [
        f"commit_range_superseded_history:{original}"
    ]
    report = _admission(repo, merge, repaired)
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
    admitted = _admission(repo, clean, repaired)
    assert admitted["verdict"] == "pass", admitted


def test_superseded_history_blocks_a_descendant_of_a_plain_replaced_object(tmp_path):
    """A merge re-importing plain identity-replaced history is refused the same way."""
    repo, old, _ = signature_repository(tmp_path)
    applied = resign(repo, old, apply=True, authorized=True)
    assert applied["verdict"] == "pass", applied
    new = applied["head"]
    assert isinstance(new, str)
    assert new != old
    merge = _reimported(repo, old, new)
    assert superseded_history_gaps(repo, merge, introduced=_introduced(repo, merge, new)) == [
        f"commit_range_superseded_history:{old}"
    ]
    report = _admission(repo, merge, new)
    assert report["verdict"] == "block", report
    gaps = report["required_gaps"]
    assert isinstance(gaps, list)
    assert f"commit_range_superseded_history:{old}" in gaps


def test_superseded_history_keeps_the_other_range_gaps(tmp_path):
    """A superseded-history refusal still names the range's signature gap."""
    repo, original, repaired = _history_repair(tmp_path)
    merge = _reimported(repo, original, repaired)
    unsigned = git(
        repo, "commit-tree", f"{merge}^{{tree}}", "-p", merge, "-m", "fix: unsigned after merge"
    )
    report = _admission(repo, unsigned, repaired)
    assert report["verdict"] == "block", report
    gaps = report["required_gaps"]
    assert isinstance(gaps, list)
    assert f"commit_range_superseded_history:{original}" in gaps
    assert f"commit_signature_missing:{unsigned}" in gaps


def test_unreadable_range_blocks_the_repaired_history_shortcut(tmp_path):
    """A failed range walk refuses the repaired-history shortcut instead of admitting it."""
    repo, original, repaired = _history_repair(tmp_path)
    admitted = _admission(repo, repaired, original)
    assert admitted["state"] == "repaired_history", admitted
    report = _admission(repo, repaired, original, accepted_history=("missing-accepted-revision",))
    assert report["verdict"] == "block", report
    assert report["required_gaps"] == [f"commit_range_unreadable:{original}:{repaired}"]


def test_unreadable_range_keeps_the_policy_gap(tmp_path):
    """A failed range walk and an invalid candidate policy are both reported."""
    repo = init_git_repo(tmp_path / "repo")
    baseline = git(repo, "rev-parse", "HEAD")
    proposed = commit_named(repo, "fix: policy", "policy", policy="[commit_policy\n")
    report = _admission(repo, proposed, baseline, accepted_history=("missing-accepted-revision",))
    assert report["verdict"] == "block", report
    gaps = report["required_gaps"]
    assert isinstance(gaps, list)
    assert gaps[0].startswith("commit_policy_toml_invalid:")
    assert gaps[1:] == [f"commit_range_unreadable:{baseline}:{proposed}"]


def _fail_ancestry_probe(monkeypatch):
    """Make every merge-base ancestry probe answer nothing, as a failed Git call does."""
    original_run_git = git_adapter.run_git

    def probe_failed(root, *args, **kwargs):
        if args[:2] == ("merge-base", "--is-ancestor"):
            return subprocess.CompletedProcess(args, 2, "", "probe failed")
        return original_run_git(root, *args, **kwargs)

    monkeypatch.setattr(git_adapter, "run_git", probe_failed)


def test_inconclusive_ancestry_probe_keeps_the_repair_suspected(tmp_path, monkeypatch):
    """An unanswered merge-base probe validates the repair instead of skipping it."""
    repo, original, repaired = _history_repair(tmp_path)
    merge = _reimported(repo, original, repaired)
    introduced = _introduced(repo, merge, repaired)
    _fail_ancestry_probe(monkeypatch)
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


def _rewritten_without_receipt(tmp_path):
    """Rewrite the unsigned commit and its signed descendant, then drop the local receipt."""
    repo, _head, _ = signature_repository(tmp_path)
    (repo / ".ethos/workspace.toml").write_text(policy_text(), encoding="utf-8")
    old = commit_fixture(repo, "fix: require fix subjects")
    unsigned = git(repo, "rev-parse", "HEAD~1")
    repaired = repair_fixture_history(
        repo, tmp_path / "original.bundle", corrections={unsigned: {"resign": True}}
    )
    git(repo, "update-ref", "-d", "refs/ethos/attestations-set")
    return repo, old, unsigned, repaired


def test_non_ancestral_rewritten_range_admits_conserved_payloads(tmp_path):
    """A rewritten push with no local receipt skips judgement of conserved commits."""
    repo, old, _unsigned, repaired = _rewritten_without_receipt(tmp_path)
    assert repaired != old
    report = _admission(repo, repaired, old)
    assert report["verdict"] == "pass", report
    assert report["state"] == "admitted"
    assert report["required_gaps"] == []
    assert report["violations"] == []
    revisions = report["revisions"]
    assert isinstance(revisions, list)
    assert set(revisions) == set(_introduced(repo, repaired, old))


def test_non_ancestral_rewritten_range_judges_a_new_commit(tmp_path):
    """A commit whose payload differs from every baseline commit is judged in full."""
    repo, old, _unsigned, repaired = _rewritten_without_receipt(tmp_path)
    tree = git(repo, "rev-parse", f"{repaired}^{{tree}}")
    new = git(repo, "commit-tree", "-S", tree, "-p", repaired, "-m", "legacy new subject")
    report = _admission(repo, new, old)
    assert report["verdict"] == "block", report
    assert report["required_gaps"] == [f"commit_subject_invalid:{new}:legacy new subject"]
    violations = report["violations"]
    assert isinstance(violations, list)
    assert [item["commit"] for item in violations] == [new]


def test_non_ancestral_rewritten_range_judges_a_corrected_commit(tmp_path):
    """A corrected commit changes its payload, so the commit policy judges its identity."""
    repo, _head, _ = signature_repository(tmp_path)
    (repo / ".ethos/workspace.toml").write_text(
        '[commit_policy]\nsubject_pattern = "^fix: .+"\n'
        '[commit_policy.author]\nname = "Right"\nemail = "right@example.invalid"\n',
        encoding="utf-8",
    )
    old = commit_fixture(repo, "fix: constrain the author")
    unsigned = git(repo, "rev-parse", "HEAD~1")
    parent = git(repo, "rev-parse", f"{unsigned}^")
    corrected = run_git(
        repo,
        "commit-tree",
        "-S",
        f"{unsigned}^{{tree}}",
        "-p",
        parent,
        "-m",
        "chore: record native source",
        env={
            "GIT_AUTHOR_NAME": "Wrong",
            "GIT_AUTHOR_EMAIL": "wrong@example.invalid",
            "GIT_COMMITTER_NAME": "Test User",
            "GIT_COMMITTER_EMAIL": "test@example.com",
        },
    ).stdout.strip()
    rewritten = run_git(
        repo,
        "commit-tree",
        "-S",
        f"{old}^{{tree}}",
        "-p",
        corrected,
        "-m",
        "fix: constrain the author",
        env={
            "GIT_AUTHOR_NAME": "Test User",
            "GIT_AUTHOR_EMAIL": "test@example.com",
            "GIT_COMMITTER_NAME": "Test User",
            "GIT_COMMITTER_EMAIL": "test@example.com",
        },
    ).stdout.strip()
    git(repo, "update-ref", "-d", "refs/ethos/attestations-set")
    report = _admission(repo, rewritten, old)
    assert report["verdict"] == "block", report
    gaps = report["required_gaps"]
    assert f"commit_author_identity_mismatch:{corrected}" in gaps
    assert f"commit_author_identity_mismatch:{rewritten}" in gaps


def test_non_ancestral_tag_target_follows_the_superseded_rule(tmp_path):
    """A tag update from the old target to the rewritten one admits conserved payloads."""
    repo, old, _unsigned, repaired = _rewritten_without_receipt(tmp_path)
    report = commit_range_admission_report(
        repo,
        target_ref="refs/tags/v1",
        proposed_head=repaired,
        remote_head=old,
        remote_name="origin",
        trusted_baseline=old,
    )
    assert report["verdict"] == "pass", report
    assert report["baseline_commit"] == old


def test_unreadable_remote_head_keeps_the_gap_without_the_rule(tmp_path):
    """A missing remote head stays unreadable and the range is not admitted."""
    repo, old, _unsigned, repaired = _rewritten_without_receipt(tmp_path)
    missing = "1" * len(old)
    report = _admission(repo, repaired, missing)
    assert report["verdict"] == "block", report
    assert report["required_gaps"] == [f"commit_range_remote_unreadable:{missing}"]


def test_unsigned_superseded_commit_keeps_its_signature_gap(tmp_path):
    """A payload-equal commit without a signature keeps the signature gap."""
    repo, old, _unsigned, _repaired = _rewritten_without_receipt(tmp_path)
    raw = run_git(repo, "cat-file", "commit", old, text=False).stdout
    stripped = (
        run_git(
            repo,
            "hash-object",
            "-t",
            "commit",
            "-w",
            "--stdin",
            stdin=unsigned_commit_payload(raw),
            text=False,
        )
        .stdout.strip()
        .decode()
    )
    assert stripped != old
    report = _admission(repo, stripped, old)
    assert report["verdict"] == "block", report
    gaps = report["required_gaps"]
    assert any(gap.startswith("commit_signature_missing:") for gap in gaps), gaps


def test_conserved_payloads_skip_commits_with_an_unresolved_parent(tmp_path):
    """A shallow history leaves a parent outside the walk; that commit is not called conserved."""
    origin = init_git_repo(tmp_path / "origin")
    commit_named(origin, "chore: first", "first")
    commit_named(origin, "chore: second", "second")
    tip = git(origin, "rev-parse", "HEAD")
    shallow = tmp_path / "shallow"
    subprocess.run(
        ["git", "clone", "--quiet", "--depth", "1", f"file://{origin}", str(shallow)], check=True
    )
    assert (
        conserved_payload_commits(shallow, baseline=tip, proposed=tip, introduced=(tip,))
        == frozenset()
    )


def test_superseded_revision_keeps_privacy_and_observation_gaps():
    """Only subject grammar and identity yield for a superseded revision."""
    report = {
        "required_gaps": [
            "commit_subject_invalid:abc:old subject",
            "commit_message_private_address:abc",
            "commit_observation_unavailable:abc",
            "commit_author_identity_mismatch:abc",
            "commit_signature_missing:abc",
        ],
        "signature": {"required_gaps": ["commit_signature_missing:abc"]},
    }
    assert revision_policy_gaps(report, superseded=True) == [
        "commit_message_private_address:abc",
        "commit_observation_unavailable:abc",
        "commit_signature_missing:abc",
    ]


def test_inconclusive_ancestry_probe_does_not_mark_commits_conserved(tmp_path, monkeypatch):
    """An unanswered ancestry probe judges the introduced commits in full."""
    repo, old, _unsigned, repaired = _rewritten_without_receipt(tmp_path)
    _fail_ancestry_probe(monkeypatch)
    introduced = _introduced(repo, repaired, old)
    assert conserved_set(repo, None, old, repaired, introduced, creation=False) == frozenset()


def test_fetch_remote_head_retrieves_the_exact_object_from_the_remote(tmp_path):
    """The remote head object absent from the clone is fetched by its exact ID."""
    origin = init_git_repo(tmp_path / "origin")
    clone = tmp_path / "clone"
    subprocess.run(["git", "clone", "--quiet", str(origin), str(clone)], check=True)
    head = git(clone, "rev-parse", "HEAD")
    later = commit_named(origin, "fix: later", "later")
    missing = run_git(clone, "cat-file", "-e", f"{later}^{{commit}}", check=False)
    assert missing.returncode != 0
    request = CommitRangeRequest(
        target_ref="refs/heads/main",
        proposed_head=head,
        remote_head=later,
        remote="origin",
        fetch_remote_head=True,
        authorize=True,
    )
    admit_commit_range(clone, request)
    present = run_git(clone, "cat-file", "-e", f"{later}^{{commit}}", check=False)
    assert present.returncode == 0
