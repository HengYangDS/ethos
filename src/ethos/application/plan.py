"""Compile repository intent into transport-independent planning results."""

from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from pathlib import Path
from typing import cast

from ethos.adapters.admission.current.resolution import resolve_current_resolution
from ethos.adapters.openspec.configuration import openspec_owned_skills
from ethos.adapters.openspec.selection import selected_change
from ethos.adapters.repo.coordination import collaboration_competition_projection
from ethos.adapters.repo.gate_policy import resolve_gate_policy
from ethos.adapters.repo.git import current_tree
from ethos.adapters.repo.git import ref_progress
from ethos.adapters.repo.profile import repository_identity
from ethos.adapters.repo.status.workspace import workspace_status_observation
from ethos.application.catalog import invoke
from ethos.application.land.closeout import closeout_command_from_status
from ethos.assistants.skills.portfolio import skill_portfolio_report
from ethos.contracts.gate_providers import provider_spellings
from ethos.contracts.operations.plan import PlanRequest
from ethos.contracts.paradigm.declaration import binding_path
from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.contracts.plan import compile_plan
from ethos.contracts.semantic import Facts
from ethos.contracts.skill.activation import compile_skill_activation
from ethos.normalization.coercion import object_sequence
from ethos.normalization.coercion import string_mapping
from ethos.normalization.coercion import string_sequence
from ethos.repository.policy.gates import ResolvedGatePolicy
from ethos.repository.policy.rules.compile import compile_rules
from ethos.repository.policy.rules.config import path_matches
from ethos.repository.profile import INVALID_PROFILE_ERROR
from ethos.result import EthosResult


def plan_repository(root: Path, *, changed: bool = False, change: str | None = None) -> EthosResult:
    """Compile deterministic TransitionPlan."""
    return invoke("plan", root, locals())


