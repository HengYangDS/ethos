"""Fence linked-lane retirement with current actor, lease and absorption facts."""

from pathlib import Path
from unittest.mock import Mock

import pytest

import ethos.adapters.mutation.lane_retirement.effects as effects
import ethos.adapters.mutation.lane_retirement.linked as linked
import ethos.adapters.mutation.lane_retirement.linked_admission as linked_admission
from ethos.adapters.actor import TAKEOVER_STEP
from ethos.adapters.mutation.lane_retirement.linked import retire_linked_work_lane
from ethos.contracts.branch.roles import BranchRolePolicy
from ethos.contracts.retirement import LinkedRetirementRequest
from tests.support.lifecycle_cases import observe_session

SOURCE = "work/source"
SUCCESSOR = "work/successor"
SOURCE_HEAD = "a" * 40
ACCEPTED = "b" * 40
SUCCESSOR_HEAD = "c" * 40


# These projections are read on the declared basis; the derived one has its own tests.
pytestmark = pytest.mark.usefixtures("declared_identity")


def _worktree(branch: str = SOURCE, head: str = SOURCE_HEAD) -> dict[str, object]:
    return {"role": "work_lane", "branch": branch, "head": head, "path": f"/{branch}"}


def _lane(
    *,
    branch: str = SOURCE,
    head: str = SOURCE_HEAD,
    gaps: list[str] | None = None,
    lease_state: str = "valid",
    holder: str = "agent:test:holder",
) -> dict[str, object]:
    return {
        "branch": branch,
        "head": head,
        "path": f"/{branch}",
        "required_gaps": gaps or [],
        "lease_state": lease_state,
        "lease": {"holder_ref": holder},
    }


def _stub_retirement(
    monkeypatch: pytest.MonkeyPatch,
    *,
    worktrees: list[dict[str, object]],
    lanes: dict[str, dict[str, object]] | None = None,
    accepted: str = ACCEPTED,
    current_branch: str = "",
    verified_refs: set[str] | None = None,
    stub_holder_gaps: bool = True,
) -> Mock:
    lane_map = lanes or {}
    content_observer = Mock(return_value={})
    refs = verified_refs if verified_refs is not None else {str(row["branch"]) for row in worktrees}
    monkeypatch.setattr(linked, "repository_root", lambda root: root)
    monkeypatch.setattr(linked, "workspace_status", lambda _repo: {"worktrees": worktrees})
    monkeypatch.setattr(linked, "load_branch_role_policy", lambda _repo: BranchRolePolicy())
    monkeypatch.setattr(linked, "leases_by_branch", lambda _repo: {})
    monkeypatch.setattr(linked_admission, "unreviewed_content", content_observer)
    monkeypatch.setattr(effects, "control_root", lambda *_args: None)
    monkeypatch.setenv("ETHOS_ACTOR", "agent:test:holder")
    if stub_holder_gaps:
        monkeypatch.setattr(effects, "holder_gaps", lambda _lane: [])
    monkeypatch.setattr(effects, "archived_carrier_absorption", lambda *_args, **_kwargs: None)
    monkeypatch.setattr(
        effects,
        "lane",
        lambda _repo, row, *_args, **_kwargs: lane_map.get(
            str(row["branch"]), _lane(branch=str(row["branch"]), head=str(row["head"]))
        ),
    )

    def output(_repo: Path, *args: str) -> str | None:
        if args == ("rev-parse", "dev"):
            return accepted
        if args[:2] == ("rev-parse", "--verify"):
            return args[2] if args[2] in refs else None
        if args == ("symbolic-ref", "--short", "HEAD"):
            return current_branch
        return None

    monkeypatch.setattr(effects, "output", output)
    return content_observer


