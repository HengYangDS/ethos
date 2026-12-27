"""Validate rule models and deterministic matching without redundant projections."""

import json
import sys
import tomllib
from typing import TYPE_CHECKING

import pytest
import tomli_w
from pydantic import ValidationError

from ethos.adapters.process import run_command
from ethos.adapters.repo.gate_policy import resolve_gate_policy
from ethos.application.plan import matching_rule_gates
from ethos.contracts.gates import Gate
from ethos.contracts.gates import GateProofSets
from ethos.contracts.gates import load_gate_registry_declaration
from ethos.contracts.rules import Rule
from ethos.contracts.rules import RuleSet
from ethos.repository.policy.rules.compile import compile_rules
from ethos.repository.policy.rules.config import resolve_profile_stack
from ethos.repository.policy.schema import validate_schema_instance
from tests.support.ethos_cli_runner import run_ethos
from tests.support.governed_repository import commit_fixture
from tests.support.governed_repository import declare_fixture_documentation_proof
from tests.support.governed_repository import init_git_repo
from tests.support.governed_repository import write_active_commitment
from tests.support.rule_declarations import rule_payload
from tests.support.rule_declarations import write_rules

if TYPE_CHECKING:
    from pathlib import Path

# A skill activation that does not parse blocks every live skill instance with its decode error.
PLANTED = "[meta\n"
LIVE_SKILL_INSTANCES = ("activation-contract", "registry-contract", "package-manifests")


def _decode_error(text: str) -> str:
    """Return the error that this Python's TOML reader raises for the text."""
    with pytest.raises(tomllib.TOMLDecodeError) as decoded:
        tomllib.loads(text)
    return str(decoded.value)


def test_rule_contract_schemas_validate_minimal_payloads() -> None:
    assert validate_schema_instance("rule.schema.json", rule_payload())["verdict"] == "pass"
    assert (
        validate_schema_instance("rule.schema.json", rule_payload(consumes_rules=["custom.other"]))[
            "verdict"
        ]
        == "pass"
    )
    assert (
        validate_schema_instance("rule.schema.json", rule_payload(consumes_rules="custom.other"))[
            "verdict"
        ]
        != "pass"
    )


def test_rule_contracts_serialize_to_schema_payloads_without_handwritten_conversion() -> None:
    rule = Rule.model_validate(rule_payload())
    rule_set = RuleSet(id="custom", profile_layers=("generic",), rules=(rule,))
    assert rule_set.model_dump(mode="json") == {
        "schema_version": 1,
        "id": "custom",
        "profile_layers": ["generic"],
        "rules": [rule_payload(version=1)],
    }
    with pytest.raises(ValidationError):
        Rule.model_validate(rule_payload(non_waivable=1))


@pytest.mark.parametrize(
    "updates", [{}, {"owner": "other"}, {"version": 2}, {"non_waivable": False}]
)
def test_rule_set_rejects_duplicate_resolved_identity(updates: dict[str, object]) -> None:
    """A version or native-owner difference cannot create two active meanings for one id."""
    first = Rule.model_validate(rule_payload(non_waivable=True))
    second = Rule.model_validate(rule_payload(non_waivable=True) | updates)
    with pytest.raises(ValidationError, match=r"rule_identity_conflict:custom\.docs"):
        RuleSet(id="custom", profile_layers=("generic",), rules=(first, second))


@pytest.mark.parametrize("identity", ["custom.docs", "starter.governance"])
def test_rule_conflict_reaches_selection_without_partial_policy(
    tmp_path: Path, identity: str
) -> None:
    """Both repository duplicates and baseline collisions block the real compiler consumer."""
    first = rule_payload(id=identity, non_waivable=True)
    records = (first, rule_payload(id=identity)) if identity == "custom.docs" else (first,)
    write_rules(tmp_path, *records)
    expected = [f"rule_identity_conflict:{identity}"]
    compiled = compile_rules(tmp_path)
    assert compiled["compile_gaps"] == expected
    assert compiled["rules"] == []
    selection = matching_rule_gates(tmp_path, ("docs",))
    assert selection.matched_rules == []
    assert selection.compile_gaps == expected
    assert selection.unmatched_paths == ["docs"]
    assert selection.scope_state == "complete_rule_gaps"
    assert [gate["id"] for gate in selection.required_gates] == [
        gate["id"] for gate in compiled["full_proof_gates"]
    ]