def compile_transition_plan(root: Path, request: PlanRequest) -> EthosResult:
    """Compile one validated `plan.compile` request; only `invoke` calls it."""
    changed, change = request.changed, request.change
    with selected_change(change):
        repo = root.resolve()
        status_payload, authority = workspace_status_observation(repo)
        closeout_action = closeout_command_from_status(repo, status_payload)
        if closeout_action:
            candidate = cast("dict[str, object]", status_payload.get("candidate") or {})
            return EthosResult(
                command="plan",
                verdict="pass",
                state="planned",
                summary={"changed": changed, "operation": "accepted_closeout"},
                next_action=closeout_action,
                data={
                    "authority": authority.projection() if authority is not None else {},
                    "accepted_head": str(status_payload.get("head") or ""),
                    "candidate_branch": str(candidate.get("branch") or ""),
                    "candidate_head": str(candidate.get("head") or ""),
                    "closeout_support": cast(
                        "dict[str, object]", status_payload.get("closeout_support") or {}
                    ),
                },
            )
        head = str(status_payload.get("head") or "")
        try:
            repository = repository_identity(repo)
        except ValueError as exc:
            gap = str(exc)
            if gap == INVALID_PROFILE_ERROR:
                raise
            return EthosResult(
                command="plan",
                verdict="block",
                state="gapped",
                required_gaps=(gap,),
                next_action=f"repair {binding_path('profile')}",
            )
        observed_paths = status_payload.get("changed_paths")
        authority_ready = status_payload.get("role") != "work_lane" or (
            authority is not None and authority.verdict == "pass"
        )
        if (
            changed
            and change is None
            and authority_ready
            and isinstance(observed_paths, list | tuple)
            and (not observed_paths)
        ):
            return EthosResult(
                command="plan",
                verdict="pass",
                state="no_changes",
                summary={
                    "changed": False,
                    "plan_node_count": 0,
                    "matched_rule_count": 0,
                    "required_gate_count": 0,
                    "required_skill_count": 0,
                },
                data={
                    "changed_paths": [],
                    "selected_carrier": "",
                    "path_attributions": [],
                    "scope_state": "empty",
                    "unmatched_paths": [],
                    "matched_rules": [],
                    "required_gates": [],
                },
            )
        generation = resolve_current_resolution(
            repo, status=status_payload, authority=authority, change=change, changed=changed
        )
        if generation.verdict != "pass" or generation.commitment is None:
            return EthosResult(
                command="plan",
                verdict=generation.verdict,
                state="gapped",
                required_gaps=generation.required_gaps,
                next_action=generation.next_action,
                user_decision_required=generation.user_decision_required,
            )
        commitment, generation_scope = (generation.commitment, generation.scope)
        paths = generation_scope.paths
        selection = matching_rule_gates(repo, paths)
        matched_rules = selection.matched_rules
        required_gates = selection.required_gates
        rule_validation_gaps = selection.compile_gaps
        profile_adapter = generation.openspec
        intent_context = cast("dict[str, object]", profile_adapter.get("intent_context") or {})
        tree = current_tree(repo, head)
        facts = Facts(
            repository=repository,
            head=head,
            tree=tree,
            observed_at=datetime.now(UTC),
            values={
                "branch": status_payload.get("branch", ""),
                "role": status_payload.get("role", ""),
                "dirty": status_payload.get("dirty", False),
                "changed_paths": paths,
                "intent_context": intent_context,
                "selected_carrier": generation_scope.selected_carrier,
                "path_attributions": generation_scope.attribution_projection(),
            },
            source_refs=("git:HEAD", "git:HEAD^{tree}", "ethos:status"),
        )
        adapter_gaps = tuple(string_sequence(profile_adapter.get("required_gaps")))
        profile_projection = {
            key: value for key, value in profile_adapter.items() if key != "commands"
        }
        gate_ids = tuple(str(gate.get("id") or "") for gate in required_gates)
        policy = _selection_gate_policy(repo, selection, gate_ids)
        archive_authority = generation_scope.archive_authority
        prior_attestations = {"openspec_archive": archive_authority} if archive_authority else {}
        foreign = cast("list[dict[str, object]]", status_payload.get("foreign_work_lanes") or [])
        candidate = cast("dict[str, object]", status_payload.get("candidate") or {})
        candidate_branch = str(
            candidate.get("branch") or load_repository_paradigm().branch.candidate
        )
        strategy = collaboration_competition_projection(
            foreign,
            candidate=ref_progress(repo, candidate_branch, observed_at=facts.observed_at)
            | {"behind_accepted": candidate.get("behind_accepted", 0)},
        )
        plan = compile_plan(
            commitment,
            facts,
            policy.nodes,
            policy=policy.projection,
            prior_attestations=prior_attestations,
            required_gaps=tuple(
                dict.fromkeys((*generation_scope.gaps, *rule_validation_gaps, *policy.gaps))
            ),
        )
        portfolio_providers = set(provider_spellings("provider.skill-portfolio"))
        portfolio = skill_portfolio_report(
            repo,
            required=any(
                portfolio_providers.intersection((*gate.providers, *gate.verification_providers))
                for gate in policy.gates
            ),
            openspec_skills=openspec_owned_skills(repo),
        )
        skill_activation = compile_skill_activation(
            cast("dict[str, object]", portfolio.get("registry") or {}),
            operation="plan",
            subjects=(commitment.id,),
            changed_paths=paths,
            observed_records=tuple(
                string_mapping(record) for record in object_sequence(portfolio.get("records"))
            ),
            registry_gaps=tuple(string_sequence(portfolio["registry_required_gaps"])),
        )
        required_gaps = tuple(
            dict.fromkeys(
                (
                    *plan.required_gaps,
                    *adapter_gaps,
                    *rule_validation_gaps,
                    *skill_activation.required_gaps,
                )
            )
        )
        ok = (
            plan.verdict == "pass"
            and (not adapter_gaps)
            and (not rule_validation_gaps)
            and (skill_activation.verdict == "pass")
        )
        authority_projection = authority.projection() if authority is not None else {}
        return EthosResult(
            command="plan",
            verdict="pass" if ok else "block" if required_gaps else "unknown",
            state="planned" if ok else "gapped",
            summary={
                "changed": changed,
                "plan_node_count": len(plan.nodes),
                "matched_rule_count": len(matched_rules),
                "required_gate_count": len(required_gates),
                "required_skill_count": len(skill_activation.skills),
            },
            required_gaps=required_gaps,
            next_action=closeout_action
            or (
                "ethos prove --json"
                if ok
                else f"repair {binding_path('rules')} and rerun ethos plan --json"
                if rule_validation_gaps
                else "repair the selected Skill packages and rerun ethos plan --json"
                if skill_activation.required_gaps
                else "repair or select the official OpenSpec Change"
            ),
            data={
                "authority": authority_projection,
                "changed_paths": list(paths),
                "selected_carrier": generation_scope.selected_carrier,
                "path_attributions": list(generation_scope.attribution_projection()),
                "scope_state": selection.scope_state,
                "unmatched_paths": selection.unmatched_paths,
                "matched_rules": matched_rules,
                "required_gates": required_gates,
                "rule_validation_gaps": rule_validation_gaps,
                "commitment": commitment.model_dump(mode="json"),
                "facts_digest": facts.digest(),
                "intent_context": intent_context,
                "transition_plan": plan.model_dump(mode="json"),
                "skill_activation": skill_activation.model_dump(mode="json"),
                "coordination_strategy": strategy,
                **({"profile_adapter": profile_projection} if profile_projection else {}),
            },
        )


