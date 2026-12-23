"""Bind schema validation to product-owned definitions rather than adopter shadows."""

import json
import shutil
from pathlib import Path
from typing import Any

import pytest
from pydantic import ValidationError

from ethos.adapters.repo.content.observation import observed_document_origins
from ethos.contracts.gates import Gate
from ethos.contracts.gates import NativeOutput
from ethos.repository.policy.gates import compile_gate_policy
from ethos.repository.policy.schema import load_schema
from ethos.repository.policy.schema import schema_validation_report
from ethos.repository.policy.schema import validate_schema_instance
from ethos.repository.profile import RepositoryProfileDeclaration
from ethos.result import EthosResult
from tests.support.registries import repository_registry

ROOT = Path(__file__).resolve().parents[4]


def test_schema_loader_uses_active_product_checkout_not_adopter_schema(tmp_path) -> None:
    source = load_schema("workspace-status.schema.json", root=ROOT)
    schema_dir = tmp_path / "system" / "schemas" / "kernel"
    schema_dir.mkdir(parents=True)
    (schema_dir / "workspace-status.schema.json").write_text("{}\n", encoding="utf-8")

    adopter = load_schema("workspace-status.schema.json", root=tmp_path)

    assert source["title"] == "ETHOS Workspace Status"
    assert adopter["title"] == "ETHOS Workspace Status"
    assert adopter != {}


def test_schema_validation_report_covers_all_ethos_schemas() -> None:
    report = schema_validation_report(ROOT, retained_origins=observed_document_origins(ROOT))

    assert report["verdict"] == "pass"
    assert "ok" not in report
    assert report["mode"] == "product"
    assert sorted(report["schemas"]) == [
        *("assistant-projection.schema.json", "attestation.schema.json", "commitment.schema.json"),
        *("docs-registry.schema.json", "facts.schema.json", "gate.schema.json"),
        *("handoff-acknowledgement.schema.json", "handoff-package.schema.json"),
        *("host-capability.schema.json", "independent-verification-receipt.schema.json"),
        *("lane-lease.schema.json", "mutation-decision.schema.json", "provenance.schema.json"),
        *("result.schema.json", "rule.schema.json", "skill-activation.schema.json"),
        *("skill-package-manifest.schema.json", "skill-registry.schema.json"),
        *("surfaces.schema.json", "transition-plan.schema.json", "workspace-status.schema.json"),
    ]
    assert report["required_gaps"] == []
    for section in ("schemas", "instances"):
        for item in report[section].values():
            assert item["verdict"] == "pass"
            assert "ok" not in item
    assert sorted(report["instances"]) == [
        "docs-registry",
        "gate-registry",
        "live-skill-activation-contract",
        "live-skill-package-manifests",
        "live-skill-registry-contract",
    ]
    profile = RepositoryProfileDeclaration(profile_id="example").model_dump(mode="python")
    profile["container_contract"] = {"schema_version": 1, "manifest": ".ethos/container.toml"}
    with pytest.raises(ValidationError):
        RepositoryProfileDeclaration.model_validate(profile)


@pytest.mark.parametrize(
    "condition",
    [
        "empty",
        "shadow",
        "copied-invalid",
        "copied-malformed",
        "native-doc",
    ],
)
def test_schema_reports_keep_native_ownership_across_adopter_shapes(tmp_path, condition) -> None:
    """Adopter shadows never replace product schemas."""
    schema_dir = tmp_path / "system/schemas/kernel"
    if condition.startswith("copied"):
        shutil.copytree(ROOT / "system/schemas/kernel", schema_dir)
    else:
        schema_dir.mkdir(parents=True)
    if condition in {"shadow", "copied-invalid", "copied-malformed"}:
        (schema_dir / "custom.schema.json").write_text("{}")
        (schema_dir / "result.schema.json").write_text(
            '{"type":"not-a-json-schema-type"}' if condition == "copied-invalid" else "{"
        )
    docs = tmp_path / "docs/current"
    docs.mkdir(parents=True)
    if condition == "native-doc":
        (tmp_path / ".ethos").mkdir()
        (tmp_path / ".ethos/project.toml").write_text("[meta]\nname = 'sample'\n")
        (docs / "README.md").write_text(
            "---\nsubject: docs:governance\nrole: reference\nstate: canonical\n"
            "relations: {}\n---\n# Governance Docs\n"
        )
    report = schema_validation_report(tmp_path)
    assert report["mode"] == "product"
    assert "ok" not in report
    assert report["verdict"] == "pass"
    assert report["required_gaps"] == []
    expected = {path.name for path in (ROOT / "system/schemas").rglob("*.schema.json")}
    assert set(report["schemas"]) == expected
    assert report["schema_count"] == len(expected)
    assert "custom.schema.json" not in report["schemas"]
    assert report["schemas"]["result.schema.json"]["verdict"] == "pass"
    assert report["instances"]["docs-registry"]["verdict"] == "pass"