def test_a_rule_identity_conflict_keeps_the_consumer_gaps(tmp_path: Path) -> None:
    """A rule set that fails validation still names every consumer gap of its rules."""
    write_rules(
        tmp_path,
        rule_payload(id="custom.docs", non_waivable=True, consumes_rules=["custom.missing"]),
        rule_payload(id="custom.docs"),
    )
    compiled = compile_rules(tmp_path)
    assert compiled["rules"] == []
    assert compiled["compile_gaps"] == [
        "rule_identity_conflict:custom.docs",
        "unknown_rule_consumes:custom.docs:custom.missing",
    ]


def test_compiled_rule_projection_omits_unconsumed_digests(tmp_path: Path) -> None:
    compiled = compile_rules(tmp_path)
    assert sorted(compiled) == [
        "compile_gaps",
        "coverage_tier",
        "full_proof_gates",
        "gate_definitions",
        "profile_stack",
        "rules",
        "schema_version",
        "source_refs",
    ]


def test_compile_rules_rejects_retired_rule_keys_without_normalization(tmp_path: Path) -> None:
    write_rules(
        tmp_path,
        {
            "id": "legacy.docs",
            "risk": "docs",
            "paths": ["docs/**"],
            "requires": ["docs-registry"],
            "evidence": ["governance-proof"],
        },
    )
    compiled = compile_rules(tmp_path)
    assert any(
        gap.startswith("rule_schema_invalid:legacy.docs:") for gap in compiled["compile_gaps"]
    )


def test_noncanonical_profile_fails_closed_without_alias_normalization() -> None:
    profiles, gaps = resolve_profile_stack({"profiles": {"active": ["python-package"]}})
    assert profiles == ["generic"]
    assert gaps == ["rules_profile_invalid:unknown_profile:python-package"]


def test_unknown_rule_gate_is_a_compile_gap_without_synthetic_plan_gate(tmp_path: Path) -> None:
    write_rules(
        tmp_path,
        rule_payload(
            id="custom.notes",
            path_globs=["notes/**"],
            required_gates=["missing-gate"],
            stop_condition="notes_gap",
        ),
    )
    compiled = compile_rules(tmp_path)
    selection = matching_rule_gates(tmp_path, ("notes",))
    assert "unknown_rule_gate:custom.notes:missing-gate" in compiled["compile_gaps"]
    assert selection.matched_rules == [
        {
            "id": "custom.notes",
            "subject": "",
            "matched_paths": ["notes"],
            "required_gates": [],
            "evidence_requirements": [],
        }
    ]
    assert selection.scope_state == "complete_rule_gaps"
    assert [gate["id"] for gate in selection.required_gates] == [
        gate["id"] for gate in compiled["full_proof_gates"]
    ]
    assert all(
        gate["selection_reasons"] == [{"kind": "complete_fallback"}]
        for gate in selection.required_gates
    )
    assert "unknown_rule_gate:custom.notes:missing-gate" in selection.compile_gaps


def test_rules_cannot_define_parallel_gate_commands(tmp_path: Path) -> None:
    write_rules(
        tmp_path,
        rule_payload(
            id="custom.notes",
            path_globs=["notes/**"],
            severity="blocking",
            required_gates=["shadow"],
            stop_condition="notes_gap",
        ),
        gates={"shadow": {"command": "python shadow.py", "blocking": True}},
    )
    compiled = compile_rules(tmp_path)
    assert "shadow" not in compiled["gate_definitions"]
    assert "unknown_rule_gate:custom.notes:shadow" in compiled["compile_gaps"]


def test_compiled_rule_matching_treats_trailing_glob_as_its_directory(tmp_path: Path) -> None:
    write_rules(tmp_path, rule_payload(id="custom.first"), rule_payload(id="custom.second"))
    selection = matching_rule_gates(tmp_path, ("docs",))
    assert selection.compile_gaps == []
    assert selection.scope_state == "narrowed"
    assert {rule["id"] for rule in selection.matched_rules} == {
        "starter.docs",
        "custom.first",
        "custom.second",
    }
    assert [gate["id"] for gate in selection.required_gates] == ["docs-registry"]


