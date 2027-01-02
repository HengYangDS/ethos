"""A rebuilt history publishes into empty peers, its tags first, and is not judged again."""

from types import SimpleNamespace
from typing import TYPE_CHECKING
from typing import Any

import pytest

import ethos.adapters.mutation.accepted.rebuild as rebuild
import ethos.adapters.repo.release as release
import ethos.application.publication.rebuilt as rebuilt
from ethos.adapters.admission.publication import publication_proof_admission
from ethos.adapters.process import ProcessExecutionError
from ethos.adapters.repo.commit.rebuild.side_store import side_repository
from ethos.adapters.repo.git import current_tree
from ethos.contracts.operations.publish import PublishRequest
from ethos.contracts.outcome import OutcomeError
from ethos.contracts.outcome import refuse
from ethos.contracts.outcome import refused_gaps
from ethos.repository.paradigm.peer_identity import marker_image
from ethos.repository.paradigm.peer_identity import rebuild_image
from ethos.result import EthosResult
from tests.support.ethos_cli_runner import run_ethos
from tests.support.ethos_cli_runner import run_ethos_blocked
from tests.support.governed_repository import commit_fixture
from tests.support.governed_repository import git
from tests.support.governed_repository import write_active_commitment
from tests.support.proof import seed_executed_proof
from tests.support.rebuild import F1
from tests.support.rebuild import H1
from tests.support.rebuild import KEY_TEXT
from tests.support.rebuild import PEER
from tests.support.rebuild import digest
from tests.support.rebuild import entry
from tests.support.rebuild import identify_peers
from tests.support.rebuild import record
from tests.unit.cli.land.publication.support import TAG_REF
from tests.unit.cli.land.publication.support import accepted_release_fixture
from tests.unit.cli.land.publication.support import pre_push
from tests.unit.cli.land.publication.support import pre_push_report
from tests.unit.cli.land.publication.support import publication_peers
from tests.unit.cli.land.publication.support import release_cli

if TYPE_CHECKING:
    from pathlib import Path

RECORD = "openspec/changes/fixture-change/rebuild.toml"
BRANCHES = ("refs/heads/dev", "refs/heads/main")
IMAGES = {
    "spans": marker_image("prefix", H1, "", F1),
    "hosts": marker_image("host", H1),
    "paths": marker_image("path", path=F1),
}


def _released_and_rebuilt(
    tmp_path: Path, *, retired: bool = False, released: bool = True
) -> tuple[Path, dict[str, Path], dict[str, str], str]:
    """One tag and an accepted record, rebuilt; returns the old values and the new head.

    With `retired`, the record also retires one branch, which the rebuild then removes. With
    `released` unset, a signed tag is created without a release record.
    """
    repo, _main, _old, head = accepted_release_fixture(
        tmp_path, release_mirror="accepted_ff", peer_text=PEER
    )
    if not released:
        git(repo, "tag", "-s", "-m", "Release 1.2.3", "v1.2.3", head)
    else:
        assert release_cli(repo, head, head, "--apply", "--authorize")["verdict"] == "pass"
    peers = publication_peers(repo, tmp_path)
    identify_peers(repo)
    absent = '{ gitlab = "absent", github = "absent" }'
    tag = digest(rebuild_image("oid", git(repo, "rev-parse", TAG_REF)))
    declared = {
        "refs/heads/main": ("rebuild", '"old"'),
        "refs/heads/candidate/dev": ("rebuild", '"old"'),
        TAG_REF: ("retag", f'{{ digest = "{tag}" }}'),
    }
    if retired:
        declared["refs/heads/old-line"] = ("retire", '"old"')
    refs = "".join(
        f'\n[refs."{ref}"]\ndisposition = "{disposition}"\nold = {value}\npeers = {absent}\n'
        for ref, (disposition, value) in declared.items()
    )
    entries = {kind: entry(image, head, path="notes/peer.txt") for kind, image in IMAGES.items()}
    candidate = tmp_path / "repo"
    write_active_commitment(candidate)
    (candidate / RECORD).write_text(record(head, dev=absent, refs=refs, **entries))
    old = commit_fixture(candidate, "docs: declare the rebuild")
    seed_executed_proof(candidate, old)
    closeout = ("land", "--closeout", "--apply", "--authorize", "--expect-head", head)
    run_ethos(*closeout, "--candidate-head", old, "--json", cwd=repo)
    if retired:
        git(repo, "branch", "old-line", old)
    before = {ref: git(repo, "rev-parse", ref) for ref in (TAG_REF, *BRANCHES)}
    backup = tmp_path / "originals.bundle"
    git(repo, "bundle", "create", str(backup), "--all")
    report = rebuild.rebuild_history(
        repo, record=RECORD, key=KEY_TEXT, expect_head=old, backup=backup, authorized=True
    )
    assert report["verdict"] == "pass", report
    new = str(report["head"])
    seed_executed_proof(repo, new)
    return repo, peers, before, new


