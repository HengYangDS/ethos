"""Release declaration and role consistency independent of product packaging."""

from typing import TYPE_CHECKING

import pytest

import ethos.repository.release.configuration as configuration
from ethos.contracts.branch.roles import BranchRolePolicy

if TYPE_CHECKING:
    from pathlib import Path


def _release(root: Path, source: str) -> None:
    path = root / ".ethos/release.toml"
    path.parent.mkdir(exist_ok=True)
    path.write_text(source, encoding="utf-8")


@pytest.mark.parametrize(
    "source",
    [
        "[invalid",
        "protected_refs = false\n",
        '[protected_refs]\nbranches = "dev"\n',
        '[protected_refs]\nbranches = ["dev", "dev"]\n',
        '[protected_refs]\nbranches = [" dev"]\n',
        "[protected_refs]\ntags = [1]\n",
        '[protected_refs]\ntags = ["v*", "v*"]\n',
        'release = "accepted_ff"\n',
        '[release]\nmirror = "mirror"\n',
    ],
)
def test_present_invalid_release_is_not_absent(tmp_path: Path, source: str) -> None:
    """Every consumer receives a stable failure instead of an empty declaration."""
    _release(tmp_path, source)
    with pytest.raises(ValueError, match="release_config_invalid"):
        configuration.release_config(tmp_path)


@pytest.mark.parametrize(
    ("branches", "expected"),
    [
        ('["main", "dev"]', []),
        ('["dev", "main"]', []),
        ('["dev"]', ["protected_branches_policy_missing"]),
        ('["main", "dev", "candidate/dev"]', ["protected_branches_policy_missing"]),
    ],
)
def test_generic_release_role_membership(
    tmp_path: Path, branches: str, expected: list[str]
) -> None:
    """Membership, not sequence or gate storage, determines role consistency."""
    _release(tmp_path, f"[protected_refs]\nbranches = {branches}\ntags = []\n")
    report = configuration.release_role_policy_report(tmp_path)
    assert report["required_gaps"] == expected
    assert report["verdict"] == ("block" if expected else "pass")
    assert report["protected_refs"]["branches"] == ["main", "dev"]
    assert "version" not in report


@pytest.mark.parametrize(
    "source",
    [None, "[protected_refs]\ntags = []\n", '[protected_refs]\nbranches = ["dev", "main"]\n'],
)
def test_generic_roles_follow_the_paradigm_names(tmp_path: Path, source: str | None) -> None:
    """Absent or redundant release carriers and legacy role names never move protection."""
    (tmp_path / ".ethos").mkdir()
    if source is not None:
        _release(tmp_path, source)
    (tmp_path / ".ethos/workspace.toml").write_text(
        '[branch_roles]\nrelease_branch = "stable"\naccepted_branch = "integration"\n',
        encoding="utf-8",
    )
    report = configuration.release_role_policy_report(tmp_path)
    assert report["verdict"] == "pass"
    assert report["required_gaps"] == []
    assert report["protected_refs"] == {"branches": ["main", "dev"], "tags": []}
    assert source is not None or configuration.release_config(tmp_path) == {}
    assert "version" not in report


def test_product_report_preserves_generic_invalid_gap(tmp_path: Path) -> None:
    """Product reporting retains parse failure without raising or pretending absence."""
    _release(tmp_path, "[invalid")
    report = configuration.release_policy_report(tmp_path)
    assert report["verdict"] == "block"
    assert report["required_gaps"].count("release_config_invalid:.ethos/release.toml") == 1


def test_pure_role_validation_accepts_equivalent_declaration() -> None:
    """Git-tree consumers share the same compiler as filesystem observations."""
    config = configuration.release_config_from_text(
        '[protected_refs]\nbranches = ["dev", "main"]\ntags = []\n'
    )
    assert configuration.release_role_policy_gaps(config, BranchRolePolicy()) == []


@pytest.mark.parametrize("kind", ["dangling", "directory", "invalid_utf8"])
def test_unreadable_present_release_remains_invalid(tmp_path: Path, kind: str) -> None:
    """Broken carriers cannot turn required observation into optional absence."""
    path = tmp_path / ".ethos/release.toml"
    path.parent.mkdir()
    if kind == "dangling":
        path.symlink_to(tmp_path / "missing")
    elif kind == "directory":
        path.mkdir()
    else:
        path.write_bytes(b"\xff")
    with pytest.raises(ValueError, match="release_config_invalid"):
        configuration.release_config(tmp_path)
    report = configuration.release_role_policy_report(tmp_path)
    assert report["verdict"] == "block"
    assert report["required_gaps"] == ["release_config_invalid:.ethos/release.toml"]
    assert str(path) in report["next_action"]