@pytest.mark.parametrize(
    ("updates", "lane_gaps", "expected"),
    [
        ({"branch": ""}, [], {"retire_branch_required"}),
        ({"branch": "work/missing"}, [], {"retire_branch_not_found"}),
        ({"authorize": False}, [], {"authorization_required"}),
        ({"expect_head": ""}, [], {"expect_head_required"}),
        ({}, [], {"retirement_control_root_unavailable"}),
        (
            {"expect_head": "d" * 40},
            ["work_lane_dirty"],
            {"work_lane_dirty", "expect_head_mismatch"},
        ),
    ],
)
def test_landed_public_pre_effect_matrix_is_fail_closed(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    updates,
    lane_gaps: list[str],
    expected: set[str],
) -> None:
    _stub_retirement(monkeypatch, worktrees=[_worktree()], lanes={SOURCE: _lane(gaps=lane_gaps)})
    retirement_request = LinkedRetirementRequest(
        **{"branch": SOURCE, "expect_head": SOURCE_HEAD, "apply": True, "authorize": True} | updates
    )
    compiled: list[bool] = []
    monkeypatch.setattr(
        linked, "compile_retirement_operation", lambda *_args, **_kwargs: compiled.append(True)
    )

    report = retire_linked_work_lane(root=tmp_path, mode="landed", request=retirement_request)

    gaps, mutation = report["required_gaps"], report["mutation"]
    assert isinstance(gaps, list)
    assert isinstance(mutation, dict)
    assert expected <= set(gaps)
    if expected == {"retirement_control_root_unavailable"}:
        assert gaps == ["retirement_control_root_unavailable"]
    assert mutation["decision"]["verdict"] == report["verdict"]
    assert compiled == []


@pytest.mark.parametrize(
    ("lease_state", "holder", "actor", "expected"),
    [
        ("valid", "agent:test:holder", "agent:test:holder", set()),
        ("valid", "agent:test:holder", "", {f"invocation_actor_missing:{SOURCE}"}),
        (
            "valid",
            "agent:test:holder",
            "agent:test:other",
            {"foreign_work_lane_retire_authority_required"},
        ),
        (
            "expired",
            "agent:test:former",
            "agent:test:cleanup",
            {"foreign_work_lane_retire_authority_required"},
        ),
        # An expired Lease stays its own holder's to retire; only another caller is refused.
        ("expired", "agent:test:former", "agent:test:former", set()),
        ("expired", "agent:test:former", "", {f"invocation_actor_missing:{SOURCE}"}),
        ("missing", "", "agent:test:cleanup", set()),
        ("missing", "", "", {f"invocation_actor_missing:{SOURCE}"}),
        ("unknown", "", "agent:test:cleanup", {f"work_lane_lease_unknown:{SOURCE}"}),
        ("unknown", "", "", {f"work_lane_lease_unknown:{SOURCE}"}),
    ],
)
def test_landed_public_actor_and_lease_state_matrix(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    lease_state: str,
    holder: str,
    actor: str,
    expected: set[str],
) -> None:
    lane = _lane(lease_state=lease_state, holder=holder)
    _stub_retirement(
        monkeypatch, worktrees=[_worktree()], lanes={SOURCE: lane}, stub_holder_gaps=False
    )
    monkeypatch.setenv("ETHOS_ACTOR", actor)

    report = retire_linked_work_lane(
        root=tmp_path,
        mode="landed",
        request=LinkedRetirementRequest(branch=SOURCE, expect_head=SOURCE_HEAD),
    )

    gaps, mutation = report["required_gaps"], report["mutation"]
    assert isinstance(gaps, list)
    assert isinstance(mutation, dict)
    assert set(gaps) == expected
    expected_verdict = (
        "unknown" if lease_state == "unknown" else "pass" if not expected else "block"
    )
    assert report["verdict"] == expected_verdict
    # The stub Lease carries no generation, so a foreign actor's step is the lane's status.
    if "foreign_work_lane_retire_authority_required" in expected:
        assert report["next_action"] == f"ethos lane status --root {tmp_path.as_posix()} --json"
    assert mutation["decision"]["policy_refs"] == [
        (
            "openspec/specs/repository-governance/spec.md"
            "#linked-work-lane-retirement-has-one-exact-effect"
        )
    ]