@pytest.mark.parametrize("registry_file", [False, True], ids=["profile", "registry"])
def test_compile_rules_uses_selected_root_gate_authority(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, registry_file: bool
) -> None:
    """Shared gates retain product authority; native increments never use ambient gates."""
    target = tmp_path / "target"
    target.mkdir()
    write_rules(
        target,
        rule_payload(
            id="custom.native", path_globs=["notes/**"], required_gates=["native-quality"]
        ),
    )
    gate_ids = ["docs-registry", "schemas", "skills", "native-quality"]
    shared = load_gate_registry_declaration().registry()
    gates = [
        shared[gate_id].model_dump(mode="json", exclude_none=True)
        if gate_id in shared
        else {"id": gate_id, "kind": "check", "command": ["target-quality", gate_id]}
        for gate_id in gate_ids
    ]
    proof = (
        {"gate_registry": ".config/checks/gates.toml"}
        if registry_file
        else {
            "code_correctness_gates": gate_ids,
            "code_correctness_map": {
                "behavior": "native-quality",
                "static-analysis": "native-quality",
            },
            "gates": gates,
        }
    )
    (target / ".ethos/profile.toml").write_text(
        tomli_w.dumps({"profile_id": "target", "proof": proof}), encoding="utf-8"
    )
    if registry_file:
        registry = target / ".config/checks/gates.toml"
        registry.parent.mkdir(parents=True)
        registry.write_text(
            tomli_w.dumps(
                {
                    "id": "target",
                    "proof_sets": {"default": gate_ids, "full": gate_ids},
                    "gates": gates,
                }
            ),
            encoding="utf-8",
        )
    ambient = tmp_path / "ambient"
    ambient.mkdir()
    (ambient / ".ethos").mkdir()
    (ambient / ".ethos/profile.toml").write_text(
        tomli_w.dumps({"profile_id": "ambient"}), encoding="utf-8"
    )
    monkeypatch.chdir(ambient)

    compiled = compile_rules(target)
    expected = {
        "id": "native-quality",
        "command": "target-quality native-quality",
        "blocking": True,
    }
    assert compiled["compile_gaps"] == []
    assert set(compiled["gate_definitions"]) == set(gate_ids)
    assert compiled["gate_definitions"]["native-quality"] == expected
    selection = matching_rule_gates(target, ("notes",))
    assert [rule["id"] for rule in selection.matched_rules] == ["custom.native"]
    assert [
        {key: value for key, value in gate.items() if key != "selection_reasons"}
        for gate in selection.required_gates
    ] == [expected]
    assert selection.required_gates[0]["selection_reasons"] == [
        {"rule": "custom.native", "kind": "path_match", "path": "notes"}
    ]
    assert selection.compile_gaps == []

    write_rules(
        target,
        rule_payload(
            id="custom.missing", path_globs=["notes/**"], required_gates=["unit-architecture"]
        ),
    )
    selection = matching_rule_gates(target, ("notes",))
    assert [rule["id"] for rule in selection.matched_rules] == ["custom.missing"]
    assert selection.scope_state == "complete_rule_gaps"
    assert selection.compile_gaps == ["unknown_rule_gate:custom.missing:unit-architecture"]
    assert [gate["id"] for gate in selection.required_gates] == [
        gate["id"] for gate in compile_rules(target)["full_proof_gates"]
    ]


@pytest.mark.parametrize(
    ("profile", "registry", "error"),
    [
        ("profile_id = 1\n", None, "repository_profile_invalid"),
        (
            'profile_id = "target"\n[proof]\ngate_registry = ".config/gates.toml"\n',
            None,
            "gate_registry_invalid:.config/gates.toml",
        ),
        (
            'profile_id = "target"\n[proof]\ngate_registry = ".config/gates.toml"\n',
            "id = 1\n",
            "gate_registry_invalid:.config/gates.toml",
        ),
    ],
    ids=["invalid-profile", "missing-registry", "invalid-registry"],
)
def test_compile_rules_rejects_unavailable_native_gate_authority(
    tmp_path: Path, profile: str, registry: str | None, error: str
) -> None:
    """An invalid explicit native owner cannot fall back to the product registry."""
    (tmp_path / ".ethos").mkdir()
    (tmp_path / ".ethos/profile.toml").write_text(profile, encoding="utf-8")
    if registry is not None:
        (tmp_path / ".config").mkdir()
        (tmp_path / ".config/gates.toml").write_text(registry, encoding="utf-8")
    with pytest.raises(ValueError, match=error):
        compile_rules(tmp_path)


