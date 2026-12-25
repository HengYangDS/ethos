"""Retire only absorbed refs with fresh exact authority and observed hook effects."""

import sqlite3
import subprocess
from typing import TYPE_CHECKING
from typing import cast

import pytest

import ethos.adapters.mutation.lane_retirement.absorbed as absorbed_retirement
import ethos.adapters.mutation.lane_retirement.absorbed_lease as absorbed_lease
from ethos.adapters.admission.ref_intent import claim_ref_intent
from ethos.adapters.admission.ref_intent import write_ref_intent
from ethos.adapters.repo.git import GitExecutionError
from ethos.adapters.repo.git import current_tracked_head
from ethos.adapters.repo.git_effect_observation import compile_observed_git_effect
from ethos.adapters.store.state.lease.lifecycle.transitions import CommitUncertainError
from ethos.adapters.store.state.lease.lifecycle.transitions import acquire_lease
from ethos.adapters.store.state.lease.projection import observe_lease
from ethos.adapters.store.state.schema import state_database
from ethos.contracts.plan import GitRefUpdate
from ethos.contracts.semantic import Attestation
from ethos.contracts.value import mutable_json
from tests.support.ethos_cli_runner import run_ethos
from tests.support.ethos_cli_runner import run_ethos_blocked
from tests.support.governed_repository import adopt_and_commit
from tests.support.governed_repository import exact_lease
from tests.support.governed_repository import git
from tests.support.governed_repository import init_git_repo
from tests.support.runtime_scenarios import install_fixture_hook_runtime

if TYPE_CHECKING:
    from pathlib import Path


def _absorbed_ref(tmp_path: Path) -> tuple[Path, str, str]:
    repo = init_git_repo(tmp_path / "repo")
    adopt_and_commit(repo)
    source = git(repo, "rev-parse", "HEAD")
    git(repo, "branch", "work/absorbed", source)
    marker = repo / "accepted.txt"
    marker.write_text("accepted\n", encoding="utf-8")
    git(repo, "add", marker.name)
    git(repo, "commit", "-m", "advance accepted truth")
    return repo, source, git(repo, "rev-parse", "HEAD")


def _retire(
    repo: Path,
    *,
    branch: str,
    source: str,
    accepted: str,
    apply: bool = True,
    blocked: bool = False,
) -> dict[str, object]:
    command = run_ethos_blocked if blocked else run_ethos
    arguments = (
        "lane",
        "retire",
        "absorbed-ref",
        "--branch",
        branch,
        "--expect-head",
        source,
        "--accepted-head",
        accepted,
        "--root",
        repo.as_posix(),
        *(("--authorize", "--confirm-irreversible", "--apply") if apply else ()),
        "--json",
    )
    return command(*arguments, cwd=repo)


def _raw_delete(repo: Path, branch: str, source: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ("git", "update-ref", "-d", f"refs/heads/{branch}", source),
        cwd=repo,
        check=False,
        capture_output=True,
        text=True,
    )


@pytest.mark.parametrize(
    ("installed", "packed"),
    [(False, False), (True, False), (True, True)],
    ids=["direct", "hooked", "hooked-packed"],
)
def test_absorbed_ref_retires_exact_unbound_unleased_ancestor(
    tmp_path: Path, *, installed: bool, packed: bool
) -> None:
    repo, source, accepted = _absorbed_ref(tmp_path)
    if packed:
        git(repo, "pack-refs", "--all")
    protected_before = {
        branch: git(repo, "rev-parse", branch)
        for branch in ("dev", "main", "candidate/dev")
        if git(repo, "branch", "--list", branch)
    }
    if installed:
        install_fixture_hook_runtime(repo)
    planned = _retire(repo, branch="work/absorbed", source=source, accepted=accepted, apply=False)
    assert (planned["verdict"], planned["state"], planned["required_gaps"]) == (
        "pass",
        "ready_to_retire_absorbed_ref",
        [],
    )
    transition = planned["data"]["transition"]
    assert transition["state"] == "git_effect_admitted"
    assert transition["effect"]["updates"] == {
        "refs/heads/work/absorbed": {"expected": source, "desired": "0" * len(source)}
    }
    assert transition["plan_digest"]
    applied = _retire(repo, branch="work/absorbed", source=source, accepted=accepted)
    assert (applied["verdict"], applied["state"], applied["required_gaps"]) == (
        "pass",
        "retired_absorbed_ref",
        [],
    )
    assert applied["data"]["retired"] == {
        "branch": "work/absorbed",
        "head": source,
        "accepted_head": accepted,
        "ref_state": "absent",
        "worktree_binding": "absent",
        "lease_state": "missing",
    }
    assert git(repo, "branch", "--list", "work/absorbed") == ""
    assert observe_lease(state_database(repo), "work/absorbed").state == "missing"
    attestation = Attestation.model_validate(applied["data"]["transition"]["attestation"])
    attested = mutable_json(attestation.payload.body["plan"])
    assert (attested["digest"], attested["effect"]) == (
        transition["plan_digest"],
        transition["effect"],
    )
    assert attested["policy"]["operation"] == "git.ref.compare-and-swap"
    assert attested["policy"]["transition"] == "lane.retire"
    assert attested["policy"]["retirement_kind"] == "absorbed-ref"
    assert {
        branch: git(repo, "rev-parse", branch) for branch in protected_before
    } == protected_before


