"""Default forge templates: one source, GitLab mirrors, provenance markers and choices."""

import subprocess
from typing import TYPE_CHECKING

import yaml

from ethos.repository.paradigm.gap import ParadigmGap
from ethos.repository.paradigm.templates import CHOOSER
from ethos.repository.paradigm.templates import ISSUE_KINDS
from ethos.repository.paradigm.templates import MARKDOWN_MARKER
from ethos.repository.paradigm.templates import PATHS
from ethos.repository.paradigm.templates import YAML_MARKER
from ethos.repository.paradigm.templates import chooser_text
from ethos.repository.paradigm.templates import github_form
from ethos.repository.paradigm.templates import gitlab_mirror
from ethos.repository.paradigm.templates import shipped_text
from tests.support.paradigm import CONFORMING
from tests.support.paradigm import paradigm_report
from tests.support.paradigm import repair_plan

if TYPE_CHECKING:
    from pathlib import Path

_BINDING = ".ethos/release.toml"
_GITHUB = (
    '[[publication.peers]]\nid = "github"\nprovider = "github"\ngit_remote = "github"\n'
    'capabilities = ["publication"]\n\n'
)
_GITLAB = (
    '[[publication.peers]]\nid = "gitlab"\nprovider = "gitlab"\ngit_remote = "gitlab"\n'
    'capabilities = ["publication"]\n\n'
)
_RELEASE = '[protected_refs]\ntags = ["v*"]\n\n' + _GITHUB + _GITLAB
_WEB = "https://github.com/sample/repo"


def _root(root: Path) -> Path:
    """Give the temporary repository a github remote so the chooser links name it."""
    if not (root / ".git").exists():
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        subprocess.run(
            ["git", "-C", str(root), "remote", "add", "github", f"{_WEB}.git"], check=True
        )
    return root


def _plan(root: Path, files: dict[str, str]):
    """Plan the repairs of the conforming tree with the release binding and files."""
    _root(root)
    return repair_plan(root, {_BINDING: _RELEASE, **files})


def _gaps(root: Path, files: dict[str, str]) -> list[ParadigmGap]:
    _root(root)
    report = paradigm_report(root, {**CONFORMING, _BINDING: _RELEASE, **files})
    return [ParadigmGap(**gap) for gap in report["gaps"] if gap["obligation"] == "forge-templates"]


def _shipped() -> dict[str, str]:
    files = {CHOOSER: chooser_text(_WEB)}
    for forge, paths in PATHS.items():
        for kind, path in paths.items():
            files[path] = shipped_text(forge, kind)
    return files


def test_both_forge_peers_expect_every_default_file(tmp_path: Path) -> None:
    """A repository with both peers has no gap when every default file holds the shipped text."""
    assert _gaps(tmp_path, _shipped()) == []


def test_one_forge_peer_expects_only_that_forge(tmp_path: Path) -> None:
    """A GitLab-only repository reports no gap for absent GitHub files."""
    files = {path: text for path, text in _shipped().items() if path.startswith(".gitlab/")}
    release = '[protected_refs]\ntags = ["v*"]\n\n' + _GITLAB
    _root(tmp_path)
    report = paradigm_report(tmp_path, {**CONFORMING, _BINDING: release, **files})
    gaps = [gap for gap in report["gaps"] if gap["obligation"] == "forge-templates"]
    assert gaps == []
    assert all(not gap["carrier"].startswith(".github/") for gap in gaps)


def test_no_forge_peer_expects_no_template(tmp_path: Path) -> None:
    """A repository with no publication peer expects no template file."""
    _root(tmp_path)
    report = paradigm_report(tmp_path, CONFORMING)
    assert [gap for gap in report["gaps"] if gap["obligation"] == "forge-templates"] == []


def test_default_issue_forms_declare_no_labels() -> None:
    """The shipped issue forms carry no labels key."""
    for kind in ISSUE_KINDS.values():
        form = yaml.safe_load(github_form(kind).split("\n", 1)[1])
        assert "labels" not in form


