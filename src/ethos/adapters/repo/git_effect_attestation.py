"""Issue and validate typed evidence for exact Git ref effects."""

from collections.abc import Mapping
from datetime import UTC
from datetime import datetime
from typing import TYPE_CHECKING

from ethos.adapters.repo.attestation_set import read_attestation_set
from ethos.adapters.repo.attestation_set import record_attestations
from ethos.adapters.repo.commit.rebuild.side_store import attached_originals
from ethos.adapters.repo.git import current_tracked_head
from ethos.adapters.repo.git_effect_observation import resolve_git_effect_repository
from ethos.adapters.repo.git_object import resolve_revisions
from ethos.contracts.plan import GitEffect
from ethos.contracts.plan import TransitionPlan
from ethos.contracts.plan import git_effect_from_plan
from ethos.contracts.semantic import Attestation
from ethos.contracts.semantic import canonical_json_digest
from ethos.contracts.semantic import canonical_utc_time
from ethos.contracts.value import mutable_json

if TYPE_CHECKING:
    from pathlib import Path


Evidence = tuple[str, str, dict[str, object], dict[str, object]]
_CONTENT_MISMATCH = "git_effect_attestation_content_mismatch"
_IDENTITY_COLLISION = "git_effect_identity_collision"
_STALE = "git_effect_attestation_stale"


def _statement(attestation: Attestation) -> dict[str, object]:
    projected = mutable_json(attestation.payload.body)
    if not isinstance(projected, dict):
        message = "git_effect_attestation_statement_invalid"
        raise TypeError(message)
    return {str(name): value for name, value in projected.items()}


def _object_mapping(value: object) -> dict[str, object]:
    return {str(name): item for name, item in value.items()} if isinstance(value, Mapping) else {}


def issue(
    effect: GitEffect,
    *,
    plan: TransitionPlan,
    issuer: str,
    evidence: Evidence,
) -> Attestation:
    """Issue one effect-time Attestation from pre/post observations."""
    repository, state, before, after = evidence
    try:
        issued = datetime.fromisoformat(str(after["observed_at"]))
        observed_at = {
            "before": canonical_utc_time(datetime.fromisoformat(str(before["observed_at"]))),
            "after": canonical_utc_time(issued),
        }
    except ValueError:
        raise ValueError(_CONTENT_MISMATCH) from None
    input_observation = {name: before[name] for name in ("head", "tree", "refs", "assertions")}
    output_observation = {name: after[name] for name in ("head", "tree", "refs")}
    result = {
        "state": state,
        "executed": state == "applied",
        "exit_code": 0 if state == "applied" else None,
        "refs": output_observation["refs"],
    }
    effect_digest = effect.digest()
    subject = f"git-effect:{effect_digest}"
    inputs = {
        "commitment": plan.inputs.commitment,
        "facts": plan.inputs.facts,
        "prior_attestations": plan.inputs.prior_attestations,
        "plan": plan.digest,
        "policy": plan.inputs.policy,
        "effect": effect_digest,
    }
    return Attestation.issue(
        {
            "schema_version": 2,
            "predicate": "effect:git-ref-update",
            "verifier": issuer,
            "subject": subject,
            "issued_at": issued,
            "valid_from": issued,
            "valid_until": None,
            "verdict": "pass",
            "payload": {
                "kind": "effect:git-ref-update",
                "body": {
                    "claim": {"operation": "git.ref.compare-and-swap", "effect": subject},
                    "repository": repository,
                    "command": ("git", "update-ref", "--stdin", "-z"),
                    "program_sha256": effect_digest,
                    "plan": plan.model_dump(mode="json"),
                    "effect": effect.model_dump(mode="json"),
                    "input": input_observation,
                    "result": result,
                    "output": output_observation,
                    "inputs": inputs,
                    "input_digest": canonical_json_digest(
                        {"input": input_observation, "inputs": inputs}
                    ),
                    "output_digest": canonical_json_digest(
                        {"result": result, "output": output_observation}
                    ),
                    "observed_at": {
                        "before": observed_at["before"],
                        "after": observed_at["after"],
                    },
                    "freshness": {
                        "mode": "semantic_scope",
                        "repository": repository,
                        **output_observation,
                    },
                },
            },
            "relations": (),
            "advisories": (),
            "evidence_refs": (),
            "commitment_digest": plan.inputs.commitment,
            "facts_digest": plan.inputs.facts,
            "plan_digest": plan.digest,
            "policy_digest": plan.inputs.policy,
            "effect_digest": effect_digest,
            "mints_authority": False,
        }
    )