@pytest.mark.parametrize("with_context", [False, True])
def test_result_payload_validates_native_governance_context(with_context) -> None:
    """The same result schema admits absent and explicit governed-repository context."""
    context = (
        {
            "contract": "governed_repository",
            "profile": "generic",
            "repository": "/workspace/repo",
            "reader_projection_commands": ["ethos status"],
            "truth_boundary": "repository",
            "profile_boundary": "profile_or_adapter",
        }
        if with_context
        else {}
    )
    result = EthosResult(
        command="status", verdict="pass", state="ready", governance_context=context
    )
    validation = validate_schema_instance("result.schema.json", result.to_dict())
    assert validation["verdict"] == "pass"
    assert "ok" not in validation
    json.dumps(validation)


def test_gate_schema_accepts_quality_descriptor_fields() -> None:
    """Validate the real descriptor plus the supported command-adapter variation."""
    payload = compile_gate_policy().registry["markdown-links"].to_dict()
    payload.pop("providers")
    payload.update(
        command=["lychee", "--offline", "docs"],
        execution_mode="adapter",
        evidence_class="diagnostic",
        trust_bearing=False,
    )
    validation = validate_schema_instance("gate.schema.json", payload)
    assert validation["verdict"] == "pass"


@pytest.mark.parametrize("groups", [("quality",), ()])
def test_native_gate_schema_preserves_runtime_selection(groups: tuple[str, ...]) -> None:
    """Native syntax projects once; omission cannot silently drop the dependency floor."""
    assert (
        load_schema("gate.schema.json")["$defs"]["NativeOutput"] == NativeOutput.model_json_schema()
    )
    payload = Gate.model_validate(
        {
            "id": "native-static",
            "kind": "test",
            "command": ("python", "-m", "nox", "--report", "{native_output}/nox.json"),
            "verification_providers": ("ethos.adapters.gates.python_quality:static_report",),
            "native_outputs": (
                {"path": "nox.json", "format": "nox-json", "sessions": ("static",)},
                {"path": "ruff.sarif", "format": "sarif", "sessions": ("static",)},
                {
                    "path": "runtime.json",
                    "format": "python-runtime-json",
                    "sessions": ("static",),
                    "python": "3.12",
                    "configuration": ".config/ruff/ruff.toml",
                    "dependency_groups": groups,
                },
            ),
        }
    ).to_dict()
    assert validate_schema_instance("gate.schema.json", payload)["verdict"] == "pass"
    outputs = payload["native_outputs"]
    assert isinstance(outputs, list)
    runtime = outputs[-1]
    assert isinstance(runtime, dict)
    del runtime["dependency_groups"]
    assert validate_schema_instance("gate.schema.json", payload)["verdict"] == "block"
    with pytest.raises(ValidationError):
        Gate.model_validate(payload)


def test_common_gate_applicability_is_bound_in_native_schema_and_declaration() -> None:
    """The same shipped contract owns applicability, execution and proof membership."""
    selected = compile_gate_policy().registry["markdown-lint"]
    payload = selected.to_dict()
    assert payload["required_for_paths"] == ["*.md"]
    assert validate_schema_instance("gate.schema.json", payload)["verdict"] == "pass"
    assert (
        load_schema("gate.schema.json")["properties"]["required_for_paths"]
        == (Gate.model_json_schema()["properties"]["required_for_paths"])
    )


def test_gate_schema_matches_declared_native_tools_contract() -> None:
    """A gate names each native policy owner once in both native contracts."""
    assert (
        load_schema("gate.schema.json")["properties"]["tools"]
        == (Gate.model_json_schema()["properties"]["tools"])
    )
    payload = compile_gate_policy().registry["markdown-links"].to_dict()
    payload["tools"] = ["lychee"]
    assert validate_schema_instance("gate.schema.json", payload)["verdict"] == "pass"
    payload["tools"] = ["lychee", "lychee"]
    assert validate_schema_instance("gate.schema.json", payload)["verdict"] == "block"


