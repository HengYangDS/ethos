"""Compile current facts into exact CAS authority without reusable permissions."""

from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest

import ethos.adapters.repo.git_effect_admission as admission
from ethos.adapters.repo.git_effect_observation import compile_observed_git_effect
from ethos.adapters.repo.status.bindings import lease_generation_facts
from ethos.contracts.plan import GitEffect
from ethos.contracts.plan import GitRefUpdate
from tests.support.git_effect import binding_payload
from tests.support.git_effect import fixture
from tests.support.git_effect import plan
from tests.support.governed_repository import git
from tests.support.governed_repository import init_git_repo
from tests.support.governed_repository import write_test_profile
from tests.support.semantic import commitment_fixture

if TYPE_CHECKING:
    from pathlib import Path

    from ethos.contracts.proof.plan import AcceptancePurpose


ZERO = "0" * 40
ACTOR = "agent:test:case:owner"


@pytest.mark.parametrize("purpose", ["repository", "local-source"])
def test_observed_effect_compiler_promotes_semantic_policy_to_exact_cas_authority(
    tmp_path: Path, purpose: AcceptancePurpose
) -> None:
    root = init_git_repo(tmp_path / "repo")
    write_test_profile(root)
    git(root, "add", ".ethos/profile.toml")
    git(root, "commit", "-m", "declare repository identity")
    head = git(root, "rev-parse", "HEAD")
    effect = GitEffect(updates={"refs/heads/dev": GitRefUpdate(expected=head, desired=head)})
    authority = commitment_fixture(id=f"repository:{root.name}", acceptance=("acceptance:fixture",))
    policy = {
        "operation": "candidate.integrate" if purpose == "local-source" else "lane.refresh",
        "execution_branch": "work/example",
        **({"acceptance_purpose": purpose} if purpose == "local-source" else {}),
    }

    carried = compile_observed_git_effect(root, authority, effect, head=head, policy=policy)

    assert carried.policy == {
        "operation": "git.ref.compare-and-swap",
        "transition": policy["operation"],
        "effect_digest": effect.digest(),
        "execution_branch": "work/example",
        **({"acceptance_purpose": purpose} if purpose == "local-source" else {}),
    }
    assert "acceptance_purpose" not in carried.facts["values"]
    admission.require_effect_permission(effect, carried)


def _generation(branch: str, *, generation: int = 4) -> dict[str, object]:
    return {
        "lane_ref": branch,
        "generation": generation,
        "holder_ref": ACTOR,
        "expires_at": "2030-01-01T00:00:00+00:00",
    }


def test_lease_generation_uses_the_canonical_four_field_vocabulary() -> None:
    observed = _generation("work/example") | {"lease_state": "valid"}

    assert admission.lease_generation(observed) == _generation("work/example")


def test_only_a_state_that_names_no_lease_carries_no_generation() -> None:
    """A projection's unobserved states bind nothing; any other state keeps its guard."""
    observed = _generation("work/example")

    for state in ("", "unknown", "missing"):
        assert lease_generation_facts(observed, state) == {}
    assert lease_generation_facts(observed, "resuming") == {
        "lease_generation": observed,
        "lease_generation_state": "resuming",
    }


