"""Observe exact Git ref effects and compile their transient plans."""

from collections import Counter
from collections.abc import Mapping
from datetime import UTC
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING

from ethos.adapters.actor import process_actor
from ethos.adapters.mutation.proof_artifacts import artifact_checks
from ethos.adapters.mutation.proof_validation import plan_from_statement
from ethos.adapters.mutation.proof_validation import proof_statement_gaps
from ethos.adapters.repo.git import current_branch
from ethos.adapters.repo.git import current_tracked_head
from ethos.adapters.repo.git import current_tree
from ethos.adapters.repo.git import git_common_dir
from ethos.adapters.repo.git import is_ancestor
from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.git_object import resolve_revisions
from ethos.adapters.repo.profile import accepted_line
from ethos.adapters.repo.profile import historical_identity_refusal
from ethos.adapters.repo.profile import historical_repository_identity
from ethos.adapters.repo.profile import object_identities
from ethos.adapters.repo.profile import predates_adoption
from ethos.adapters.repo.profile import repository_identities
from ethos.adapters.repo.profile import repository_identity
from ethos.adapters.repo.status.bindings import lease_generation
from ethos.adapters.repo.status.bindings import leases_by_branch
from ethos.adapters.store.state.schema import local_state_root
from ethos.contracts.admission import RepositoryIdentityTransition
from ethos.contracts.plan import compile_git_effect_plan
from ethos.contracts.semantic import Attestation
from ethos.contracts.semantic import Facts
from ethos.contracts.semantic import canonical_utc_time
from ethos.contracts.value import mutable_json
from ethos.normalization.coercion import string_mapping

if TYPE_CHECKING:
    import os

    from ethos.contracts.plan import GitEffect
    from ethos.contracts.plan import GitRefUpdate
    from ethos.contracts.plan import TransitionPlan
    from ethos.contracts.semantic import Commitment
    from ethos.contracts.value import JsonObject

_MISMATCH = "git_effect_repository_identity_mismatch"
_ZERO_OIDS = {"0" * 40, "0" * 64, ""}


def observe_git_effect(
    root: Path,
    effect: GitEffect,
    *,
    environment: Mapping[str, str] | None = None,
) -> dict[str, object]:
    """Capture the exact Git facts before or after one effect."""
    head = current_tracked_head(root)
    selected = resolve_revisions(
        root, (f"{head}^{{tree}}", *effect.updates, *effect.assertions), environment=environment
    )
    return {
        "observed_at": canonical_utc_time(datetime.now(UTC)),
        "head": head,
        "tree": selected[f"{head}^{{tree}}"],
        "refs": {
            name: selected[name] or "0" * len(update.expected)
            for name, update in effect.updates.items()
        },
        "assertions": {name: selected[name] for name in effect.assertions},
    }


def _produced(effect: GitEffect) -> set[str]:
    """Revisions that an effect's updates move a ref onto.

    A ref that an effect creates at the commit the same effect deletes is a rename: it produces
    no revision, and that commit stays a pre-state. Each creation needs a deletion of its own:
    a commit with more creations than deletions is produced.
    """
    updates = list(effect.updates.values())
    created = Counter(update.desired for update in updates if update.expected in _ZERO_OIDS)
    deleted = Counter(update.expected for update in updates if update.desired in _ZERO_OIDS)
    moved = {update.desired for update in updates if update.expected not in _ZERO_OIDS}
    return moved | {revision for revision, count in created.items() if count > deleted[revision]}


def _lent_prestates(
    root: Path,
    candidates: set[str],
    head: str,
    updates: Mapping[str, GitRefUpdate],
    produced: set[str],
    *,
    environment: Mapping[str, str] | None,
) -> tuple[str, set[str]]:
    """Return the accepted head and the pre-adoption pre-states on the accepted line.

    The line is read at its head before the effect and, when the effect itself fast-forwards
    the line's ref, also at the head that it produces there: a pre-state that the advanced
    head descends from joins the line in the same transaction, as it would in a second one.
    A head that replaces the line and does not continue it lends nothing.
    """
    line, accepted = accepted_line(root, head, environment=environment)
    heads, update = {accepted}, updates.get(line)
    if (
        update
        and update.desired in produced
        and is_ancestor(root, accepted, update.desired, environment=environment)
    ):
        heads.add(update.desired)
    return accepted, {
        revision
        for revision in candidates
        if any(
            predates_adoption(root, revision, accepted_head=line_head, environment=environment)
            for line_head in heads
        )
    }