@dataclass(frozen=True)
class RuleGateSelection:
    """Closed changed-scope gate selection with its reasons and scope state."""

    matched_rules: list[dict[str, object]]
    required_gates: list[dict[str, object]]
    compile_gaps: list[str]
    unmatched_paths: list[str]
    scope_state: str


def _selection_gate_policy(
    repo: Path, selection: RuleGateSelection, gate_ids: tuple[str, ...]
) -> ResolvedGatePolicy:
    if selection.scope_state.startswith("complete_"):
        return resolve_gate_policy(repo, full=True)
    return resolve_gate_policy(repo, gate_ids=gate_ids, selected_obligations=True)


def _compiled_rule_inputs(
    compiled: dict[str, object],
) -> tuple[list[dict[str, object]], dict[str, dict[str, object]], list[dict[str, object]]]:
    rules = [
        string_mapping(rule)
        for rule in object_sequence(compiled.get("rules"))
        if isinstance(rule, dict)
    ]
    gate_definitions = {
        gate_id: string_mapping(gate)
        for gate_id, gate in string_mapping(compiled.get("gate_definitions")).items()
        if isinstance(gate, dict)
    }
    full_gates = [
        string_mapping(gate)
        for gate in object_sequence(compiled.get("full_proof_gates"))
        if isinstance(gate, dict)
    ]
    return rules, gate_definitions, full_gates


def _add_reason(
    reasons: dict[str, list[dict[str, object]]], key: str, reason: dict[str, object]
) -> None:
    entries = reasons.setdefault(key, [])
    if reason not in entries:
        entries.append(reason)


def _match_changed_paths(
    rules: list[dict[str, object]], paths: tuple[str, ...]
) -> tuple[dict[str, list[str]], dict[str, list[dict[str, object]]], list[str]]:
    matched_paths_by_rule: dict[str, list[str]] = {}
    reasons: dict[str, list[dict[str, object]]] = {}
    unmatched: list[str] = []
    for path in paths:
        matched_any = False
        for rule in rules:
            rule_id = str(rule.get("id", ""))
            patterns = tuple(string_sequence(rule.get("path_globs")))
            if not path_matches(path, patterns):
                continue
            matched_any = True
            path_list = matched_paths_by_rule.setdefault(rule_id, [])
            if path not in path_list:
                path_list.append(path)
            _add_reason(reasons, rule_id, {"rule": rule_id, "kind": "path_match", "path": path})
        if not matched_any:
            unmatched.append(path)
    return matched_paths_by_rule, reasons, unmatched


