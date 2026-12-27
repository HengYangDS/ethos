"""Validate changed-scope gate selection, declared consumer closure and fallbacks."""

from pathlib import Path

from ethos.application.plan import matching_rule_gates
from ethos.repository.policy.rules.compile import compile_rules
from tests.support.rule_declarations import rule_payload
from tests.support.rule_declarations import write_rules


def test_consumer_relationships_close_selection_transitively(tmp_path: Path) -> None:
    write_rules(
        tmp_path,
        rule_payload(
            id="custom.a",
            path_globs=["alpha/**"],
            required_gates=["docs-registry"],
        ),
        rule_payload(
            id="custom.b",
            path_globs=["beta/**"],
            required_gates=["schemas"],
            consumes_rules=["custom.a"],
        ),
        rule_payload(
            id="custom.c",
            path_globs=["gamma/**"],
            required_gates=["skills"],
            consumes_rules=["custom.b"],
        ),
    )
    selection = matching_rule_gates(tmp_path, ("alpha/a.py",))
    assert selection.scope_state == "narrowed"
    assert [rule["id"] for rule in selection.matched_rules] == [
        "custom.a",
        "custom.b",
        "custom.c",
    ]
    reasons = {gate["id"]: gate["selection_reasons"] for gate in selection.required_gates}
    assert set(reasons) == {"docs-registry", "schemas", "skills"}
    assert reasons["schemas"] == [{"rule": "custom.b", "kind": "consumer", "consumes": "custom.a"}]
    assert reasons["skills"] == [{"rule": "custom.c", "kind": "consumer", "consumes": "custom.b"}]


def test_consumer_relationship_cycle_terminates(tmp_path: Path) -> None:
    write_rules(
        tmp_path,
        rule_payload(
            id="custom.a",
            path_globs=["alpha/**"],
            required_gates=["docs-registry"],
            consumes_rules=["custom.c"],
        ),
        rule_payload(
            id="custom.c",
            path_globs=["gamma/**"],
            required_gates=["skills"],
            consumes_rules=["custom.a"],
        ),
    )
    selection = matching_rule_gates(tmp_path, ("alpha/a.py",))
    assert selection.scope_state == "narrowed"
    assert [rule["id"] for rule in selection.matched_rules] == ["custom.a", "custom.c"]
    assert {gate["id"] for gate in selection.required_gates} == {"docs-registry", "skills"}


def test_unknown_consumer_rule_is_a_compile_gap(tmp_path: Path) -> None:
    write_rules(
        tmp_path,
        rule_payload(
            id="custom.a",
            path_globs=["alpha/**"],
            required_gates=["docs-registry"],
            consumes_rules=["custom.missing"],
        ),
    )
    compiled = compile_rules(tmp_path)
    assert compiled["compile_gaps"] == ["unknown_rule_consumes:custom.a:custom.missing"]
    selection = matching_rule_gates(tmp_path, ("alpha/a.py",))
    assert selection.scope_state == "complete_rule_gaps"
    assert selection.compile_gaps == ["unknown_rule_consumes:custom.a:custom.missing"]
    assert [gate["id"] for gate in selection.required_gates] == [
        gate["id"] for gate in compiled["full_proof_gates"]
    ]
    reasons = {gate["id"]: gate["selection_reasons"] for gate in selection.required_gates}
    assert reasons["docs-registry"] == [
        {"rule": "custom.a", "kind": "path_match", "path": "alpha/a.py"}
    ]
    assert all(
        reasons[gate["id"]] == [{"kind": "complete_fallback"}]
        for gate in compiled["full_proof_gates"]
        if gate["id"] != "docs-registry"
    )


def test_unmatched_changed_path_selects_the_full_proof_gate_set(tmp_path: Path) -> None:
    write_rules(tmp_path, rule_payload(id="custom.a", path_globs=["alpha/**"]))
    compiled = compile_rules(tmp_path)
    selection = matching_rule_gates(tmp_path, ("other/file.txt",))
    assert selection.scope_state == "complete_unmatched_paths"
    assert selection.unmatched_paths == ["other/file.txt"]
    assert [gate["id"] for gate in selection.required_gates] == [
        gate["id"] for gate in compiled["full_proof_gates"]
    ]
    assert all(
        gate["selection_reasons"] == [{"kind": "complete_fallback"}]
        for gate in selection.required_gates
    )


def test_unmatched_changed_path_keeps_the_reason_of_a_matched_rule_gate(tmp_path: Path) -> None:
    write_rules(
        tmp_path,
        rule_payload(
            id="custom.a",
            path_globs=["alpha/**"],
            required_gates=["docs-registry"],
        ),
    )
    compiled = compile_rules(tmp_path)
    selection = matching_rule_gates(tmp_path, ("alpha/a.py", "other/file.txt"))
    assert selection.scope_state == "complete_unmatched_paths"
    assert selection.unmatched_paths == ["other/file.txt"]
    assert [gate["id"] for gate in selection.required_gates] == [
        gate["id"] for gate in compiled["full_proof_gates"]
    ]
    reasons = {gate["id"]: gate["selection_reasons"] for gate in selection.required_gates}
    assert reasons["docs-registry"] == [
        {"rule": "custom.a", "kind": "path_match", "path": "alpha/a.py"}
    ]
    assert all(
        reasons[gate["id"]] == [{"kind": "complete_fallback"}]
        for gate in compiled["full_proof_gates"]
        if gate["id"] != "docs-registry"
    )


def test_zero_changed_paths_reports_empty_scope(tmp_path: Path) -> None:
    selection = matching_rule_gates(tmp_path, ())
    assert selection.scope_state == "empty"
    assert selection.required_gates == []
    assert selection.unmatched_paths == []


def test_command_reference_names_the_plan_selection_fields() -> None:
    doc = (Path(__file__).parents[5] / "docs/reference/command-plane.md").read_text(
        encoding="utf-8"
    )
    for field in (
        "scope_state",
        "unmatched_paths",
        "selection_reasons",
        "complete_unmatched_paths",
        "complete_rule_gaps",
    ):
        assert f"`{field}`" in doc or field in doc