def _effect_identities(
    root: Path,
    revisions: set[str],
    produced: set[str],
    expected: set[str],
    before: Mapping[str, object],
    *,
    updates: Mapping[str, GitRefUpdate],
    environment: Mapping[str, str] | None,
    allow_absent_prestate: bool,
    recorded: bool,
) -> dict[str, str]:
    """Read every revision's identity, lending the accepted one to a pre-adoption pre-state.

    The extra questions are asked only after a historical read refuses, so an effect whose
    identities all resolve keeps its read budget. Such a pre-state has no identity of its own
    and leaves the read. For a current effect the accepted line's head joins the read and lends
    its identity, so the effect still has to agree with the accepted identity. A recorded
    effect is read by its own revisions and its recorded head lends the identity: today's
    accepted head may carry a later one. A lent pre-state stays in the answer, so that an
    identity transition still counts its edge. A revision that the effect produces is never
    lent an identity, nor is the head of the checkout that issues the effect; an anchor that
    cannot lend, and every other failure, keeps the refusal.
    """

    def read(selected: set[str]) -> dict[str, str]:
        return repository_identities(
            root,
            tuple(selected),
            environment=environment,
            historical=frozenset(selected - produced),
            optional=frozenset(expected) if allow_absent_prestate else frozenset(),
        )

    try:
        return read(revisions)
    except ValueError as error:
        if str(error) != historical_identity_refusal():
            raise
        accepted, lent = _lent_prestates(
            root,
            expected - produced - _ZERO_OIDS - {str(before["head"])},
            str(before["head"]),
            updates,
            produced,
            environment=environment,
        )
        if not lent:
            raise
        anchor = str(before["head"]) if recorded else accepted
        identities = read(revisions - lent if recorded else (revisions - lent) | {accepted})
        if anchor not in identities:
            raise
        return identities | dict.fromkeys(lent, identities[anchor])


def _retained(
    root: Path,
    effect: GitEffect,
    head: str,
    expected: set[str],
    environment: Mapping[str, str] | None,
) -> set[str]:
    """Return each asserted revision, but the checkout's own, that holds a deleted one."""
    return {
        revision
        for revision in effect.assertions.values()
        if revision != head
        and any(
            run_git(
                root, "merge-base", "--is-ancestor", old, revision, check=False, env=environment
            ).returncode
            == 0
            for old in expected
        )
    }


def resolve_git_effect_repository(
    root: Path,
    effect: GitEffect,
    before: dict[str, object],
    *,
    environment: Mapping[str, str] | None = None,
    allow_absent_prestate: bool = False,
    plan: TransitionPlan | None = None,
    current_scope: bool = True,
    historical_identity: bool = False,
) -> str:
    """Resolve one identity across an effect; only produced revisions meet today's schema."""
    if historical_identity and plan is None:
        message = "git_effect_historical_identity_plan_required"
        raise ValueError(message)
    if plan is not None:
        special = _special_identity(
            root, effect, before, plan, environment=environment, recorded=historical_identity
        )
        if special is not None:
            return special
    revisions = {
        str(before["head"]),
        *(update.expected for update in effect.updates.values()),
        *(update.desired for update in effect.updates.values()),
        *effect.assertions.values(),
    } - _ZERO_OIDS
    expected = {update.expected for update in effect.updates.values()}
    deletion = allow_absent_prestate and all(
        update.desired in _ZERO_OIDS for update in effect.updates.values()
    )
    if deletion:
        expected |= _retained(root, effect, str(before["head"]), expected, environment)
    produced = set() if historical_identity else revisions & _produced(effect)
    identities = _effect_identities(
        root,
        revisions,
        produced,
        expected,
        before,
        updates=effect.updates,
        environment=environment,
        allow_absent_prestate=allow_absent_prestate,
        recorded=historical_identity,
    )
    if plan is not None and "repository_identity_transitions" in plan.policy:
        return _transition_identity(
            root, effect, plan, identities, current_scope=current_scope, environment=environment
        )
    if deletion:
        for revision in _inherited_identities(root, identities, expected, environment=environment):
            del identities[revision]
    if len(set(identities.values())) != 1:
        raise ValueError(_MISMATCH)
    return next(iter(identities.values()))


