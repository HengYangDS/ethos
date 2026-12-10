"""The product's own repository is judged by its own format policy under any runtime."""

import shutil
from typing import TYPE_CHECKING

import pytest

import ethos.adapters.gates.formatting as formatting
import ethos.adapters.gates.native.inputs as inputs
import ethos.adapters.repo.hook.staged_text as staged_text
import ethos.repository.policy.quality.format_selection as format_selection
from ethos.adapters.gates.formatting import prepare_source_format
from ethos.adapters.gates.native.inputs import authored_source_files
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


def _tree(lane: Path, name: str, *, policy: bool = True) -> None:
    """Write a tree whose manifest names `name`, holding the product's policy when `policy`."""
    manifest = f'[project]\nname = "{name}"\nversion = "0.1.0"\n'
    files = {**_FILES, "pyproject.toml": manifest}
    if policy:
        files[_POLICY] = canonical_resource(_POLICY).read_text(encoding="utf-8")
    write_tree(lane, files)
    git(lane, "add", "--", *_FILES)


def _shipped(tmp_path: Path, *, policy: bool = True) -> Path:
    """Lay out an installed runtime's resource root, with or without the shipped policy."""
    shipped = tmp_path / "runtime"
    (shipped / _POLICY).parent.mkdir(parents=True)
    if policy:
        shutil.copyfile(canonical_resource(_POLICY), shipped / _POLICY)
    return shipped


def _installed(monkeypatch: pytest.MonkeyPatch, shipped: Path) -> None:
    """Resolve the resource root and its format policy under `shipped`, as an installed runtime.

    Every module that may resolve the policy gets the resolver, readers that resolved it
    themselves before this Change included; other resources keep their source resolution.
    """

    def resolve(relative: str = "") -> Path:
        return (
            shipped / relative if str(relative) in {"", _POLICY} else canonical_resource(relative)
        )

    for module in (format_selection, inputs, formatting, staged_text):
        monkeypatch.setattr(module, "canonical_resource", resolve, raising=False)


def _readings(lane: Path) -> tuple[int, list[str], list[str], list[str]]:
    files = tuple(_FILES)
    return (
        format_ownership(lane, files)["unowned_file_count"],
        sorted(authored_text_files(lane, files)),
        sorted(authored_source_files(lane, paths=files)),
        sorted(item.path for item in prepare_source_format(lane)),
    )


def test_an_installed_runtime_reads_the_product_tree_as_a_source_runner_does(
    lane: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Every format policy reader takes the product tree's own file; the shipped one is absent."""
    _tree(lane, "ethos")
    source = _readings(lane)
    _installed(monkeypatch, _shipped(tmp_path, policy=False))

    assert _readings(lane) == source
    assert (source[0], "docs/new.md" in source[3]) == (0, True)
    check_staged_text(lane)
    assert format_selection.governing_policy(lane) == lane / _POLICY


@pytest.mark.parametrize("held", ["absent", "linked"])
def test_a_product_manifest_without_its_own_policy_file_takes_the_shipped_one(
    lane: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, held: str
) -> None:
    """A missing or linked policy file never makes the tree the product."""
    shipped = _shipped(tmp_path)
    _tree(lane, "ethos", policy=False)
    (lane / _POLICY).unlink(missing_ok=True)
    if held == "linked":
        (lane / _POLICY).parent.mkdir(parents=True, exist_ok=True)
        (lane / _POLICY).symlink_to(shipped / _POLICY)
    _installed(monkeypatch, shipped)

    assert format_selection.governing_root(lane) == shipped


def test_an_adopter_policy_with_other_tables_stays_a_refused_increment(
    lane: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A tree that builds another distribution keeps the carrier-only increment rule."""
    _tree(lane, "other-product")
    shipped = _shipped(tmp_path)
    _installed(monkeypatch, shipped)

    with pytest.raises(ValueError, match=f"format_selection_increment_invalid:{_POLICY}"):
        format_ownership(lane, tuple(_FILES))
    assert format_selection.governing_policy(lane) == shipped / _POLICY