def test_a_generation_state_the_admission_does_not_admit_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A state outside valid and expired blocks the effect instead of losing its compare."""
    root = init_git_repo(tmp_path / "repo")
    old = git(root, "rev-parse", "HEAD")
    new = git(root, "commit-tree", "HEAD^{tree}", "-p", old, "-m", "target")
    branch = "work/example"
    current = _generation(branch) | {"lease_state": "resuming"}
    effect = GitEffect(updates={f"refs/heads/{branch}": GitRefUpdate(expected=old, desired=new)})
    # The facts come from the emitter, so its omission rule is what this refusal covers.
    carried = plan(
        root,
        effect,
        values=lease_generation_facts(current, "resuming"),
        policy={"operation": "openspec.change.start", "execution_branch": branch},
    )
    monkeypatch.setattr(admission, "leases_by_branch", lambda *_args, **_kwargs: {branch: current})

    with pytest.raises(ValueError, match="git_effect_lease_state_invalid"):
        admission.require_lease_generation(root, carried)


def test_raw_semantic_operation_never_authorizes_an_effect(tmp_path: Path) -> None:
    root = init_git_repo(tmp_path / "repo")
    old = git(root, "rev-parse", "HEAD")
    new = git(root, "commit-tree", "HEAD^{tree}", "-p", old, "-m", "target")
    branch = "work/example"
    generation = _generation(branch)
    effect = GitEffect(updates={f"refs/heads/{branch}": GitRefUpdate(expected=old, desired=new)})
    carried = plan(
        root,
        effect,
        values={"lease_generation": generation},
        policy={"operation": "openspec.change.start"},
    )

    with pytest.raises(ValueError, match="git_effect_permission_denied"):
        admission.require_effect_permission(effect, carried)


def test_recovery_accepts_the_same_minimal_lease_generation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = init_git_repo(tmp_path / "repo")
    old = git(root, "rev-parse", "HEAD")
    new = git(root, "commit-tree", "HEAD^{tree}", "-p", old, "-m", "target")
    branch = "work/example"
    registered = {"lane_ref": branch, "lease_state": "valid", "holder_binding": binding_payload()}
    current = _generation(branch) | registered
    generation = admission.lease_generation(current)
    effect = GitEffect(updates={f"refs/heads/{branch}": GitRefUpdate(expected=old, desired=new)})
    carried = plan(
        root,
        effect,
        values={"lease_generation": generation},
        policy={"operation": "openspec.change.start", "execution_branch": branch},
    )
    monkeypatch.setenv("ETHOS_ACTOR", ACTOR)
    monkeypatch.setattr(admission, "leases_by_branch", lambda *_args, **_kwargs: {branch: current})
    monkeypatch.setattr(
        admission,
        "run_git",
        lambda *_args, **_kwargs: type("Result", (), {"stdout": f"{branch}\n"})(),
    )

    admission.require_lease_generation(root, carried)


@pytest.mark.parametrize("identity_changed", [False, True])
def test_effect_identity_is_resolved_before_expensive_proof(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, identity_changed: bool
) -> None:
    """Reject known identity conflicts early while still requiring proof for valid state."""
    case = fixture(tmp_path)
    if identity_changed:
        write_test_profile(case.repo, profile_id="different")
        git(case.repo, "add", ".ethos/profile.toml")
        tree = git(case.repo, "write-tree")
        changed = git(case.repo, "commit-tree", tree, "-p", case.old, "-m", "change identity")
        case.effect = GitEffect(
            updates={"refs/heads/dev": GitRefUpdate(expected=case.old, desired=changed)}
        )
    carried = plan(case.repo, case.effect)
    resolve = Mock(wraps=admission.resolve_git_effect_repository)
    proof = Mock(side_effect=ValueError("proof_required"))
    monkeypatch.setattr(admission, "resolve_git_effect_repository", resolve)
    monkeypatch.setattr(admission, "require_effect_proof", proof)

    reason = "git_effect_repository_identity_mismatch" if identity_changed else "proof_required"
    with pytest.raises(ValueError, match=reason):
        admission.admit_git_effect_state(
            case.repo, carried, case.effect, environment=None, detached_branch=""
        )

    assert resolve.call_count == 1
    assert proof.call_count == (0 if identity_changed else 1)
    assert git(case.repo, "rev-parse", "dev") == case.old


@pytest.mark.parametrize("drift", ["refs", "assertions", "head", "tree"])
def test_plan_prestate_rejects_each_observed_authority_drift(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, drift: str
) -> None:
    root = init_git_repo(tmp_path / "repo")
    head = git(root, "rev-parse", "HEAD")
    effect = GitEffect(
        updates={"refs/heads/dev": GitRefUpdate(expected=head, desired=head)},
        assertions={"refs/heads/source": head},
    )
    carried = plan(root, effect)
    monkeypatch.setattr(admission, "require_lease_generation", lambda *_args, **_kwargs: None)
    if drift == "refs":
        effect = GitEffect(
            updates={"refs/heads/dev": GitRefUpdate(expected=ZERO, desired=head)},
            assertions=effect.assertions,
        )
    elif drift == "assertions":
        effect = GitEffect(updates=effect.updates, assertions={})
    elif drift == "head":
        monkeypatch.setattr(admission, "current_tracked_head", lambda _root: ZERO)
    else:
        monkeypatch.setattr(admission, "current_tree", lambda *_args: "0" * 40)

    expected = (
        "git_effect_plan_prestate_mismatch"
        if drift in {"refs", "assertions"}
        else "git_effect_plan_prestate_stale"
    )
    with pytest.raises(ValueError, match=expected):
        admission.require_plan_prestate(root, carried, effect)


@pytest.mark.parametrize(
    ("operation", "attached", "detached", "error"),
    [
        ("lane.start", "work/existing", "", "git_effect_lease_branch_mismatch"),
        ("lane.refresh", "work/other", "", "git_effect_lease_branch_mismatch"),
        ("lane.refresh", "", "work/example", ""),
    ],
)
def test_lease_generation_binds_actor_branch_and_detached_execution(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    operation: str,
    attached: str,
    detached: str,
    error: str,
) -> None:
    root = init_git_repo(tmp_path / "repo")
    head = git(root, "rev-parse", "HEAD")
    branch = "work/example"
    generation = _generation(branch)
    observed = generation | {
        "lane_ref": branch,
        "lease_state": "valid",
        "holder_binding": binding_payload(),
    }
    effect = GitEffect(updates={"refs/heads/dev": GitRefUpdate(expected=head, desired=head)})
    carried = plan(
        root,
        effect,
        values={"lease_generation": generation},
        policy={"operation": operation, "holder_ref": ACTOR, "execution_branch": branch},
    )
    monkeypatch.setenv("ETHOS_ACTOR", ACTOR)
    monkeypatch.setattr(admission, "leases_by_branch", lambda *_args, **_kwargs: {branch: observed})
    monkeypatch.setattr(admission, "lease_generation", lambda _lease: generation)
    monkeypatch.setattr(
        admission,
        "run_git",
        lambda *_args, **_kwargs: type("Result", (), {"stdout": attached + "\n"})(),
    )
    if error:
        with pytest.raises(ValueError, match=error):
            admission.require_lease_generation(root, carried, detached_branch=detached)
    else:
        admission.require_lease_generation(root, carried, detached_branch=detached)


@pytest.mark.parametrize(
    "policy",
    [
        {"operation": "lane.refresh", "execution_branch": "work/example"},
        {
            "operation": "lane.retire",
            "retirement_kind": "linked-lane",
            "retirement_mode": "superseded",
            "execution_branch": "work/example",
        },
        {
            "operation": "lane.retire",
            "retirement_kind": "absorbed-ref",
            "retirement_mode": "landed",
            "execution_branch": "work/example",
        },
    ],
)
def test_expired_lease_generation_rejects_operations_without_retirement_evidence(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, policy: dict[str, object]
) -> None:
    root = init_git_repo(tmp_path / "repo")
    head = git(root, "rev-parse", "HEAD")
    branch = "work/example"
    generation = _generation(branch)
    observed = generation | {"lease_state": "expired"}
    effect = GitEffect(updates={f"refs/heads/{branch}": GitRefUpdate(expected=head, desired=ZERO)})
    carried = plan(
        root,
        effect,
        values={"lease_generation": generation, "lease_generation_state": "expired"},
        policy={**policy, "actor": ACTOR},
    )
    monkeypatch.setattr(admission, "leases_by_branch", lambda *_args, **_kwargs: {branch: observed})
    monkeypatch.setattr(admission, "lease_generation", lambda _lease: generation)

    with pytest.raises(ValueError, match="git_effect_expired_lease_not_admitted"):
        admission.require_lease_generation(root, carried)


@pytest.mark.parametrize(
    "fault", ["", "update", "foreign-ref", "multiple-refs", "zero-preimage", "actor", "no-actor"]
)
@pytest.mark.parametrize("mode", ["abandon", "landed", "superseded"])
def test_expired_retirement_admits_only_exact_owned_ref_deletion(
    tmp_path, monkeypatch, fault, mode
):
    root = init_git_repo(tmp_path / "repo")
    head = git(root, "rev-parse", "HEAD")
    branch = "work/example"
    generation = _generation(branch)
    update = GitRefUpdate(
        expected=ZERO if fault == "zero-preimage" else head,
        desired=head if fault == "update" else ZERO,
    )
    updates = {f"refs/heads/{'work/other' if fault == 'foreign-ref' else branch}": update}
    if fault == "multiple-refs":
        updates["refs/heads/work/other"] = update
    carried = plan(
        root,
        GitEffect(updates=updates),
        values={
            "lease_generation": generation,
            "lease_generation_state": "expired",
            **(
                {"retained_history": {"ref": "refs/heads/work/retained", "head": head}}
                if mode == "superseded"
                else {}
            ),
        },
        policy={
            "operation": "lane.retire",
            "retirement_kind": "linked-lane",
            "retirement_mode": mode,
            "execution_branch": "dev",
            "actor": ACTOR,
        },
    )
    monkeypatch.setenv(
        "ETHOS_ACTOR",
        "" if fault == "no-actor" else "agent:test:case:other" if fault == "actor" else ACTOR,
    )
    monkeypatch.setattr(
        admission,
        "leases_by_branch",
        lambda _root: {
            branch: generation | {"lease_state": "expired", "holder_binding": binding_payload()}
        },
    )
    if fault:
        with pytest.raises(ValueError, match="git_effect_expired_lease_not_admitted"):
            admission.require_lease_generation(root, carried)
    else:
        admission.require_lease_generation(root, carried)


def test_expired_retirement_refuses_a_caller_the_store_does_not_record_as_holder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The stored holder decides, not an actor the caller wrote into its own plan."""
    root = init_git_repo(tmp_path / "repo")
    head = git(root, "rev-parse", "HEAD")
    branch = "work/example"
    generation = _generation(branch)
    carried = plan(
        root,
        GitEffect(updates={f"refs/heads/{branch}": GitRefUpdate(expected=head, desired=ZERO)}),
        values={"lease_generation": generation, "lease_generation_state": "expired"},
        policy={
            "operation": "lane.retire",
            "retirement_kind": "linked-lane",
            "retirement_mode": "landed",
            "execution_branch": "dev",
            "actor": "agent:test:case:other",
        },
    )
    monkeypatch.setenv("ETHOS_ACTOR", "agent:test:case:other")
    monkeypatch.setattr(
        admission,
        "leases_by_branch",
        lambda _root: {
            branch: generation | {"lease_state": "expired", "holder_binding": binding_payload()}
        },
    )

    with pytest.raises(ValueError, match="lease_holder_mismatch:work/example"):
        admission.require_lease_generation(root, carried)