def _special_identity(
    root: Path,
    effect: GitEffect,
    before: Mapping[str, object],
    plan: TransitionPlan,
    *,
    environment: Mapping[str, str] | None,
    recorded: bool,
) -> str | None:
    """The identity of an effect whose own policy names it, or None for the general rule.

    A rebuild moves refs of every age, whose own profiles may no longer be read or may name an
    earlier identity; its record names each value, so the resulting head speaks for all. A re-tag
    keeps its tag objects' historical identity and is asked from the current head.
    """
    if str(plan.policy.get("subject") or "").startswith("rebuild:"):
        reader = historical_repository_identity if recorded else repository_identity
        head = effect.updates[str(plan.policy["accepted_ref"])].desired
        return reader(root, tree_ref=head, environment=environment)
    if str(plan.policy.get("transition") or "") == "release.retag":
        return _retag_identity(root, effect, before, environment=environment, recorded=recorded)
    return None


def _retag_identity(
    root: Path,
    effect: GitEffect,
    before: Mapping[str, object],
    *,
    environment: Mapping[str, str] | None,
    recorded: bool,
) -> str:
    """A re-tag's tag objects carry one historical identity; its asking head the current one."""
    tags = {rev for update in effect.updates.values() for rev in (update.expected, update.desired)}
    head = str(before["head"])
    read = object_identities(root, tuple(tags - _ZERO_OIDS), head=head, environment=environment)
    try:
        identity = repository_identity(root, tree_ref=head, environment=environment)
    except ValueError:
        if not recorded:
            raise
        # A recorded head may carry a profile today's reader no longer applies.
        identity = historical_repository_identity(root, tree_ref=head, environment=environment)
    if len(set(read.values())) != 1 or (
        not recorded and identity != repository_identity(root, environment=environment)
    ):
        raise ValueError(_MISMATCH)
    return identity


def _inherited_identities(
    root: Path,
    identities: Mapping[str, str],
    expected: set[str],
    *,
    environment: Mapping[str, str] | None,
) -> set[str]:
    """Return deleted heads whose identity their common ancestor with every kept ref carried."""
    kept = [revision for revision in identities if revision not in expected]
    if len({identities[revision] for revision in kept}) != 1:
        return set()
    inherited: set[str] = set()
    for revision, identity in identities.items():
        if revision not in expected or identity == identities[kept[0]]:
            continue
        bases = [
            run_git(root, "merge-base", revision, other, check=False, env=environment)
            for other in kept
        ]
        try:
            if all(
                base.returncode == 0
                and historical_repository_identity(
                    root, tree_ref=base.stdout.strip(), environment=environment
                )
                == identity
                for base in bases
            ):
                inherited.add(revision)
        except ValueError:
            continue
    return inherited