@pytest.mark.parametrize("valid_plan", [False, True])
def test_absorbed_ref_recovery_requires_exact_committed_plan(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, valid_plan: bool
) -> None:
    repo, source, accepted = _absorbed_ref(tmp_path)
    branch = "work/absorbed"
    effect = absorbed_retirement.GitEffect(
        updates={f"refs/heads/{branch}": GitRefUpdate(expected=source, desired="0" * len(source))},
        assertions={"refs/heads/dev": accepted},
    )
    plan = compile_observed_git_effect(
        repo,
        None,
        effect,
        head=current_tracked_head(repo),
        prior_attestations={},
        policy={
            "operation": "lane.retire",
            "retirement_kind": "absorbed-ref",
            "branch": branch,
            "accepted_branch": "dev",
            "accepted_head": accepted,
            "holder_ref": "",
            "repository_prestate": "absent",
        },
        values={
            "absorbed_ref": branch,
            "absorbed_head": source,
            "accepted_head": accepted,
            "lease_state": "missing",
        },
    )
    options = {
        "root": repo,
        "ref_name": f"refs/heads/{branch}",
        "update": effect.updates[f"refs/heads/{branch}"],
        "operation": "lane.retire",
        "plan_digest": plan.digest if valid_plan else "0" * 64,
    }
    write_ref_intent(**options)
    claim_ref_intent(**options, phase="prepared")
    git(repo, "update-ref", "-d", f"refs/heads/{branch}", source)
    claim_ref_intent(**options, phase="committed")
    monkeypatch.setenv("ETHOS_ACTOR", "agent:test:retirement:recovery")
    result = _retire(repo, branch=branch, source=source, accepted=accepted, blocked=not valid_plan)
    if valid_plan:
        assert (result["verdict"], result["state"], result["required_gaps"]) == (
            "pass",
            "retired_absorbed_ref",
            [],
        )
        assert result["data"]["retired"]["ref_state"] == "absent"
    else:
        assert result["required_gaps"] == ["git_effect_recovery_unproven"]
    assert git(repo, "branch", "--list", branch) == ""


def test_absorbed_ref_deletion_without_exact_retirement_intent_is_blocked(
    tmp_path: Path,
) -> None:
    repo = init_git_repo(tmp_path / "repo")
    source = git(repo, "rev-parse", "HEAD")
    adopt_and_commit(repo)
    git(repo, "branch", "work/unintended", source)
    install_fixture_hook_runtime(repo)

    deleted = _raw_delete(repo, "work/unintended", source)

    assert deleted.returncode != 0
    assert git(repo, "rev-parse", "work/unintended") == source


def test_accepted_branch_deletion_without_old_value_keeps_its_rules(
    tmp_path: Path,
) -> None:
    """A zero-to-zero deletion of the accepted branch is refused as a protected move."""
    repo, _source, accepted = _absorbed_ref(tmp_path)
    install_fixture_hook_runtime(repo)

    deleted = subprocess.run(
        ("git", "update-ref", "-d", "refs/heads/dev"),
        cwd=repo,
        check=False,
        capture_output=True,
        text=True,
    )

    assert deleted.returncode != 0
    assert "ref_move_policy_unavailable" not in deleted.stderr, deleted.stderr
    assert git(repo, "rev-parse", "dev") == accepted


