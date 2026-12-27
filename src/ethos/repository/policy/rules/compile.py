"""Compiled-policy core: assemble a deterministic RuleSet from config and starter rules."""

from typing import TYPE_CHECKING

from pydantic import ValidationError

from ethos.contracts.paradigm.declaration import binding_path
from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.contracts.rules import Rule
from ethos.contracts.rules import RuleSet
from ethos.repository.policy.gates import compile_gate_policy
from ethos.repository.policy.rules.config import configured_rules
from ethos.repository.policy.rules.config import load_rules_config
from ethos.repository.policy.rules.config import resolve_profile_stack
from ethos.repository.policy.rules.config import rules_path
from ethos.repository.policy.schema import validate_schema_instance
from ethos.repository.profile import load_repository_profile

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path
    from typing import Any

    from ethos.contracts.gates import Gate
    from ethos.repository.policy.gates import ResolvedGatePolicy

STRICT_PROFILE = "strict"
STARTER_RULES: tuple[Rule, ...] = (
    Rule(
        id="starter.docs",
        version=1,
        owner="ethos",
        profile_layers=("generic",),
        authority_ref="docs/guides/quickstart.md",
        contract_ref="docs/governance/docs-registry.md",
        subject="docs",
        path_globs=(
            "docs/**",
            "README.md",
            "CONTRIBUTING.md",
            load_repository_paradigm().release.changelog,
        ),
        severity="advisory",
        required_gates=("docs-registry",),
        stop_condition="docs_registry_drift",
    ),
    Rule(
        id="starter.python",
        version=1,
        owner="ethos",
        profile_layers=("python",),
        authority_ref="pyproject.toml",
        contract_ref="pyproject.toml",
        subject="source",
        path_globs=("src/**/*.py", "tests/**/*.py"),
        severity="advisory",
        required_gates=("unit-architecture",),
        stop_condition="python_test_gap",
    ),
    Rule(
        id="starter.schemas",
        version=1,
        owner="ethos",
        profile_layers=("generic",),
        authority_ref="system/schemas/kernel",
        contract_ref="docs/governance/product-design-contract.md",
        subject="schema",
        path_globs=("schemas/**",),
        severity="advisory",
        required_gates=("schemas",),
        stop_condition="schema_contract_gap",
    ),
    Rule(
        id="starter.governance",
        version=1,
        owner="ethos",
        profile_layers=("generic",),
        authority_ref=binding_path("rules"),
        contract_ref="docs/governance/product-design-contract.md",
        subject="governance",
        path_globs=(
            ".ethos/**",
            ".agents/skills/**",
            "rules/**",
            "openspec/**",
        ),
        severity="blocking",
        required_gates=("schemas",),
        stop_condition="governance_rule_gap",
        non_waivable=True,
    ),
    Rule(
        id="starter.assistant-surfaces",
        version=1,
        owner="ethos",
        profile_layers=("generic",),
        authority_ref=".agents/skills/activation.toml",
        contract_ref="rules/skills.md",
        subject="assistant-surface",
        path_globs=(".agents/skills/**",),
        severity="blocking",
        required_gates=("skills",),
        stop_condition="assistant_surface_projection_gap",
        non_waivable=True,
    ),
    Rule(
        id="starter.tooling",
        version=1,
        owner="ethos",
        profile_layers=("generic",),
        authority_ref="pyproject.toml",
        contract_ref="docs/governance/product-design-contract.md",
        subject="tooling",
        path_globs=("pyproject.toml", "uv.lock"),
        severity="advisory",
        required_gates=("schemas",),
        stop_condition="tooling_contract_gap",
    ),
)


def _rule_schema_gaps(rule: dict[str, Any]) -> list[str]:
    validation = validate_schema_instance("rule.schema.json", rule)
    if validation["verdict"] == "pass":
        return []
    return [str(gap) for gap in validation["required_gaps"]]


def _gate_policy(
    root: Path, *, gate_ids: tuple[str, ...], full: bool = False
) -> ResolvedGatePolicy:
    """Observe the selected registry once for native ownership and executable demand."""
    profile = load_repository_profile(root)
    registry_path = profile.declaration.proof.gate_registry if profile.declaration else None
    registry_source = None
    if registry_path:
        path = profile.root / registry_path
        try:
            if not path.is_symlink() and path.resolve(strict=True).is_relative_to(profile.root):
                registry_source = path.read_bytes()
        except OSError, RuntimeError, ValueError:
            pass  # The native resolver rejects an unavailable declared registry.
    return compile_gate_policy(
        profile=profile,
        gate_registry_source=registry_source,
        gate_ids=gate_ids,
        full=full,
    )