def test_product_starter_rules_keep_product_gates_beside_target_authority(tmp_path: Path) -> None:
    """Product-owned rules use product gates the target does not own; target rules do not."""
    gate = {"id": "native-quality", "kind": "check", "command": ["target-quality"]}
    (tmp_path / ".ethos").mkdir()
    (tmp_path / ".ethos/profile.toml").write_text(
        tomli_w.dumps({"profile_id": "target", "proof": {"gate_registry": "gates.toml"}}),
        encoding="utf-8",
    )
    (tmp_path / "gates.toml").write_text(
        tomli_w.dumps(
            {
                "id": "target",
                "proof_sets": {"default": ["native-quality"], "full": ["native-quality"]},
                "gates": [gate],
            }
        ),
        encoding="utf-8",
    )
    packaged = compile_rules(tmp_path.parent / "absent")["gate_definitions"]

    compiled = compile_rules(tmp_path)
    assert compiled["compile_gaps"] == []
    assert compiled["gate_definitions"]["schemas"] == packaged["schemas"]
    assert compiled["gate_definitions"]["native-quality"]["command"] == "target-quality"
    assert "unit-architecture" not in compiled["gate_definitions"]
    selection = matching_rule_gates(tmp_path, ("openspec/changes/x/tasks.md",))
    assert [rule["id"] for rule in selection.matched_rules] == ["starter.governance"]
    assert [
        {key: value for key, value in gate.items() if key != "selection_reasons"}
        for gate in selection.required_gates
    ] == [packaged["schemas"]]
    assert selection.compile_gaps == []

    write_rules(tmp_path, rule_payload(id="custom.product", required_gates=["schemas"]))
    assert compile_rules(tmp_path)["compile_gaps"] == []


def _composed_document_repository(tmp_path: Path, *, mixed_code: bool) -> Path:
    """Retain native code obligations beside one selected document journey."""
    root = init_git_repo(tmp_path / "repo")
    declare_fixture_documentation_proof(root)
    write_active_commitment(root, change_id="gate-composition")
    if mixed_code:
        source = root / "src/native.py"
        source.parent.mkdir()
        source.write_text('"""Native repository code outside this document change."""\n')
        registry = root / "system/gates.toml"
        declaration = load_gate_registry_declaration(registry)
        native = Gate(
            id="native-code",
            kind="test",
            command=(sys.executable, "-c", "pass"),
            verification_providers=(
                "ethos.adapters.gates.python_quality:behavior_report",
                "ethos.adapters.gates.python_quality:static_report",
            ),
        )
        mixed = declaration.model_copy(
            update={
                "gates": (*declaration.gates, native),
                "proof_sets": GateProofSets(
                    default=(*declaration.proof_sets.default, native.id),
                    full=(*declaration.proof_sets.full, native.id),
                ),
            }
        )
        registry.write_text(tomli_w.dumps(mixed.model_dump(mode="json", exclude_none=True)))
    write_rules(
        root,
        rule_payload(
            id="custom.native", path_globs=["openspec/**"], required_gates=["openspec-baseline"]
        ),
    )
    commit_fixture(root, "declare composed rule demand")
    tasks = root / "openspec/changes/gate-composition/tasks.md"
    tasks.write_text(tasks.read_text().replace("fixture lifecycle", "native composition"))
    return root


