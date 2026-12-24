"""How a failed Work Lane start compensates what it created, and what it retains."""

import sqlite3
from collections import Counter
from contextlib import closing

import pytest

import ethos.adapters.mutation.lane_lifecycle.start as lane_start
import ethos.adapters.mutation.lane_lifecycle.start_compensate as lane_start_compensate
from ethos.adapters.repo.attestation_set import read_attestation_set
from ethos.adapters.repo.git import ref_head
from ethos.adapters.repo.status.bindings import leases_by_branch
from tests.support.governed_repository import git
from tests.support.lane_start_case import BRANCH
from tests.support.lane_start_case import HOLDER
from tests.support.lane_start_case import observe_start_state
from tests.support.lane_start_case import refuse_start
from tests.support.lifecycle_cases import break_commit

EFFECT_REFUSAL = "worktree_effect_add_failed"
HOOK_REFUSAL = "hook_install_failed:launcher"


@pytest.mark.parametrize("existing", [False, True])
@pytest.mark.parametrize(
    "failure_at",
    ["require_runtime_wheel_provenance", "install_hook_launchers", "holder"],
)
def test_failed_start_only_compensates_resources_created_by_this_invocation(
    start_case, monkeypatch, existing, failure_at
):
    repo, _candidate, target, start = start_case
    if existing:
        assert start(apply=True)["verdict"] == "pass"
        (target / "uncommitted.txt").write_text("preserve existing user content\n")
    before = observe_start_state(repo, target)
    removed = []
    native_remove = lane_start_compensate.remove_worktree

    def remove(root, path, **kwargs):
        removed.append((path, kwargs))
        return native_remove(root, path, **kwargs)

    monkeypatch.setattr(lane_start_compensate, "remove_worktree", remove)
    if failure_at == "holder":
        result = start(
            apply=True, holder_ref="agent:claude:case:foreign" if existing else "invalid"
        )
    else:
        monkeypatch.setattr(lane_start, failure_at, refuse_start)
        result = start(apply=True)
    assert result["verdict"] == "block"
    gap = (
        (f"lease_holder_mismatch:{BRANCH}" if existing else "holder_ref_invalid")
        if failure_at == "holder"
        else "lane_start_failed"
    )
    assert result["required_gaps"] == [gap]
    assert observe_start_state(repo, target) == before
    if existing:
        assert (target / "uncommitted.txt").read_text() == "preserve existing user content\n"
    if not existing and failure_at == "install_hook_launchers":
        assert removed == [
            (
                target,
                {
                    "branch": BRANCH,
                    "head": ref_head(repo, "candidate/dev"),
                    "force": False,
                },
            )
        ]
    else:
        assert removed == []


def test_identical_start_after_compensated_failure_retains_every_effect(start_case, monkeypatch):
    repo, candidate, target, start = start_case
    outcomes = iter(("lane_start_failed", "lane_start_failed", ""))

    def projection(_root):
        if failure := next(outcomes):
            raise ValueError(failure)
        return {"state": "current"}

    monkeypatch.setattr(lane_start, "install_hook_launchers", projection)
    reports = [start(apply=True) for _ in range(3)]
    assert [report["required_gaps"] for report in reports] == [["lane_start_failed"]] * 2 + [[]]
    assert observe_start_state(repo, target)[:2] == (
        git(candidate, "rev-parse", "HEAD"),
        True,
    )
    assert leases_by_branch(repo)[BRANCH]["holder_ref"] == HOLDER
    recorded = Counter(
        (item.payload.body["plan"]["policy"]["transition"], item.plan_digest)
        for item in read_attestation_set(repo)[1]
    )
    assert recorded["lane.start", reports[2]["ref_attestation"]["plan_digest"]] == 3
    assert sorted(recorded.values()) == [2, 3]


@pytest.mark.parametrize(
    "failure",
    [
        "missing_receipt",
        "missing_receipt_with_content",
        "dirty",
        "remove",
        "lease",
        "expiry",
        "ref",
    ],
)
def test_unreceipted_worktree_creation_is_retained_for_recovery(start_case, monkeypatch, failure):
    repo, _candidate, target, start = start_case
    native_add = lane_start.add_worktree

    def interrupted(*args, **kwargs):
        native_add(*args, **kwargs)
        if failure == "missing_receipt_with_content":
            (target / "retained.txt").write_text("unowned residue\n")
        refuse_start(message=EFFECT_REFUSAL)

    def failed_hook(_root):
        if failure == "dirty":
            (target / "retained.txt").write_text("unowned residue\n")
        if failure == "expiry":
            with (
                closing(sqlite3.connect(lane_start.state_database(repo))) as conn,
                conn,
            ):
                conn.execute(
                    "update leases set expires_at = ? where lane_ref = ?",
                    ("2999-01-01T00:00:00+00:00", BRANCH),
                )
        refuse_start(message=HOOK_REFUSAL)

    monkeypatch.setattr(lane_start, "install_hook_launchers", failed_hook)
    if failure.startswith("missing_receipt"):
        monkeypatch.setattr(lane_start, "add_worktree", interrupted)
    elif failure in {"remove", "lease", "ref"}:
        monkeypatch.setattr(
            lane_start_compensate,
            {
                "remove": "remove_worktree",
                "lease": "revoke_lease",
                "ref": "_delete_started_ref",
            }[failure],
            refuse_start,
        )
    worktree_retained = failure in {
        "missing_receipt",
        "missing_receipt_with_content",
        "dirty",
        "remove",
    }
    lease_retained = failure != "ref"
    report = start(apply=True)
    resource = "worktree" if worktree_retained else "lease" if lease_retained else "ref"
    leading = EFFECT_REFUSAL if failure.startswith("missing_receipt") else HOOK_REFUSAL
    assert report["required_gaps"] == [leading, f"lane_start_{resource}_cleanup_failed"]
    assert observe_start_state(repo, target)[:2] == (
        ref_head(repo, "candidate/dev"),
        worktree_retained,
    )
    assert (BRANCH in leases_by_branch(repo)) is lease_retained
    if failure == "expiry":
        assert leases_by_branch(repo)[BRANCH]["expires_at"] == "2999-01-01T00:00:00+00:00"
    if failure in {"missing_receipt_with_content", "dirty"}:
        assert (target / "retained.txt").read_text() == "unowned residue\n"


@pytest.mark.parametrize("residue", [False, True])
def test_an_unconfirmed_lease_mint_keeps_its_ref_and_reads_unknown(
    start_case, monkeypatch, residue
):
    """An unconfirmed lease mint keeps its ref and reads unknown.

    The mint's own commit fails: the ref the Lease may name stays, and a cleanup gap rides
    beside the unknown outcome without turning it into a known refusal.
    """
    _repo, _candidate, target, start = start_case
    native = lane_start.acquire_lease

    def unconfirmed(*args, **kwargs):
        if residue:
            target.mkdir(parents=True)
        with monkeypatch.context() as patch:
            break_commit(patch)
            return native(*args, **kwargs)

    monkeypatch.setattr(lane_start, "acquire_lease", unconfirmed)
    result = start(apply=True)
    uncertain = f"lease_commit_uncertain:{BRANCH}"
    assert (result["verdict"], result["required_gaps"]) == (
        "unknown",
        [uncertain, "lane_start_worktree_cleanup_failed"] if residue else [uncertain],
    )
    assert result["diagnostics"] == [{"kind": "store_unavailable", "message": "OperationalError"}]
    assert (result["ref_state"], result["lease_state"]) == ("present", "missing")