def _definitions(registry: Mapping[str, Gate]) -> dict[str, dict[str, object]]:
    return {
        gate_id: {
            "id": gate_id,
            "command": " ".join(gate.command),
            "blocking": gate.policy == "required",
        }
        for gate_id, gate in registry.items()
    }


def _rule_active_for_profiles(rule: Rule, profile_stack: list[str]) -> bool:
    if not rule.profile_layers:
        return True
    active = set(profile_stack)
    return bool(active.intersection(rule.profile_layers))


def _rules_as_contracts(
    root: Path,
    config: dict[str, Any],
    profile_stack: list[str],
) -> tuple[list[Rule], list[str]]:
    gaps: list[str] = []
    rules: list[Rule] = [
        rule for rule in STARTER_RULES if _rule_active_for_profiles(rule, profile_stack)
    ]
    for raw_rule in configured_rules(root, config=config):
        rule_id = str(raw_rule.get("id", ""))
        schema_gaps = _rule_schema_gaps(raw_rule)
        if schema_gaps:
            gaps.extend(
                f"rule_schema_invalid:{rule_id or '<missing>'}:{gap}" for gap in schema_gaps
            )
            continue
        rule = Rule.model_validate(raw_rule)
        if _rule_active_for_profiles(rule, profile_stack):
            rules.append(rule)
    return rules, gaps


def _rule_gate_definitions(
    root: Path, rules: list[Rule]
) -> tuple[dict[str, dict[str, object]], ResolvedGatePolicy, list[str]]:
    product_rules = [rule for rule in rules if rule in STARTER_RULES]
    starter_gates = tuple(
        dict.fromkeys(gate_id for rule in product_rules for gate_id in rule.required_gates)
    )
    policy = _gate_policy(root, gate_ids=starter_gates, full=True)
    full_policy = _gate_policy(root, gate_ids=(), full=True)
    definitions = {**_definitions(full_policy.registry), **_definitions(policy.registry)}
    gaps = [
        f"unknown_rule_gate:{rule.id}:{gate_id}"
        for rule in rules
        for gate_id in rule.required_gates
        if gate_id not in definitions
    ]
    return definitions, full_policy, gaps


def _rule_set_with_consumer_gaps(
    profile_stack: list[str], rules: list[Rule]
) -> tuple[RuleSet, list[str]]:
    """Build the rule set and its gaps; a validation failure keeps every rule's consumer gaps."""
    gaps: list[str] = []
    try:
        rule_set = RuleSet(
            id="ethos-rules",
            profile_layers=tuple(profile_stack),
            rules=tuple(sorted(rules, key=lambda rule: rule.id)),
        )
    except ValidationError as error:
        gaps.extend(
            str(detail.get("ctx", {}).get("error", detail["msg"])) for detail in error.errors()
        )
        rule_set = RuleSet(id="ethos-rules", profile_layers=tuple(profile_stack), rules=())
    resolved_ids = {rule.id for rule in rules}
    gaps.extend(
        f"unknown_rule_consumes:{rule.id}:{target}"
        for rule in rules
        for target in rule.consumes_rules
        if target not in resolved_ids
    )
    return rule_set, gaps


def compile_rules(root: Path) -> dict[str, object]:
    """Compile the deterministic rule set for a repository root."""
    config = load_rules_config(root)
    profile_stack, profile_gaps = resolve_profile_stack(config)
    rules, rule_gaps = _rules_as_contracts(root, config, profile_stack)
    gate_definitions, full_policy, gate_gaps = _rule_gate_definitions(root, rules)
    rule_set, rule_set_gaps = _rule_set_with_consumer_gaps(profile_stack, rules)
    compile_gaps = [*profile_gaps, *rule_gaps, *gate_gaps, *rule_set_gaps]
    rule_set_payload = rule_set.model_dump(mode="json")
    source_refs = ["product:starter-rules"]
    if rules_path(root).exists():
        source_refs.append(binding_path("rules"))
    return {
        "schema_version": 1,
        "profile_stack": profile_stack,
        "coverage_tier": "strict" if STRICT_PROFILE in profile_stack else "starter",
        "rules": rule_set_payload["rules"],
        "source_refs": source_refs,
        "compile_gaps": compile_gaps,
        "gate_definitions": gate_definitions,
        "full_proof_gates": [gate_definitions[gate.id] for gate in full_policy.gates],
    }