def compile_observed_git_effect(
    root: Path,
    commitment: Commitment | None,
    effect: GitEffect,
    *,
    head: str,
    policy: JsonObject,
    prior_attestations: JsonObject | None = None,
    values: Mapping[str, object] | None = None,
    environment: Mapping[str, str] | None = None,
    identity_transition: bool = False,
) -> TransitionPlan:
    """Compile one Git effect directly from fresh repository observations."""
    extra = dict(values or {})
    semantic_operation = str(policy.get("transition") or policy["operation"])
    effect_policy = {
        **policy,
        "operation": "git.ref.compare-and-swap",
        "transition": semantic_operation,
        "effect_digest": effect.digest(),
    }
    if identity_transition:
        _require_identity_operation(semantic_operation)
        relations, coordination = _observe_identity_transition(
            root, effect, prior_attestations or {}, environment=environment
        )
        extra["lease_generation"] = coordination
        effect_policy.update(
            repository_identity_transitions=relations,
            actor=process_actor(),
            execution_branch=current_branch(root),
        )
    # A closeout acts from the accepted pre-state it advances; only produced revisions are strict.
    prestate = {update.expected for update in effect.updates.values()} - {
        update.desired for update in effect.updates.values()
    }
    reader = historical_repository_identity if head in prestate else repository_identity
    return compile_git_effect_plan(
        commitment,
        Facts(
            repository=reader(root, tree_ref=head, environment=environment),
            head=head,
            tree=current_tree(root, head, environment=environment),
            observed_at=datetime.now(UTC),
            values={
                **extra,
                "refs": {ref: update.expected for ref, update in effect.updates.items()},
                "assertions": effect.assertions,
            },
            source_refs=(
                "git:HEAD",
                "git:HEAD^{tree}",
                *(f"git:{ref}" for ref in sorted((*effect.updates, *effect.assertions))),
                *(("lease:current-generation",) if "lease_generation" in extra else ()),
            ),
        ),
        prior_attestations=prior_attestations or {},
        policy=effect_policy,
        effect=effect,
    )


def _observe_identity_transition(
    root: Path,
    effect: GitEffect,
    prior_attestations: JsonObject,
    *,
    environment: Mapping[str, str] | None,
) -> tuple[list[dict[str, object]], dict[str, object]]:
    """Compile exact identity edges without inventing a second effect or authority store."""
    proof = Attestation.model_validate(mutable_json(prior_attestations.get("proof")))
    proof_plan = plan_from_statement(proof, root)
    generation = string_mapping(
        string_mapping(proof_plan.facts.get("values")).get("lease_generation")
    )
    actor = process_actor()
    owned = {
        branch: lease
        for branch, lease in leases_by_branch(root).items()
        if actor and lease.get("lease_state") == "valid" and lease.get("holder_ref") == actor
    }
    branch = current_branch(root)
    if branch not in owned:
        branch = str(generation.get("lane_ref") or "")
    if branch not in owned and len(owned) == 1:
        branch = next(iter(owned))
    if branch not in owned:
        message = "repository_identity_transition_live_authority_required"
        raise ValueError(message)
    lease = owned[branch]
    common, stat = _identity_database(root, environment)
    revisions = {
        revision
        for update in effect.updates.values()
        for revision in (update.expected, update.desired)
    } - _ZERO_OIDS
    identities = repository_identities(root, tuple(revisions), environment=environment)
    relations = [
        RepositoryIdentityTransition(
            target_ref=ref,
            expected_head=update.expected,
            expected_tree=current_tree(root, update.expected, environment=environment),
            desired_head=update.desired,
            desired_tree=current_tree(root, update.desired, environment=environment),
            old_identity=identities[update.expected],
            new_identity=identities[update.desired],
            common_directory=common.as_posix(),
            common_device=stat.st_dev,
            common_inode=stat.st_ino,
        ).model_dump(mode="json")
        for ref, update in _identity_transition_updates(effect, identities).items()
    ]
    return relations, lease_generation(lease)


def _require_identity_operation(operation: str) -> None:
    """Identity migration refines integration, never arbitrary ref mutation authority."""
    if operation not in {"candidate.integrate", "candidate.accept", "release.promote"}:
        message = "repository_identity_transition_operation_unsupported"
        raise ValueError(message)


def _identity_transition_updates(
    effect: GitEffect, identities: Mapping[str, str]
) -> dict[str, GitRefUpdate]:
    """Separate actual branch identity edges from same-identity and newly created refs."""
    updates = {
        ref: update
        for ref, update in effect.updates.items()
        if update.expected in identities
        and update.desired in identities
        and identities[update.expected] != identities[update.desired]
    }
    if not updates or any(not ref.startswith("refs/heads/") for ref in updates):
        message = "repository_identity_transition_scope_mismatch"
        raise ValueError(message)
    return updates


