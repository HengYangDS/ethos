"""Runtime proof that declarative gate providers compile to one execution path."""

import json
import subprocess
from pathlib import Path

import pytest

from ethos.adapters.gates.runner import LocalGateRunner
from ethos.contracts.plan import PlanNode
from ethos.repository.policy.gates import gate_execution_identity
from tests.support.registries import proof_registry

ROOT = Path(__file__).resolve().parents[2]


def test_proof_floor_is_the_declared_gate_set_and_docs_have_no_evidence_root() -> None:
    """Proof runs the declared gates alone; evidence lives with its owners, not under docs."""
    assert sorted(proof_registry()) == [
        *("architecture-projection", "asset-validation", "build", "ci-projection", "code-static"),
        *("commit-ranges", "config-quality", "dependency-hygiene", "dependency-vulnerabilities"),
        *("docs-registry", "external-links", "format-selection", "generated-artifacts"),
        *("github-workflow-syntax", "import-boundaries", "javascript-lint", "javascript-tests"),
        *("local-install-smoke", "markdown-links", "markdown-lint", "module-layout", "openspec"),
        *("product-boundary", "prose", "python-types", "release-sbom", "repository-audit"),
        *("repository-hygiene", "ruff", "schemas", "secrets", "skills", "source-budget"),
        *("source-format", "unit-architecture"),
    ]
    entries = {path.name for path in (ROOT / "docs").iterdir()}
    assert entries == {"README.md", "_meta", "architecture", "decisions", "governance"} | {
        "guides",
        "plans",
        "reference",
        "research",
    }
    ignored = subprocess.check_output(
        ["git", "ls-files", "--others", "--ignored", "--exclude-standard", "--directory"],
        cwd=ROOT,
        text=True,
    ).splitlines()
    # Only ignored entries at the root are local-only; a nested ignored directory such as
    # `tests/__pycache__/` must not subtract its tracked top-level parent.
    local_only = {".git"} | {name for line in ignored if "/" not in (name := line.rstrip("/"))}
    assert {path.name for path in ROOT.iterdir()} - local_only == {
        ".agents",
        ".config",
        ".editorconfig",
        ".ethos",
        ".gitattributes",
        ".github",
        ".gitignore",
        ".gitlab",
        ".gitlab-ci.yml",
        "AGENTS.md",
        "CHANGELOG.md",
        "CONTRIBUTING.md",
        "LICENSE",
        "README.md",
        "SECURITY.md",
        "VERSION",
        "assets",
        "defects",
        "docs",
        "noxfile.py",
        "openspec",
        "package-lock.json",
        "package.json",
        "pyproject.toml",
        "rules",
        "src",
        "system",
        "tests",
        "tools",
        "uv.lock",
    }


@pytest.mark.parametrize(
    "gate_id",
    [
        "docs-registry",
        "module-layout",
        "skills",
        "product-boundary",
        "python-types",
        "repository-audit",
        "schemas",
    ],
)
def test_declarative_offline_provider_executes_through_the_shared_runner(gate_id: str) -> None:
    gate = proof_registry()[gate_id]
    assert gate.providers
    assert gate.network_policy == "offline"
    assert gate.writes_files is False

    result = LocalGateRunner().run(
        PlanNode(
            id=gate.id,
            kind="check",
            command=gate_execution_identity(gate),
            depends_on=gate.depends_on,
        ),
        gate,
        root=ROOT,
    )
    payload = json.loads(result.stdout)

    assert payload["gate"] == gate_id
    assert [item["provider"] for item in payload["providers"]] == list(gate.providers)
    assert result.verdict == payload["verdict"]
    assert result.exit_code == (0 if payload["verdict"] == "pass" else 1)
