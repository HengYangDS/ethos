"""The product's own repository is judged by its own format policy under any runtime."""

import shutil
from typing import TYPE_CHECKING

import pytest

import ethos.adapters.gates.formatting as formatting
import ethos.adapters.gates.native.inputs as inputs
import ethos.adapters.repo.hook.staged_text as staged_text
import ethos.repository.policy.quality.format_selection as format_selection
from ethos.adapters.gates.formatting import prepare_source_format
from ethos.adapters.gates.native.inputs import authored_text_files
from ethos.adapters.gates.native.inputs import format_ownership
from ethos.adapters.repo.hook.staged_text import check_staged_text
from ethos.repository.release.resources import canonical_resource
from tests.support.governed_repository import git
from tests.support.governed_repository import write_tree

if TYPE_CHECKING:
    from pathlib import Path

_POLICY = ".config/checks/format-selection/policy.toml"
_FILES = {"docs/new.md": "# New\n", "src/tool.py": "VALUE = 1\n"}


def _tree(lane: Path, name: str) -> None:
    """Write a tree whose manifest names `name` and whose policy file is the product's own."""
    manifest = f'[project]\nname = "{name}"\nversion = "0.1.0"\n'
    policy = canonical_resource(_POLICY).read_text(encoding="utf-8")
    write_tree(lane, {**_FILES, "pyproject.toml": manifest, _POLICY: policy})
    git(lane, "add", "--", *_FILES)


def _installed(monkeypatch: pytest.MonkeyPatch, shipped: Path) -> None:
    """Resolve the shipped policy outside the repository, as an installed runtime does.

    Every module that may resolve it gets the resolver, so the case also runs on readers that
    resolve the shipped policy themselves; other resources keep their source resolution.
    """

    def resolve(relative: str = "") -> Path:
        return shipped if str(relative) == _POLICY else canonical_resource(relative)

    for module in (format_selection, inputs, formatting, staged_text):
        monkeypatch.setattr(module, "canonical_resource", resolve, raising=False)


def test_an_installed_runtime_reads_no_shipped_policy_for_the_product_tree(
    lane: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Every format policy reader takes the product tree's own file; the shipped one is absent."""
    _tree(lane, "ethos")
    _installed(monkeypatch, tmp_path / "runtime" / _POLICY)

    assert format_ownership(lane, tuple(_FILES))["unowned_file_count"] == 0
    assert set(authored_text_files(lane, tuple(_FILES))) == set(_FILES)
    assert "docs/new.md" in {item.path for item in prepare_source_format(lane)}
    check_staged_text(lane)
    assert format_selection.governing_policy(lane) == lane / _POLICY


def test_an_adopter_policy_with_other_tables_stays_a_refused_increment(
    lane: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A tree that builds another distribution keeps the carrier-only increment rule."""
    _tree(lane, "other-product")
    shipped = tmp_path / "runtime" / _POLICY
    shipped.parent.mkdir(parents=True)
    shutil.copyfile(canonical_resource(_POLICY), shipped)
    _installed(monkeypatch, shipped)

    with pytest.raises(ValueError, match=f"format_selection_increment_invalid:{_POLICY}"):
        format_ownership(lane, tuple(_FILES))
    assert format_selection.governing_policy(lane) == shipped