def _effect_repository(
    root: Path,
    effect: GitEffect,
    before: dict[str, object],
    plan: TransitionPlan,
    *,
    environment: Mapping[str, str] | None,
    recorded: bool,
) -> str:
    """Resolve an effect's repository, reading a recorded effect among the originals it may need.

    An effect recorded before a rebuild names commits that this repository may have collected, so a
    recorded effect reads with every rebuild's originals attached from its first attempt.
    """
    attached = attached_originals(root) if recorded and environment is None else None
    return resolve_git_effect_repository(
        root,
        effect,
        before,
        environment=environment if attached is None else attached,
        allow_absent_prestate=plan.policy.get("repository_prestate") == "absent",
        plan=plan,
        current_scope=not recorded,
        historical_identity=recorded,
    )


def validate_git_effect_attestation(
    root: Path,
    effect: GitEffect,
    attestation: Attestation,
    *,
    issuer: str,
    plan: TransitionPlan,
    environment: Mapping[str, str] | None = None,
    current_postconditions: bool = True,
) -> None:
    """Validate immutable typed evidence, validity, and current postconditions."""
    if git_effect_from_plan(plan) != effect:
        raise ValueError(_CONTENT_MISMATCH)
    statement = _statement(attestation)
    subject = f"git-effect:{effect.digest()}"
    if (
        attestation.predicate != "effect:git-ref-update"
        or attestation.subject != subject
        or attestation.plan_digest != plan.digest
        or attestation.effect_digest != effect.digest()
    ):
        raise ValueError(_IDENTITY_COLLISION)
    binding_mismatch = next(
        (
            name
            for name, expected in (
                ("commitment_digest", plan.inputs.commitment),
                ("facts_digest", plan.inputs.facts),
                ("policy_digest", plan.inputs.policy),
            )
            if getattr(attestation, name) != expected
        ),
        "",
    )
    if binding_mismatch:
        message = f"git_effect_attestation_binding_mismatch:{binding_mismatch}"
        raise ValueError(message)
    if attestation.verdict != "pass":
        message = f"git_effect_attestation_verdict_{attestation.verdict}"
        raise ValueError(message)
    before = _object_mapping(statement.get("input"))
    process = _object_mapping(statement.get("result"))
    after = _object_mapping(statement.get("output"))
    observed_at = _object_mapping(statement.get("observed_at"))
    state = str(process.get("state") or "")
    try:
        datetime.fromisoformat(str(observed_at["after"]))
    except KeyError, ValueError:
        raise ValueError(_CONTENT_MISMATCH) from None
    now = datetime.now(UTC)
    if (attestation.valid_from and now < attestation.valid_from) or (
        attestation.valid_until and now > attestation.valid_until
    ):
        raise ValueError(_STALE)
    repository = (
        str(plan.facts.get("repository") or "")
        if state == "recovered" and "repository_identity_transitions" not in plan.policy
        else _effect_repository(
            root, effect, before, plan, environment=environment, recorded=not current_postconditions
        )
    )
    evidence = (
        repository,
        state,
        before | {"observed_at": observed_at.get("before")},
        after | {"observed_at": observed_at.get("after")},
    )
    expected = issue(effect, plan=plan, issuer=issuer, evidence=evidence)
    if (
        state not in {"applied", "recovered"}
        or attestation.canonical_json() != expected.canonical_json()
    ):
        raise ValueError(_CONTENT_MISMATCH)
    if current_postconditions and not _matches(
        root,
        effect,
        evidence,
        observed_at,
        _object_mapping(statement.get("freshness")),
        environment=environment,
    ):
        raise ValueError(_CONTENT_MISMATCH)


def declares_transition(attestation: Attestation, transition: str) -> bool:
    """Select relevant historical effects; only full validation can accept them."""
    plan = attestation.payload.body.get("plan")
    policy = plan.get("policy") if isinstance(plan, Mapping) else None
    return isinstance(policy, Mapping) and policy.get("transition") == transition


def plan_from_attestation(attestation: Attestation) -> TransitionPlan:
    """Return the exact TransitionPlan carried by one Git effect Attestation."""
    statement = _statement(attestation)
    try:
        plan = TransitionPlan.model_validate(statement["plan"])
        git_effect_from_plan(plan)
    except (KeyError, TypeError, ValueError) as error:
        message = "git_effect_attestation_plan_invalid"
        raise ValueError(message) from error
    return plan


