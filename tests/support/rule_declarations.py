"""Rule declaration fixtures shared by rule and gate-selection tests."""

from typing import TYPE_CHECKING

import tomli_w

if TYPE_CHECKING:
    from pathlib import Path


def rule_payload(**updates: object) -> dict[str, object]:
    return {
        "id": "custom.docs",
        "owner": "docs-team",
        "authority_ref": "docs/governance/docs.md",
        "contract_ref": "docs/governance/docs.md",
        "path_globs": ["docs/**"],
        "severity": "advisory",
        "required_gates": ["docs-registry"],
        "stop_condition": "docs_gap",
    } | updates


def write_rules(root: Path, *rules: dict[str, object], **extra: object) -> None:
    path = root / ".ethos/rules.toml"
    path.parent.mkdir(exist_ok=True)
    path.write_text(tomli_w.dumps({"rule": list(rules)} | extra), encoding="utf-8")