@pytest.mark.parametrize("mixed_code", [False, True])
def test_public_native_product_composition_binds_target_and_refuses_stale_source(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, mixed_code: bool
) -> None:
    """Rules, public planning and actual CLI execution retain one target-bound selection."""
    monkeypatch.delenv("ETHOS_CHANGE", raising=False)
    monkeypatch.delenv("ETHOS_ACTOR", raising=False)
    root = _composed_document_repository(tmp_path, mixed_code=mixed_code)
    plan = run_ethos("plan", "--changed", "--change", "gate-composition", "--json", cwd=root)
    assert plan["verdict"] == "pass"
    assert plan["data"]["scope_state"] == "narrowed"
    assert plan["data"]["unmatched_paths"] == []
    assert {gate["id"] for gate in plan["data"]["required_gates"]} == {
        "openspec-baseline",
        "schemas",
    }
    assert all(gate["selection_reasons"] for gate in plan["data"]["required_gates"])
    assert {node["id"] for node in plan["data"]["transition_plan"]["nodes"]} == {
        "openspec-baseline",
        "schemas",
    }
    planned_policy = plan["data"]["transition_plan"]["policy"]
    assert planned_policy["obligation_scope"] == "selected"
    assert "code_correctness_map" not in planned_policy["owner"]
    head = commit_fixture(root, "bind composed rule demand")
    policy = resolve_gate_policy(
        root, tree_ref=head, gate_ids=("openspec-baseline", "schemas"), selected_obligations=True
    )
    assert policy.gaps == ()
    assert policy.projection["obligation_scope"] == "selected"
    assert set(policy.registry) == {"openspec-baseline", "schemas"} | (
        {"native-code"} if mixed_code else set()
    )
    assert set(policy.gate_ids) == {"openspec-baseline", "schemas"}
    assert policy.declaration == load_gate_registry_declaration(root / "system/gates.toml")
    assert policy.registry["openspec-baseline"].command == (
        "git",
        "grep",
        "-q",
        "^### Requirement:",
        "HEAD",
        "--",
        "openspec/specs",
    )
    if mixed_code:
        full_policy = resolve_gate_policy(root, tree_ref=head, full=True)
        assert "obligation_scope" not in full_policy.projection
        assert full_policy.projection["owner"]["code_correctness_map"] == {
            "behavior": "native-code",
            "static-analysis": "native-code",
        }
        assert full_policy.projection["owner"]["quality_subjects"] == {
            "behavior": ["src/native.py"],
            "static-analysis": ["src/native.py"],
        }
        assert "native-code" in full_policy.gate_ids
    assert {path for path, _ in dict(policy.sources)["schemas"]} == {
        "@ethos/repository/policy/schema.py"
    }
    command = (
        sys.executable,
        "-B",
        "-I",
        "-m",
        "ethos.cli",
        "prove",
        "--root",
        str(root),
        "--host",
        "--execute",
        "--gate",
        "openspec-baseline",
        "--gate",
        "schemas",
        "--expect-head",
        head,
        "--json",
    )
    _assert_host_proof_binds_head(root, head, command, policy)


def _assert_host_proof_binds_head(
    root: Path, head: str, command: tuple[str, ...], policy: object
) -> None:
    completed = run_command(root, command, timeout=60)
    report = json.loads(completed.stdout)
    assert completed.returncode == 0, completed.stderr
    assert report["verdict"] == "pass"
    assert report["data"]["policy_digest"] == policy.digest
    assert report["summary"]["proof_attestation_issued"] is False
    assert {check["action_id"] for check in report["data"]["checks"]} == set(policy.gate_ids)
    activation = root / ".agents/skills/activation.toml"
    activation.parent.mkdir(parents=True)
    activation.write_text(PLANTED)
    successor = commit_fixture(root, "record target schema violation")
    stale = run_command(root, command, timeout=60)
    assert stale.returncode != 0
    assert "expected_head_mismatch" in json.loads(stale.stdout)["required_gaps"]
    current = run_command(
        root, tuple(successor if part == head else part for part in command), timeout=60
    )
    refused = json.loads(current.stdout)
    assert current.returncode != 0
    assert refused["verdict"] == "block"
    schema = next(check for check in refused["data"]["checks"] if check["action_id"] == "schemas")
    observation = json.loads(schema["stdout"])["providers"][0]["report"]
    assert observation["required_gaps"] == [
        f"instance:live-skill-{name}:{_decode_error(PLANTED)}" for name in LIVE_SKILL_INSTANCES
    ]
    assert schema["verdict"] == "block"