def test_gitlab_mirror_matches_the_form_headings_hints_and_checks() -> None:
    """GitLab headings are the form's labels in order; hints are comments; required checks items."""
    for kind in ISSUE_KINDS.values():
        form = yaml.safe_load(github_form(kind).split("\n", 1)[1])
        mirror = gitlab_mirror(kind)
        headings = [line[3:] for line in mirror.split("\n") if line.startswith("## ")]
        labels = [
            item["attributes"]["label"] for item in form["body"] if "label" in item["attributes"]
        ]
        assert headings == labels
        for item in form["body"]:
            hint = item["attributes"].get("description")
            if hint:
                assert f"<!-- {hint} -->" in mirror
            if item["type"] == "checkboxes":
                for option in item["attributes"]["options"]:
                    if option["required"]:
                        assert f"- [ ] {option['label']}" in mirror


def test_change_template_is_one_text_on_both_forges() -> None:
    """The pull request and merge request templates hold the same Markdown text."""
    files = _shipped()
    assert files[PATHS["github"]["change"]] == files[PATHS["gitlab"]["change"]]
    assert files[PATHS["github"]["change"]].startswith(MARKDOWN_MARKER + "\n")


def test_chooser_is_github_only() -> None:
    """config.yml is expected on GitHub and no chooser file exists on GitLab."""
    files = _shipped()
    assert files[CHOOSER].startswith(YAML_MARKER + "\n")
    assert "blank_issues_enabled: false" in files[CHOOSER]
    assert "/security/advisories/new" in files[CHOOSER]
    assert "/discussions" in files[CHOOSER]
    assert not any(
        path.startswith(".gitlab/") and "config" in path for path in PATHS["gitlab"].values()
    )


def test_missing_default_file_is_reported_and_restored(tmp_path: Path) -> None:
    """A missing default is reported and the repair writes the shipped default with its marker."""
    path = PATHS["github"]["bug"]
    files = _shipped()
    files.pop(path)
    gaps = _gaps(tmp_path, files)
    assert [gap.carrier for gap in gaps] == [path]
    assert gaps[0].required_gap.startswith("repository_paradigm_forge_templates:")
    plan, _files = _plan(tmp_path, {**_shipped(), path: None})
    edits = {edit.path: edit for edit in plan.edits}
    assert edits[path].after == _shipped()[path]
    assert edits[path].before is None


def test_altered_marked_default_is_restored(tmp_path: Path) -> None:
    """A marked default differing from the shipped one is reported and restored."""
    path = PATHS["gitlab"]["task"]
    files = _shipped()
    files[path] = files[path] + "\nextra\n"
    gaps = _gaps(tmp_path, files)
    assert [gap.carrier for gap in gaps] == [path]
    plan, _files = _plan(tmp_path, files)
    edits = {edit.path: edit for edit in plan.edits}
    assert edits[path].after == _shipped()[path]


def test_unmarked_file_is_the_repositorys_own(tmp_path: Path) -> None:
    """A file at a default path without the marker is never overwritten and reports no gap."""
    path = PATHS["github"]["feature"]
    files = _shipped()
    files[path] = "# Our own feature template\n"
    gaps = _gaps(tmp_path, files)
    assert gaps == []
    plan, _files = _plan(tmp_path, files)
    assert path not in {edit.path for edit in plan.edits}


def test_own_kind_is_never_written(tmp_path: Path) -> None:
    """A kind declared own reports no gap and writes no file."""
    files = _shipped()
    files[".ethos/templates.toml"] = 'bug = "own"\n'
    path = PATHS["github"]["bug"]
    files.pop(path)
    gaps = _gaps(tmp_path, files)
    assert all(gap.carrier != path for gap in gaps)


def test_none_kind_removes_a_marked_default(tmp_path: Path) -> None:
    """A kind declared none reports a gap for a marked default and the repair removes it."""
    files = _shipped()
    files[".ethos/templates.toml"] = 'feature = "none"\n'
    gaps = _gaps(tmp_path, files)
    carriers = {gap.carrier for gap in gaps}
    assert carriers == {PATHS["github"]["feature"], PATHS["gitlab"]["feature"]}
    plan, _files = _plan(tmp_path, files)
    edits = {edit.path: edit for edit in plan.edits}
    assert edits[PATHS["github"]["feature"]].after is None
    assert edits[PATHS["gitlab"]["feature"]].after is None


def test_undeclared_kind_is_default_and_unmarked_file_is_own(tmp_path: Path) -> None:
    """An undeclared kind is default; an unmarked file at its path is read as own."""
    files = _shipped()
    files[".ethos/templates.toml"] = ""
    path = PATHS["gitlab"]["bug"]
    files[path] = "our own bug template\n"
    assert _gaps(tmp_path, files) == []