_READABLE = {"generation": 3, "expires_at": "2099-01-01T00:00:00Z"}


@pytest.mark.parametrize(
    ("holder", "coordinates", "linked"),
    [
        ("agent:test:holder", _READABLE, True),
        ("agent:test:holder", {}, True),
        ("", _READABLE, True),
        # A retained topic without a linked worktree has no lane: its authority is empty.
        ("agent:test:holder", _READABLE, False),
    ],
    ids=["readable", "no-coordinates", "no-holder", "no-lane"],
)
def test_a_foreign_actor_is_offered_the_handoff_or_keeps_the_lane_status_step(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    holder: str,
    coordinates: dict[str, object],
    *,
    linked: bool,
) -> None:
    """A readable Lease names its handoff; no other continues to the retirement that refused."""
    lane = _lane(holder=holder)
    lane["lease"] = effects.retirement_lease({"holder_ref": holder} | coordinates)
    _stub_retirement(
        monkeypatch,
        worktrees=[_worktree()] if linked else [],
        lanes={SOURCE: lane},
        stub_holder_gaps=False,
    )
    monkeypatch.setenv("ETHOS_ACTOR", "agent:test:other")
    kept = LinkedRetirementRequest(
        branch=SOURCE, expect_head=SOURCE_HEAD, absorbed_by="refs/heads/work/kept", apply=True
    )

    report = retire_linked_work_lane(root=tmp_path, mode="superseded", request=kept)

    foreign = {"foreign_work_lane_retire_authority_required", "lane_retirement_receipt_required"}
    assert foreign <= set(report["required_gaps"])
    offered = bool(holder and coordinates and linked)
    handoff = (
        "ethos lane handoff transfer --generation 3 --expires-at 2099-01-01T00:00:00Z"
        f" --branch {SOURCE} --holder-ref agent:test:holder --target-holder-ref agent:test:other"
        f" --root {Path(f'/{SOURCE}').resolve().as_posix()} --json"
    )
    status = f"ethos lane status --root {tmp_path.as_posix()} --json"
    assert report["next_action"] == (handoff if offered else status)
    assert report["user_decision_required"] is offered


_OWN = "agent:claude:session:local_real"
_BOUND_ELSEWHERE = {"runtime": "claude", "session_id": "local_other"}


@pytest.mark.parametrize(
    ("holder", "binding", "gap", "step"),
    [
        (_OWN, None, "lease_binding_missing", "ethos lane lease rebind --generation 3 "),
        ("agent:test:holder", None, "lease_binding_missing", TAKEOVER_STEP),
        (_OWN, _BOUND_ELSEWHERE, "lease_binding_mismatch", TAKEOVER_STEP),
    ],
    ids=["own-unbound", "label-unbound", "bound-elsewhere"],
)
def test_an_identity_refusal_names_its_one_recovery(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, holder, binding, gap, step
) -> None:
    """Only the session a Lease names rebinds it; every other identity refusal is a takeover."""
    lane = _lane()
    lane["lease"] = effects.retirement_lease(
        {"holder_ref": holder, "holder_binding": binding} | _READABLE
    )
    _stub_retirement(
        monkeypatch, worktrees=[_worktree()], lanes={SOURCE: lane}, stub_holder_gaps=False
    )
    monkeypatch.setenv("ETHOS_ACTOR", holder)
    observe_session(monkeypatch, "local_real")
    request = LinkedRetirementRequest(branch=SOURCE, expect_head=SOURCE_HEAD)

    report = retire_linked_work_lane(root=tmp_path, mode="landed", request=request)

    assert f"{gap}:{SOURCE}" in report["required_gaps"]
    assert str(report["next_action"]).startswith(step)
    assert report["user_decision_required"] is True