def _close_consumers(
    rules: list[dict[str, object]], reasons: dict[str, list[dict[str, object]]]
) -> set[str]:
    selected = set(reasons)
    changed = True
    while changed:
        changed = False
        for rule in rules:
            rule_id = str(rule.get("id", ""))
            for target in string_sequence(rule.get("consumes_rules")):
                if target not in selected:
                    continue
                _add_reason(
                    reasons,
                    rule_id,
                    {"rule": rule_id, "kind": "consumer", "consumes": target},
                )
                if rule_id not in selected:
                    selected.add(rule_id)
                    changed = True
    return selected


def _resolve_required_gates(
    rules: list[dict[str, object]],
    selected: set[str],
    reasons: dict[str, list[dict[str, object]]],
    gate_definitions: dict[str, dict[str, object]],
    matched_paths_by_rule: dict[str, list[str]],
) -> tuple[list[dict[str, object]], list[dict[str, object]], list[str]]:
    matched_rules: list[dict[str, object]] = []
    required_by_id: dict[str, dict[str, object]] = {}
    required_order: list[str] = []
    required_reasons: dict[str, list[dict[str, object]]] = {}
    unresolved_gaps: list[str] = []
    for rule in rules:
        rule_id = str(rule.get("id", ""))
        if rule_id not in selected:
            continue
        rule_gates: list[dict[str, object]] = []
        for gate_name in string_sequence(rule.get("required_gates")):
            gate = gate_definitions.get(gate_name)
            if gate is None:
                unresolved_gaps.append(f"unknown_rule_gate:{rule_id}:{gate_name}")
                continue
            rule_gates.append(gate)
            if gate_name not in required_by_id:
                required_by_id[gate_name] = gate
                required_order.append(gate_name)
            for reason in reasons.get(rule_id, []):
                _add_reason(required_reasons, gate_name, reason)
        matched_rules.append(
            {
                "id": rule_id,
                "subject": str(rule.get("subject", "")),
                "matched_paths": matched_paths_by_rule.get(rule_id, []),
                "required_gates": rule_gates,
                "evidence_requirements": object_sequence(rule.get("evidence_requirements")),
            }
        )
    required_gates = [
        {**required_by_id[gate_id], "selection_reasons": required_reasons.get(gate_id, [])}
        for gate_id in required_order
    ]
    return matched_rules, required_gates, unresolved_gaps


def matching_rule_gates(root: Path, paths: tuple[str, ...]) -> RuleGateSelection:
    """Match paths against compiled rules and resolve their declared gates."""
    compiled = compile_rules(root)
    rules, gate_definitions, full_gates = _compiled_rule_inputs(compiled)
    matched_paths_by_rule, reasons, unmatched = _match_changed_paths(rules, paths)
    selected = _close_consumers(rules, reasons)
    matched_rules, required_gates, unresolved_gaps = _resolve_required_gates(
        rules, selected, reasons, gate_definitions, matched_paths_by_rule
    )
    compile_gaps = list(
        dict.fromkeys([*string_sequence(compiled.get("compile_gaps")), *unresolved_gaps])
    )
    unmatched_paths = list(dict.fromkeys(unmatched))
    if not paths:
        return RuleGateSelection([], [], compile_gaps, [], "empty")
    if compile_gaps:
        scope_state = "complete_rule_gaps"
    elif unmatched_paths:
        scope_state = "complete_unmatched_paths"
    else:
        scope_state = "narrowed"
    if scope_state.startswith("complete_"):
        # A gate a rule selected keeps its rule-derived reasons; only the gates no rule selected
        # report the fallback.
        selected_reasons = {str(gate["id"]): gate["selection_reasons"] for gate in required_gates}
        required_gates = [
            {
                **gate,
                "selection_reasons": selected_reasons.get(
                    str(gate["id"]), [{"kind": "complete_fallback"}]
                ),
            }
            for gate in full_gates
        ]
    return RuleGateSelection(
        matched_rules, required_gates, compile_gaps, unmatched_paths, scope_state
    )