def _publish(repo: Path, head: str, *args: str, blocked: bool = False) -> dict[str, Any]:
    runner = run_ethos_blocked if blocked else run_ethos
    return runner("publish", "--rebuild", RECORD, "--expect-head", head, *args, "--json", cwd=repo)


def _replaced(refs: tuple[str, ...]) -> set[str]:
    return {f"rebuild_peer_not_empty:gitlab:{ref}" for ref in refs}


def _held(peer: Path) -> dict[str, str]:
    rows = git(peer, "for-each-ref", "--format=%(refname) %(objectname)").splitlines()
    return dict(row.split(" ") for row in rows)


def test_a_rebuilt_history_reaches_only_empty_peers_and_continues(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The old project refuses, a stopped run continues, and collected originals change nothing."""
    repo, peers, before, new = _released_and_rebuilt(tmp_path)
    after = {ref: git(repo, "rev-parse", ref) for ref in before}
    assert not set(before.values()) & set(after.values())
    for path in (repo, tmp_path / "repo"):
        git(path, "reflog", "expire", "--expire=now", "--all")
    git(repo, "gc", "-q", "--prune=now")
    assert not any(current_tree(repo, original) for original in before.values())
    originals = str(side_repository(repo, "fixture-rebuild"))
    git(peers["gitlab"], "fetch", "-q", originals, *(f"{ref}:{ref}" for ref in before))

    refused = _publish(repo, new, "--apply", blocked=True)["required_gaps"]
    assert "authorization_required" in refused
    assert {"rebuild_peer_not_empty:gitlab", *_replaced(BRANCHES)} <= set(refused)
    assert "rebuild_peer_not_empty" in pre_push(repo, after[TAG_REF], before[TAG_REF])[1]
    main = "refs/heads/main"
    _code, branch = pre_push_report(repo, after[main], before[main], ref=main)
    assert branch["decision"] == {"action": "block", "reason": "rebuild_peer_not_empty"}
    assert (_held(peers["gitlab"]), _held(peers["github"])) == (before, {})

    for ref in before:
        git(peers["gitlab"], "update-ref", "-d", ref)
    sent: list[tuple[str, ...]] = []
    judged: list[tuple[object, object]] = []
    stops = [True]
    project = rebuilt.project_publication

    def observed(root: Path, request: PublishRequest) -> EthosResult:
        if request.apply and sent and stops:
            stops.clear()
            raise KeyboardInterrupt
        result = project(root, request)
        sent.extend([result.summary["target_refs"]] if request.apply else [])
        for report in result.data["push_admission"].values():
            commits = report["commit_policy_admission"]
            judged.append((commits["state"], tuple(commits["revisions"])))
        return result

    monkeypatch.setattr(rebuilt, "project_publication", observed)
    chosen = {"apply": True, "authorize": True, "expect_head": new, "peer_ids": ("github",)}
    with pytest.raises(KeyboardInterrupt):
        rebuilt.publish_rebuilt(repo, PublishRequest.model_validate({"rebuild": RECORD} | chosen))
    assert (_held(peers["gitlab"]), _held(peers["github"])) == ({}, {TAG_REF: after[TAG_REF]})
    preview = _publish(repo, new)
    assert preview["summary"]["missing_refs"] == {"gitlab": 3, "github": 2}

    done = _publish(repo, new, "--apply", "--authorize")
    assert (done["verdict"], done["state"], done["next_action"]) == ("pass", "published", "")
    assert [_held(peer) for peer in peers.values()] == [after] * 2
    assert sent == [(TAG_REF,), (TAG_REF,), BRANCHES]
    assert set(judged) == {("accepted_content", ())}

    git(repo, "update-ref", "-d", TAG_REF)
    lost = _publish(repo, new, blocked=True)
    assert (lost["verdict"], list(lost["required_gaps"])) == ("block", ["rebuild_ref_state"])


def test_a_rebuilt_tag_publishes_under_the_grammar_of_its_original_release(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Today's CHANGELOG grammar never re-judges a rebuilt tag: its original record qualifies it."""

    def later_grammar(_text: str | None, **_kwargs: object) -> tuple[str, ...]:
        return ("release_changelog_heading_invalid:Unreleased",)

    repo, peers, _before, new = _released_and_rebuilt(tmp_path)
    monkeypatch.setattr(release, "changelog_errors", later_grammar)

    done = _publish(repo, new, "--apply", "--authorize")

    assert (done["verdict"], done["state"]) == ("pass", "published")
    assert _held(peers["github"])[TAG_REF] == git(repo, "rev-parse", TAG_REF)


def test_a_rebuilt_tag_without_a_release_record_publishes_on_its_rebuild(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """No release record names its original; the rebuild's applied result qualifies it."""

    def later_grammar(_text: str | None, **_kwargs: object) -> tuple[str, ...]:
        return ("release_changelog_heading_invalid:Unreleased",)

    repo, peers, _before, new = _released_and_rebuilt(tmp_path, released=False)
    monkeypatch.setattr(release, "changelog_errors", later_grammar)

    done = _publish(repo, new, "--apply", "--authorize")

    assert (done["verdict"], done["state"]) == ("pass", "published"), done
    assert _held(peers["github"])[TAG_REF] == git(repo, "rev-parse", TAG_REF)


def test_a_rebuilt_tag_qualifies_on_the_head_its_rebuild_put_in_place(tmp_path: Path) -> None:
    """The rebuild's own head qualifies it, so a landing after the rebuild cannot move its proof."""
    repo, _peers, _before, new = _released_and_rebuilt(tmp_path, released=False)
    (repo / "AFTER.md").write_text("after\n", encoding="utf-8")
    later = commit_fixture(repo, "docs: after the rebuild")

    made = release.mapped_release_provenance(repo, ref=TAG_REF, oid=git(repo, "rev-parse", TAG_REF))

    assert made is not None, made
    assert made[2]["rebuild"]["accepted_head"] == new
    assert later != new


def test_a_mapped_tag_outside_its_rebuild_head_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A rebuild result that does not contain the mapped commit cannot qualify the tag."""
    repo, _peers, _before, _new = _released_and_rebuilt(tmp_path, released=False)
    tag = git(repo, "rev-parse", TAG_REF)
    made = release.completed_signature_repair(repo, new=tag)
    assert made is not None, made
    elsewhere = git(repo, "commit-tree", f"{made['new']}^{{tree}}", "-m", "chore: elsewhere")
    monkeypatch.setattr(
        release,
        "completed_signature_repair",
        lambda *_args, **_kwargs: {**made, "accepted_head": elsewhere},
    )

    with pytest.raises(OutcomeError) as error:
        release.mapped_release_provenance(repo, ref=TAG_REF, oid=tag)

    assert refused_gaps(error.value) == ("release_source_not_current_accepted",)


def test_a_retired_ref_is_never_published_and_never_names_a_missing_one(tmp_path: Path) -> None:
    """The apply removed the retired branch; publish sends the rest and names no missing ref."""
    repo, peers, _before, new = _released_and_rebuilt(tmp_path, retired=True)

    preview = _publish(repo, new)

    assert (preview["verdict"], preview["state"]) == ("pass", "ready_to_publish")
    assert preview["summary"]["missing_refs"] == {"gitlab": 3, "github": 3}
    done = _publish(repo, new, "--apply", "--authorize")
    assert (done["verdict"], done["state"]) == ("pass", "published")
    assert all("refs/heads/old-line" not in _held(peer) for peer in peers.values())


def test_a_git_failure_while_the_steps_are_read_is_a_blocked_result(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A Git failure before any step ends the run with its gap, never as an escaped exception."""
    repo, _peers, _before, new = _released_and_rebuilt(tmp_path)

    def failing(*_args: object) -> list[object]:
        code = "git_executable_unavailable"
        raise ProcessExecutionError(code, reason="git not found")

    monkeypatch.setattr(rebuilt, "rebuilt_steps", failing)
    request = PublishRequest.model_validate({"rebuild": RECORD, "expect_head": new})

    result = rebuilt.publish_rebuilt(repo, request)

    assert (result.verdict, result.state, list(result.required_gaps)) == (
        "block",
        "blocked",
        ["git_executable_unavailable"],
    )


def test_an_unknown_readiness_stays_unknown_with_its_gaps(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A gap beside an unconfirmed observation never turns the unknown into a known refusal."""
    repo, _peers, _before, new = _released_and_rebuilt(tmp_path)
    unobserved = EthosResult(
        command="publish", verdict="unknown", state="unknown", required_gaps=("peer_unobserved",)
    )
    monkeypatch.setattr(rebuilt, "project_publication", lambda *_args, **_kwargs: unobserved)
    request = PublishRequest.model_validate({"rebuild": RECORD, "apply": True, "expect_head": new})

    result = rebuilt.publish_rebuilt(repo, request)

    assert (result.verdict, result.state) == ("unknown", "unknown")
    assert "authorization_required" in result.required_gaps


def test_a_deletion_push_cannot_remove_an_original_of_the_rebuild(
    tmp_path: Path,
) -> None:
    """A zero new value is a retirement, and it still may not delete an original ref."""
    repo, _peers, before, _new = _released_and_rebuilt(tmp_path)
    main = "refs/heads/main"

    _code, report = pre_push_report(repo, "0" * 40, before[main], ref=main)

    assert report["decision"] == {"action": "block", "reason": "rebuild_peer_not_empty"}
    assert "rebuild_peer_not_empty" in report["required_gaps"]


def test_two_retag_receipts_are_refused_as_ambiguous(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Only the absence of a receipt falls through to the rebuild's pairs; duplicates refuse."""
    repo, _peers, before, _new = _released_and_rebuilt(tmp_path)
    oid = before[TAG_REF]
    receipt = SimpleNamespace(predicate="release:mapped-retag", subject=f"git:annotated-tag:{oid}")
    monkeypatch.setattr(release, "read_attestation_set", lambda _root: ("", (receipt, receipt)))

    with pytest.raises(OutcomeError) as refused:
        release.mapped_release_provenance(repo, ref=TAG_REF, oid=oid)

    assert "release_retag_receipt_ambiguous" in str(refused.value)


def test_the_rebuild_probe_asks_for_the_head_it_publishes(tmp_path: Path) -> None:
    """A probe without its head refuses like an ordinary probe, and names no foreign step."""
    repo, _peers, _before, _new = _released_and_rebuilt(tmp_path)
    request = PublishRequest.model_validate({"rebuild": RECORD})

    result = rebuilt.publish_rebuilt(repo, request)

    assert (result.verdict, result.state, result.next_action) == ("block", "blocked", "")
    assert list(result.required_gaps) == ["expect_head_required"]


def test_an_unconfirmed_step_read_keeps_the_unknown_state(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A refusal that carries an unconfirmed verdict never reports as a known block."""
    repo, _peers, _before, new = _released_and_rebuilt(tmp_path)

    def unobserved(*_args: object) -> list[object]:
        refuse("rebuild_peer_unread:gitlab", verdict="unknown")

    monkeypatch.setattr(rebuilt, "rebuilt_steps", unobserved)
    request = PublishRequest.model_validate({"rebuild": RECORD, "expect_head": new})

    result = rebuilt.publish_rebuilt(repo, request)

    assert (result.verdict, result.state) == ("unknown", "unknown")
    assert list(result.required_gaps) == ["rebuild_peer_unread:gitlab"]


def test_a_malformed_rebuild_qualification_never_publishes_on_the_tag_itself(
    tmp_path: Path,
) -> None:
    """A `rebuild` key whose value is unreadable fails closed, never back to the tag's own head."""
    repo, _peers, _before, new = _released_and_rebuilt(tmp_path, released=False)
    tagged = git(repo, "rev-parse", TAG_REF)
    good = publication_proof_admission(
        repo, tagged, ("release_root",), qualification={"rebuild": {"accepted_head": new}}
    )
    bad = publication_proof_admission(
        repo, tagged, ("release_root",), qualification={"rebuild": None}
    )

    assert good["verdict"] == "pass", good
    assert bad["verdict"] == "block", bad
    assert "proof_not_proven" in bad["required_gaps"], bad