def _matching_plan_attestations(
    root: Path,
    plan_digest: str,
    *,
    attestations: tuple[Attestation, ...] | None = None,
) -> tuple[Attestation, ...]:
    if attestations is None:
        try:
            _root_identity, attestations = read_attestation_set(root)
        except ValueError as error:
            message = "git_effect_attestation_invalid"
            raise ValueError(message) from error
    matches = tuple(
        attestation
        for attestation in attestations
        if attestation.predicate == "effect:git-ref-update"
        and attestation.plan_digest == plan_digest
        and not compensated(root, attestation, attestations)
    )
    if len(matches) > 1:
        message = "git_effect_attestation_collision"
        raise ValueError(message)
    return matches


def compensated(
    root: Path, attestation: Attestation, attestations: tuple[Attestation, ...]
) -> bool:
    """Recognize a later attested reversal; both immutable records remain members.

    A reversal sets every ref of the effect back to the value the effect expected, under any
    assertions: the exact inverse and a Work Lane retirement both close a lane start.
    """
    try:
        updates = git_effect_from_plan(plan_from_attestation(attestation)).updates
        completed = _observed_time(attestation, "after")
    except TypeError, ValueError:
        return False
    restored = {ref: update.expected for ref, update in updates.items()}
    for candidate in attestations:
        if candidate.predicate != "effect:git-ref-update" or not _restores(candidate, restored):
            continue
        try:
            if _observed_time(candidate, "before") < completed:
                continue
            plan = plan_from_attestation(candidate)
            validate_git_effect_attestation(
                root,
                git_effect_from_plan(plan),
                candidate,
                issuer=candidate.verifier,
                plan=plan,
                current_postconditions=False,
            )
        except TypeError, ValueError:
            continue
        return True
    return False


def _restores(candidate: Attestation, restored: Mapping[str, str]) -> bool:
    """Preselect a carried effect that sets each ref back; only validation accepts it."""
    plan = _object_mapping(candidate.payload.body.get("plan"))
    updates = _object_mapping(_object_mapping(plan.get("effect")).get("updates"))
    return all(
        _object_mapping(updates.get(ref)).get("desired") == value for ref, value in restored.items()
    )


def _observed_time(attestation: Attestation, phase: str) -> datetime:
    observed = _object_mapping(_statement(attestation).get("observed_at"))
    return datetime.fromisoformat(str(observed.get(phase)))


def validated_plan_attestation(
    root: Path,
    plan_digest: str,
    *,
    issuer: str,
    environment: Mapping[str, str] | None = None,
    attestations: tuple[Attestation, ...] | None = None,
) -> tuple[TransitionPlan, Attestation] | None:
    """Return the sole validated plan and its exact Git-effect Attestation."""
    matches = _matching_plan_attestations(
        root,
        plan_digest,
        attestations=attestations,
    )
    if not matches:
        return None
    attestation = matches[0]
    if attestation.verifier != issuer:
        raise ValueError(_CONTENT_MISMATCH)
    plan = plan_from_attestation(attestation)
    validate_git_effect_attestation(
        root,
        git_effect_from_plan(plan),
        attestation,
        issuer=issuer,
        plan=plan,
        environment=environment,
        current_postconditions=False,
    )
    return plan, attestation


def _selects(
    attestation: Attestation,
    operation: str,
    desired: str,
    ref_name: str,
    assertions: Mapping[str, str] | None,
) -> bool:
    """Preselect an attestation that declares this exact effect; only validation accepts it."""
    if attestation.predicate != "effect:git-ref-update":
        return False
    carried = attestation.payload.body.get("plan")
    policy = carried.get("policy") if isinstance(carried, Mapping) else None
    effect_value = carried.get("effect") if isinstance(carried, Mapping) else None
    if not (
        isinstance(policy, Mapping)
        and (policy.get("transition") or policy.get("operation")) == operation
        and isinstance(effect_value, Mapping)
        and isinstance(updates := effect_value.get("updates"), Mapping)
    ):
        return False
    selected = (updates.get(ref_name),) if ref_name else updates.values()
    return any(
        isinstance(update, Mapping) and update.get("desired") == desired for update in selected
    ) and (assertions is None or effect_value.get("assertions") == assertions)