def test_the_gate_model_and_its_schema_refuse_the_same_empty_strings() -> None:
    """A name that the published schema refuses when empty is refused by the model too."""

    def floors(properties: dict[str, dict[str, Any]]) -> dict[str, tuple[object, object]]:
        return {
            name: (field.get("minLength"), field.get("items", {}).get("minLength"))
            for name, field in properties.items()
        }

    published = load_schema("gate.schema.json")["properties"]
    assert floors(Gate.model_json_schema()["properties"]) == floors(published)


def test_gate_schema_matches_positive_cpu_reservation_contract() -> None:
    """A product gate's capacity claim is valid in both native contracts."""
    assert (
        load_schema("gate.schema.json")["properties"]["cpu_reservation"]
        == (Gate.model_json_schema()["properties"]["cpu_reservation"])
    )
    payload = repository_registry().registry()["unit-architecture"].to_dict()
    assert payload["cpu_reservation"] == 2
    assert validate_schema_instance("gate.schema.json", payload)["verdict"] == "pass"
    payload["cpu_reservation"] = 0
    assert validate_schema_instance("gate.schema.json", payload)["verdict"] == "block"


@pytest.mark.parametrize(
    ("references", "valid"),
    [
        (["provider.code-behavior"], True),
        (["ethos.adapters.gates.code_quality:behavior_report"], True),
        (["provider.code-behavior", "ethos.adapters.gates.code_quality:static_report"], True),
        (["code-behavior"], False),
        (["provider.code-behavior", "provider.code-behavior"], False),
    ],
)
def test_gate_schema_holds_a_verifier_reference_as_the_model_does(
    references: list[str], *, valid: bool
) -> None:
    """A verifier reference has the form and the uniqueness that a provider reference has."""
    declared = load_schema("gate.schema.json")["properties"]
    assert declared["verification_providers"]["items"] == declared["providers"]["items"]
    payload = Gate(id="verified", kind="test", command=("run",)).to_dict()
    payload["verification_providers"] = references
    verdict = validate_schema_instance("gate.schema.json", payload)["verdict"]
    assert verdict == ("pass" if valid else "block")
    if valid:
        assert Gate.model_validate(payload).to_dict() == payload
    else:
        with pytest.raises(ValidationError, match="gate executor invalid"):
            Gate.model_validate(payload)


@pytest.mark.parametrize("scope", ["activation", "packages"])
def test_schema_report_rejects_malformed_live_skill_inputs(tmp_path, scope) -> None:
    """Actual native declarations and package metadata fail at the same report boundary."""
    skills = tmp_path / ".agents/skills"
    shutil.copytree(ROOT / ".agents/skills", skills)
    if scope == "activation":
        (skills / "activation.toml").write_text("[meta")
        expected = (
            "live-skill-activation-contract",
            "live-skill-registry-contract",
            "live-skill-package-manifests",
        )
    else:
        for name, text in (("malformed", "[package"), ("invalid", "schema_version = 2\n")):
            path = skills / name / "package.toml"
            path.parent.mkdir()
            path.write_text(text)
        expected = ("live-skill-package-manifests",)
    (tmp_path / "docs").mkdir()
    report = schema_validation_report(tmp_path)
    assert report["verdict"] == "block"
    for name in expected:
        assert report["instances"][name]["verdict"] == "block"
        assert report["instances"][name]["required_gaps"]
    if scope == "packages":
        gaps = report["instances"]["live-skill-package-manifests"]["required_gaps"]
        assert len(gaps) >= 2
        for name in ("malformed", "invalid"):
            assert any(gap.startswith(f".agents/skills/{name}/package.toml:") for gap in gaps)


def test_validate_schema_instance_reports_all_native_instance_gaps() -> None:
    validation = validate_schema_instance("result.schema.json", {"verdict": "invalid"})

    assert validation["verdict"] == "block"
    assert len(validation["required_gaps"]) > 1


def test_validate_schema_instance_rejects_adopter_schema_shadowing(tmp_path) -> None:
    schema_dir = tmp_path / "system" / "schemas" / "kernel"
    shutil.copytree(ROOT / "system" / "schemas" / "kernel", schema_dir)
    (schema_dir / "cycle.schema.json").write_text(
        json.dumps({"type": "object", "properties": {"child": {"$ref": "cycle.schema.json"}}}),
        encoding="utf-8",
    )

    with pytest.raises(FileNotFoundError):
        validate_schema_instance("cycle.schema.json", {}, root=tmp_path)