def _transition_identity(
    root: Path,
    effect: GitEffect,
    plan: TransitionPlan,
    identities: dict[str, str],
    *,
    current_scope: bool,
    environment: Mapping[str, str] | None,
) -> str:
    """Validate one typed relation set at both effect admission and result verification."""
    _require_identity_operation(str(plan.policy.get("transition") or ""))
    raw = plan.policy["repository_identity_transitions"]
    if not isinstance(raw, list | tuple) or not raw:
        message = "repository_identity_transition_invalid"
        raise ValueError(message)
    transitions = tuple(
        RepositoryIdentityTransition.model_validate(mutable_json(item)) for item in raw
    )
    changed = _identity_transition_updates(effect, identities)
    if len(transitions) != len(changed) or {item.target_ref for item in transitions} != set(
        changed
    ):
        message = "repository_identity_transition_scope_mismatch"
        raise ValueError(message)
    common, stat = _identity_database(root, environment)
    old: dict[str, str] = {}
    for item in transitions:
        update = effect.updates[item.target_ref]
        if (
            (item.expected_head, item.desired_head) != (update.expected, update.desired)
            or item.expected_tree != current_tree(root, update.expected, environment=environment)
            or item.desired_tree != current_tree(root, update.desired, environment=environment)
            or item.old_identity != identities.get(update.expected)
            or item.new_identity != identities.get(update.desired)
            or run_git(
                root,
                "merge-base",
                "--is-ancestor",
                update.expected,
                update.desired,
                check=False,
                env=environment,
            ).returncode
            or (
                current_scope
                and (item.common_directory, item.common_device, item.common_inode)
                != (common.as_posix(), stat.st_dev, stat.st_ino)
            )
        ):
            message = "repository_identity_transition_binding_mismatch"
            raise ValueError(message)
        old[item.expected_head] = item.old_identity
    destinations = {item.new_identity for item in transitions}
    if len(destinations) != 1 or any(
        identity not in destinations and old.get(revision) != identity
        for revision, identity in identities.items()
    ):
        raise ValueError(_MISMATCH)
    _require_transition_proof(root, plan, transitions)
    return destinations.pop()


def _identity_database(
    root: Path, environment: Mapping[str, str] | None
) -> tuple[Path, os.stat_result]:
    """Fence the actual Git process to the request's common object database."""
    common = Path(git_common_dir(root)).resolve()
    if environment is not None:
        actual = Path(
            run_git(
                root, "rev-parse", "--path-format=absolute", "--git-common-dir", env=environment
            ).stdout.strip()
        ).resolve()
        if actual != common:
            message = "repository_identity_transition_database_mismatch"
            raise ValueError(message)
    return common, common.stat()


def _require_transition_proof(
    root: Path, plan: TransitionPlan, transitions: tuple[RepositoryIdentityTransition, ...]
) -> None:
    """Validate carried immutable evidence without treating it as current authorization."""
    proof = Attestation.model_validate(mutable_json(plan.prior_attestations.get("proof")))
    proof_plan = plan_from_statement(proof, root)
    head = str(proof_plan.facts.get("head") or "")
    generation = string_mapping(plan.facts.get("values")).get("lease_generation")
    checks, gaps = artifact_checks(local_state_root(root), proof)
    if (
        not proof.commitment_digest
        or not isinstance(generation, Mapping)
        or not plan.authority.get("actor")
        or plan.authority["actor"] != generation.get("holder_ref")
        or any(item.desired_head != head for item in transitions)
        or any(item.new_identity != proof_plan.facts.get("repository") for item in transitions)
        or any(item.desired_tree != proof_plan.facts.get("tree") for item in transitions)
        or (
            plan.inputs.commitment is not None and plan.inputs.commitment != proof.commitment_digest
        )
        or checks is None
        or gaps
        or proof_statement_gaps(proof, checks, root)
    ):
        message = "repository_identity_transition_authority_mismatch"
        raise ValueError(message)