@pytest.mark.parametrize("prefix", ["work", "codex", "topic", "proposal"])
def test_installed_hook_retires_two_refs_under_exact_accepted_policy(
    tmp_path: Path, prefix: str
) -> None:
    repo = init_git_repo(tmp_path / "repo")
    source = git(repo, "rev-parse", "HEAD")
    adopt_and_commit(repo)
    accepted_policy = """[branch_roles]
release_mirror = "accepted_ff"
"""
    workspace = repo / ".ethos/workspace.toml"
    workspace.write_text(accepted_policy, encoding="utf-8")
    git(repo, "add", workspace.relative_to(repo).as_posix())
    git(repo, "commit", "-m", "adopt accepted branch-role policy")
    accepted = git(repo, "rev-parse", "HEAD")
    branches = (f"{prefix}/absorbed-one", f"{prefix}/absorbed-two")
    for branch in branches:
        git(repo, "branch", branch, source)
    install_fixture_hook_runtime(repo)

    raw = _raw_delete(repo, branches[0], source)
    assert raw.returncode != 0

    for branch in branches:
        applied = _retire(repo, branch=branch, source=source, accepted=accepted)
        assert (applied["verdict"], applied["state"]) == (
            "pass",
            "retired_absorbed_ref",
        )

    assert git(repo, "branch", "--list", f"{prefix}/*") == ""


def test_current_topic_ref_requires_exact_retirement_intent(tmp_path: Path) -> None:
    """Current policy does not make a raw topic deletion an admitted retirement."""
    repo, source, accepted = _absorbed_ref(tmp_path)
    branch = "topic/absorbed"
    git(repo, "branch", branch, source)
    install_fixture_hook_runtime(repo)

    assert _raw_delete(repo, branch, source).returncode != 0
    assert git(repo, "rev-parse", branch) == source
    assert _retire(repo, branch=branch, source=source, accepted=accepted)["verdict"] == "pass"


@pytest.mark.parametrize("apply", [False, True])
def test_absorbed_ref_requires_the_accepted_root_before_effect(
    tmp_path: Path, *, apply: bool
) -> None:
    repo = init_git_repo(tmp_path / "repo")
    source = git(repo, "rev-parse", "HEAD")
    adopt_and_commit(repo)
    accepted = git(repo, "rev-parse", "HEAD")
    git(repo, "branch", "work/absorbed", source)
    install_fixture_hook_runtime(repo)
    operator = tmp_path / "operator"
    git(repo, "worktree", "add", "-b", "work/operator", operator.as_posix(), "dev")
    git(operator, "commit", "--allow-empty", "-m", "advance the operator lane")
    before = git(repo, "for-each-ref", "--format=%(refname) %(objectname)", "refs/heads")

    payload = _retire(
        operator,
        branch="work/absorbed",
        source=source,
        accepted=accepted,
        apply=apply,
        blocked=apply,
    )

    assert payload["verdict"] == "block"
    assert payload["required_gaps"] == ["absorbed_ref_requires_accepted_root"]
    action = payload["next_action"]
    assert isinstance(action, str)
    assert "--apply" not in action
    assert payload["user_decision_required"] is False
    assert git(repo, "for-each-ref", "--format=%(refname) %(objectname)", "refs/heads") == before
    assert observe_lease(state_database(repo), "work/absorbed").state == "missing"


@pytest.mark.parametrize("boundary", ["admission", "effect"])
def test_absorbed_ref_preserves_native_failure_and_nonmutating_continuation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, boundary: str
) -> None:
    repo, source, accepted = _absorbed_ref(tmp_path)
    failure = GitExecutionError(
        "git_effect_cas_rejected",
        reason="native_exit_nonzero",
        command=("git", "update-ref", "--stdin", "-z"),
        cwd=repo.as_posix(),
        observation={
            "returncode": 128,
            "stderr": '{"required_gaps":["ref_move_policy_unavailable"]}\n',
            "outcome": "unchanged",
        },
    )

    def reject(*_args: object, **_kwargs: object) -> None:
        raise failure

    monkeypatch.setattr(
        absorbed_retirement,
        "admit_git_effect" if boundary == "admission" else "execute_git_effect",
        reject,
    )
    payload = _retire(repo, branch="work/absorbed", source=source, accepted=accepted, blocked=True)

    assert payload["required_gaps"] == [failure.code]
    data = payload["data"]
    assert isinstance(data, dict)
    assert data["failure"] == failure.evidence()
    action = payload["next_action"]
    assert isinstance(action, str)
    assert "--apply" not in action
    assert payload["user_decision_required"] is False
    assert git(repo, "rev-parse", "work/absorbed") == source