def declares_effect(root: Path, *, operation: str, desired: str, ref_name: str = "") -> bool:
    """Whether an attestation declares this exact effect, verified or not; unreadable refuses."""
    try:
        _identity, attestations = read_attestation_set(root)
    except ValueError:
        return True
    return any(
        _selects(attestation, operation, desired, ref_name, None) for attestation in attestations
    )


def recover_plan(
    root: Path,
    *,
    operation: str,
    desired: str,
    ref_name: str = "",
    assertions: Mapping[str, str] | None = None,
    current_postconditions: bool = True,
) -> TransitionPlan | None:
    """Return one exact completed effect; historical evidence never grants authority."""
    try:
        _identity, attestations = read_attestation_set(root)
    except ValueError as error:
        message = "git_effect_recovery_unproven"
        raise ValueError(message) from error
    matches: list[TransitionPlan] = []
    for attestation in attestations:
        if not _selects(attestation, operation, desired, ref_name, assertions):
            continue
        try:
            plan = plan_from_attestation(attestation)
            effect = git_effect_from_plan(plan)
            validate_git_effect_attestation(
                root,
                effect,
                attestation,
                issuer=attestation.verifier,
                plan=plan,
                current_postconditions=current_postconditions,
            )
        except ValueError:
            continue
        matches.append(plan)
    if len(matches) > 1:
        message = "git_effect_recovery_ambiguous"
        raise ValueError(message)
    return matches[0] if matches else None


def records(
    root: Path,
    plan: TransitionPlan,
    record: Attestation | None = None,
    *,
    environment: Mapping[str, str] | None = None,
) -> tuple[Attestation, ...]:
    """Read or atomically persist the sole uncompensated Attestation for one exact plan."""
    effect = git_effect_from_plan(plan)
    if record is None:
        existing = _matching_plan_attestations(root, plan.digest)
        if not existing:
            return ()
        if git_effect_from_plan(plan_from_attestation(existing[0])) != effect:
            message = "git_effect_attestation_collision"
            raise ValueError(message)
        return existing
    plan_from_attestation(record)
    validate_git_effect_attestation(
        root, effect, record, issuer=record.verifier, plan=plan, environment=environment
    )
    existing = _matching_plan_attestations(root, plan.digest)
    if existing:
        if existing[0].canonical_json() != record.canonical_json():
            message = "git_effect_attestation_collision"
            raise ValueError(message)
        return existing
    try:
        record_attestations(root, (record,))
    except ValueError as error:
        if str(error).startswith("attestation_set_identity_collision:"):
            message = "git_effect_attestation_collision"
            raise ValueError(message) from error
        raise
    return _matching_plan_attestations(root, plan.digest)


def _matches(
    root: Path,
    effect: GitEffect,
    evidence: Evidence,
    observed_at: dict[str, object],
    freshness: dict[str, object],
    *,
    environment: Mapping[str, str] | None = None,
) -> bool:
    repository, state, before, after = evidence
    expected_before = {ref: update.expected for ref, update in effect.updates.items()}
    desired = {ref: update.desired for ref, update in effect.updates.items()}
    if state == "recovered":
        expected_before = desired
    before_time = observed_at.get("before")
    after_time = observed_at.get("after")
    try:
        if not (
            isinstance(before_time, str)
            and isinstance(after_time, str)
            and datetime.fromisoformat(before_time) <= datetime.fromisoformat(after_time)
        ):
            return False
    except ValueError:
        return False
    current_head = current_tracked_head(root)
    tree_refs = tuple(
        f"{head}^{{tree}}"
        for head in (before.get("head") or "", after.get("head") or "", current_head)
    )
    try:
        selected = resolve_revisions(root, (*effect.updates, *tree_refs), environment=environment)
    except ValueError:
        return False
    current_refs = {
        name: selected[name] or "0" * len(update.desired) for name, update in effect.updates.items()
    }
    return bool(
        current_refs == desired
        and before.get("refs") == expected_before
        and before.get("assertions") == effect.assertions
        and before.get("tree") == selected[tree_refs[0]]
        and after.get("refs") == desired
        and after.get("tree") == selected[tree_refs[1]]
        and (
            current_head == after.get("head")
            or (
                state == "applied"
                and before.get("head") == current_head
                and selected[tree_refs[2]] == before.get("tree")
            )
        )
        and freshness
        == {
            "mode": "semantic_scope",
            "repository": repository,
            "head": after.get("head"),
            "tree": after.get("tree"),
            "refs": desired,
        }
    )