@pytest.mark.parametrize(
    ("branch", "worktrees", "verified", "gap"),
    [
        ("", [], set(), "superseded_retire_branch_required"),
        ("work/missing", [], set(), "superseded_retire_branch_not_found"),
        ("dev", [], {"dev"}, "superseded_retire_not_work_lane"),
        (SOURCE, [], {SOURCE}, "superseded_retire_worktree_not_linked"),
    ],
)
def test_superseded_public_target_resolution_rejects_invalid_subjects(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    branch: str,
    worktrees: list[dict[str, object]],
    verified: set[str],
    gap: str,
) -> None:
    _stub_retirement(monkeypatch, worktrees=worktrees, verified_refs=verified)

    report = retire_linked_work_lane(
        root=tmp_path,
        mode="superseded",
        request=LinkedRetirementRequest(
            branch=branch, expect_head=SOURCE_HEAD, absorbed_by=ACCEPTED, reason="absorbed"
        ),
    )

    gaps = report["required_gaps"]
    assert isinstance(gaps, list)
    assert gap in gaps


def test_superseded_public_successor_filters_only_missing_source_lease(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    source = _lane(
        gaps=[f"work_lane_missing_lease:{SOURCE}", "work_lane_dirty"], lease_state="valid"
    )
    successor = _lane(branch=SUCCESSOR, head=SUCCESSOR_HEAD)
    content_observer = _stub_retirement(
        monkeypatch,
        worktrees=[_worktree(), _worktree(SUCCESSOR, SUCCESSOR_HEAD)],
        lanes={SOURCE: source, SUCCESSOR: successor},
        current_branch=SUCCESSOR,
    )

    report = retire_linked_work_lane(
        root=tmp_path,
        mode="superseded",
        request=LinkedRetirementRequest(
            branch=SOURCE,
            expect_head=SOURCE_HEAD,
            absorbed_by=SUCCESSOR_HEAD,
            reason="absorbed by successor",
        ),
    )

    content_observer.assert_called_once_with(Path(str(source["path"])))
    gaps = set(report["required_gaps"])
    assert f"work_lane_missing_lease:{SOURCE}" not in gaps
    assert {"work_lane_dirty", "retirement_source_lease_present"} <= set(gaps)


@pytest.mark.parametrize(
    ("absorbed_by", "archive_absorption", "ancestor", "gap"),
    [
        (ACCEPTED, False, False, "superseded_lane_not_absorbed_by_accepted"),
        (ACCEPTED, True, False, ""),
        (SUCCESSOR_HEAD, False, False, "superseded_lane_not_absorbed_by_successor"),
        (SUCCESSOR_HEAD, False, True, ""),
    ],
)
def test_superseded_public_absorption_authority_matrix(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    absorbed_by: str,
    archive_absorption: object,
    ancestor: object,
    gap: str,
) -> None:
    successor_rows = [_worktree(SUCCESSOR, SUCCESSOR_HEAD)] if absorbed_by == SUCCESSOR_HEAD else []
    lanes = {SOURCE: _lane()}
    if successor_rows:
        lanes[SUCCESSOR] = _lane(branch=SUCCESSOR, head=SUCCESSOR_HEAD)
    _stub_retirement(
        monkeypatch,
        worktrees=[_worktree(), *successor_rows],
        lanes=lanes,
        current_branch=SUCCESSOR if successor_rows else "",
    )
    monkeypatch.setattr(effects, "absorbed", lambda *_args: ancestor)
    monkeypatch.setattr(linked_admission, "is_ancestor", lambda *_args: ancestor)
    if archive_absorption:
        monkeypatch.setattr(
            effects, "archived_carrier_absorption", lambda *_args, **_kwargs: {"change": "archived"}
        )

    report = retire_linked_work_lane(
        root=tmp_path,
        mode="superseded",
        request=LinkedRetirementRequest(
            branch=SOURCE, expect_head=SOURCE_HEAD, absorbed_by=absorbed_by, reason="absorbed"
        ),
    )

    gaps = report["required_gaps"]
    assert isinstance(gaps, list)
    if gap:
        assert gap in gaps
    else:
        assert not any(str(item).startswith("superseded_lane_not_absorbed") for item in gaps)


@pytest.mark.parametrize("failed", [False, True], ids=["retired", "partial-transition"])
def test_linked_apply_preserves_order_receipt_and_exact_effect_result(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, *, failed: bool
) -> None:
    _stub_retirement(monkeypatch, worktrees=[_worktree()], lanes={SOURCE: _lane()})
    monkeypatch.setattr(effects, "control_root", lambda *_args: tmp_path)
    monkeypatch.setattr(effects, "effect_gaps", lambda *_args, **_kwargs: [])
    compiled = object()
    receipt = {"path": "/receipt", "sha256": "sha256:" + "d" * 64}
    calls: list[str] = []
    outcome = {
        "verdict": "block" if failed else "pass",
        "state": "partial_transition" if failed else "retired",
        "observed": {
            "worktree_state": "absent",
            "ref_state": "expected" if failed else "absent",
            "lease_state": "expected" if failed else "absent",
            "accepted_state": "expected",
        },
        "completed_effects": ["remove_worktree"]
        if failed
        else ["remove_worktree", "delete_ref", "revoke_lease"],
        "remaining_effects": ["delete_ref", "revoke_lease"] if failed else [],
        "required_gaps": ["branch_delete_failed_after_worktree_removed"] if failed else [],
        "stderr": "git effect rejected" if failed else "",
        "next_action": "ethos status",
        "user_decision_required": False,
    }
    monkeypatch.setattr(
        linked,
        "compile_retirement_operation",
        lambda *_args, **_kwargs: calls.append("compile") or compiled,
    )
    monkeypatch.setattr(
        linked, "persist_operation", lambda *_args, **_kwargs: calls.append("persist") or receipt
    )
    monkeypatch.setattr(
        linked, "apply_operation", lambda *_args, **_kwargs: calls.append("apply") or outcome
    )
    report = retire_linked_work_lane(
        root=tmp_path,
        mode="landed",
        request=LinkedRetirementRequest(
            branch=SOURCE, expect_head=SOURCE_HEAD, authorize=True, apply=True
        ),
    )

    assert calls == ["compile", "persist", "apply"]
    assert report["receipt"] == receipt
    assert report.items() >= outcome.items()
    mutation = report["mutation"]
    assert isinstance(mutation, dict)
    assert mutation["decision"]["verdict"] == outcome["verdict"]


def test_landed_root_form_projects_the_lane_linked_at_that_root(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _stub_retirement(
        monkeypatch,
        worktrees=[_worktree()],
        lanes={SOURCE: _lane()},
        current_branch=SOURCE,
    )

    root_form = retire_linked_work_lane(
        root=tmp_path, mode="landed", request=LinkedRetirementRequest()
    )
    branch_form = retire_linked_work_lane(
        root=tmp_path,
        mode="landed",
        request=LinkedRetirementRequest(branch=SOURCE, expect_head=SOURCE_HEAD),
    )

    assert root_form["branch"] == SOURCE
    assert root_form["required_gaps"] == branch_form["required_gaps"] == []
    assert root_form["next_action"] == branch_form["next_action"]
    assert "--branch work/source" in str(root_form["next_action"])


def test_landed_root_form_at_a_root_without_a_lane_still_requires_a_branch(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _stub_retirement(monkeypatch, worktrees=[], lanes={})

    report = retire_linked_work_lane(
        root=tmp_path,
        mode="landed",
        request=LinkedRetirementRequest(expect_head=SOURCE_HEAD, authorize=True, apply=True),
    )

    assert "retire_branch_required" in report["required_gaps"]
    assert report["branch"] == ""