@pytest.mark.parametrize("branch", ["dev", "main", "candidate/dev"])
def test_absorbed_ref_never_retires_repository_roots(tmp_path: Path, branch: str) -> None:
    repo, _source, accepted = _absorbed_ref(tmp_path)
    if branch != "dev":
        git(repo, "branch", branch, accepted)

    blocked = _retire(repo, branch=branch, source=accepted, accepted=accepted, blocked=True)

    assert "absorbed_ref_role_invalid" in blocked["required_gaps"]
    assert git(repo, "rev-parse", branch) == accepted


def test_absorbed_ref_fails_closed_when_ref_is_not_an_accepted_ancestor(
    tmp_path: Path,
) -> None:
    repo, source, accepted = _absorbed_ref(tmp_path)
    git(repo, "branch", "-f", "work/absorbed", accepted)
    changed = git(repo, "rev-parse", "work/absorbed")

    payload = _retire(repo, branch="work/absorbed", source=changed, accepted=source, blocked=True)

    assert "accepted_head_mismatch" in payload["required_gaps"]
    assert git(repo, "rev-parse", "work/absorbed") == changed


@pytest.mark.parametrize("boundary", ["worktree", "conservation", "root"])
def test_absorbed_ref_reobserves_before_delete(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, boundary: str
) -> None:
    repo, source, accepted = _absorbed_ref(tmp_path)
    original = absorbed_retirement.workspace_status
    calls = 0

    def workspace_drifted(root: Path) -> dict[str, object]:
        nonlocal calls
        calls += 1
        status = original(root)
        if calls == 2:
            if boundary == "root":
                status["role"] = "work_lane"
            else:
                worktrees = cast("list[dict[str, object]]", status["worktrees"])
                status["worktrees"] = [
                    *worktrees,
                    {"branch": "work/absorbed", "path": "/appeared"},
                ]
        return status

    if boundary in {"worktree", "root"}:
        monkeypatch.setattr(absorbed_retirement, "workspace_status", workspace_drifted)
    else:
        contribution = absorbed_retirement.accepted_contribution

        def conservation_unknown(root: Path, old: str, new: str) -> dict[str, object]:
            nonlocal calls
            calls += 1
            return contribution(root, old, new) if calls == 1 else {"verdict": "unknown"}

        monkeypatch.setattr(absorbed_retirement, "accepted_contribution", conservation_unknown)
    payload = _retire(repo, branch="work/absorbed", source=source, accepted=accepted, blocked=True)

    expected_verdict = "unknown" if boundary == "conservation" else "block"
    gap = {
        "worktree": "absorbed_ref_worktree_appeared",
        "conservation": "absorbed_ref_conservation_unknown",
        "root": "absorbed_ref_requires_accepted_root",
    }[boundary]
    assert payload["verdict"] == expected_verdict
    assert payload["required_gaps"] == [gap]
    data = payload["data"]
    assert isinstance(data, dict)
    assert data["mutation"]["decision"]["verdict"] == expected_verdict
    assert data["mutation"]["decision"]["required_gaps"] == [gap]
    assert payload["user_decision_required"] is False
    action = payload["next_action"]
    assert isinstance(action, str)
    assert "--apply" not in action
    assert git(repo, "rev-parse", "work/absorbed") == source


def test_absorbed_ref_retires_an_expired_lease_row(tmp_path: Path) -> None:
    """An expired Lease row on the absorbed ref is revoked after the deletion."""
    repo, source, accepted = _absorbed_ref(tmp_path)
    acquire_lease(
        state_database(repo),
        lease=exact_lease(
            branch="work/absorbed", holder_ref="agent:test:case:holder", ttl_seconds=-60
        ),
    )
    planned = _retire(repo, branch="work/absorbed", source=source, accepted=accepted, apply=False)
    assert (planned["verdict"], planned["state"], planned["required_gaps"]) == (
        "pass",
        "ready_to_retire_absorbed_ref",
        [],
    )
    applied = _retire(repo, branch="work/absorbed", source=source, accepted=accepted)
    assert (applied["verdict"], applied["state"], applied["required_gaps"]) == (
        "pass",
        "retired_absorbed_ref",
        [],
    )
    assert applied["data"]["retired"]["lease_state"] == "missing"
    assert observe_lease(state_database(repo), "work/absorbed").state == "missing"
    assert git(repo, "branch", "--list", "work/absorbed") == ""


def test_absorbed_ref_refuses_a_valid_lease_row(tmp_path: Path) -> None:
    repo, source, accepted = _absorbed_ref(tmp_path)
    acquire_lease(
        state_database(repo),
        lease=exact_lease(branch="work/absorbed", holder_ref="agent:test:case:holder"),
    )
    held = _retire(repo, branch="work/absorbed", source=source, accepted=accepted, apply=False)
    assert held["required_gaps"] == ["absorbed_ref_lease_valid"]
    assert git(repo, "rev-parse", "work/absorbed") == source


def test_absorbed_ref_blocks_when_the_expired_row_drifts_before_the_effect(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo, source, accepted = _absorbed_ref(tmp_path)
    acquire_lease(
        state_database(repo),
        lease=exact_lease(
            branch="work/absorbed", holder_ref="agent:test:case:holder", ttl_seconds=-60
        ),
    )
    original = absorbed_lease.leases_by_branch
    calls = 0

    def renewed(root: Path) -> dict[str, dict[str, object]]:
        nonlocal calls
        calls += 1
        if calls == 1:
            return original(root)
        return {}

    monkeypatch.setattr(absorbed_lease, "leases_by_branch", renewed)
    payload = _retire(
        repo,
        branch="work/absorbed",
        source=source,
        accepted=accepted,
        apply=True,
        blocked=True,
    )
    assert payload["verdict"] == "block"
    assert payload["required_gaps"] == ["absorbed_ref_lease_drift"]
    assert git(repo, "rev-parse", "work/absorbed") == source


def test_absorbed_ref_names_the_cause_when_the_expired_row_survives_the_deletion(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A revocation the store refuses leaves the row and the report says why."""
    repo, source, accepted = _absorbed_ref(tmp_path)
    acquire_lease(
        state_database(repo),
        lease=exact_lease(
            branch="work/absorbed", holder_ref="agent:test:case:holder", ttl_seconds=-60
        ),
    )

    def stale(*_args, **_kwargs):
        raise ValueError("lease_generation_stale:work/absorbed")

    monkeypatch.setattr(absorbed_lease, "revoke_lease", stale)
    payload = _retire(
        repo, branch="work/absorbed", source=source, accepted=accepted, apply=True, blocked=True
    )
    assert (payload["verdict"], payload["required_gaps"]) == (
        "block",
        ["absorbed_ref_lease_revoke_failed", "lease_generation_stale:work/absorbed"],
    )
    assert git(repo, "branch", "--list", "work/absorbed") == ""
    assert observe_lease(state_database(repo), "work/absorbed").state == "expired"


def test_absorbed_ref_reads_unknown_when_the_revocation_commit_cannot_be_confirmed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A revocation whose commit may have landed is neither a refusal nor a retirement."""
    repo, source, accepted = _absorbed_ref(tmp_path)
    acquire_lease(
        state_database(repo),
        lease=exact_lease(
            branch="work/absorbed", holder_ref="agent:test:case:holder", ttl_seconds=-60
        ),
    )

    def uncertain(*_args, **_kwargs):
        raise CommitUncertainError("work/absorbed", sqlite3.OperationalError("disk I/O error"))

    monkeypatch.setattr(absorbed_lease, "revoke_lease", uncertain)
    payload = _retire(
        repo, branch="work/absorbed", source=source, accepted=accepted, apply=True, blocked=True
    )
    assert (payload["verdict"], payload["required_gaps"]) == (
        "unknown",
        ["absorbed_ref_lease_revoke_failed", "lease_commit_uncertain:work/absorbed"],
    )
    assert git(repo, "branch", "--list", "work/absorbed") == ""
