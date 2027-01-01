"""Default forge templates: one source, GitLab mirrors, provenance markers and choices."""

from typing import TYPE_CHECKING

import yaml

from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.paradigm.gap import ParadigmGap
from ethos.repository.paradigm.repair import paradigm_repair_plan
from ethos.repository.paradigm.templates import CHOOSER
from ethos.repository.paradigm.templates import ISSUE_KINDS
from ethos.repository.paradigm.templates import MARKDOWN_MARKER
from ethos.repository.paradigm.templates import PATHS
from ethos.repository.paradigm.templates import YAML_MARKER
from ethos.repository.paradigm.templates import chooser_text
from ethos.repository.paradigm.templates import forge_template_handler
from ethos.repository.paradigm.templates import github_form
from ethos.repository.paradigm.templates import gitlab_mirror
from ethos.repository.paradigm.templates import shipped_text
from tests.support.governed_repository import git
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
        git(root, "init", "-q")
        git(root, "remote", "add", "github", f"{_WEB}.git")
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
    assert not any(".github/" in item for item in report["reported_gaps"])
    assert gaps == []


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
    files[".ethos/templates.toml"] = '[templates]\nbug = "own"\n'
    path = PATHS["github"]["bug"]
    files.pop(path)
    gaps = _gaps(tmp_path, files)
    assert all(gap.carrier != path for gap in gaps)
    plan, _files = _plan(tmp_path, files)
    assert path not in {edit.path for edit in plan.edits}


def test_none_kind_removes_a_marked_default(tmp_path: Path) -> None:
    """A kind declared none reports a gap for a marked default and the repair removes it."""
    files = _shipped()
    files[".ethos/templates.toml"] = '[templates]\nfeature = "none"\n'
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


def test_choice_outside_the_templates_table_is_reported(tmp_path: Path) -> None:
    """A top-level key is not a kind choice: it is reported and the kinds stay default."""
    files = _shipped()
    files[".ethos/templates.toml"] = 'bug = "own"\n'
    path = PATHS["github"]["bug"]
    files.pop(path)
    gaps = _gaps(tmp_path, files)
    assert ".ethos/templates.toml:bug" in {gap.carrier for gap in gaps}
    assert path in {gap.carrier for gap in gaps}


def test_a_marked_default_with_a_byte_order_mark_converges_after_repair(
    tmp_path: Path,
) -> None:
    """A byte-order mark neither hides the marker nor keeps a restored default reported."""
    path = PATHS["github"]["task"]
    files = _shipped()
    files[path] = "\ufeff" + files[path] + "\nextra\n"
    gaps = _gaps(tmp_path, files)
    assert [gap.carrier for gap in gaps] == [path]
    plan, _planned = _plan(tmp_path, files)
    after = {edit.path: edit.after for edit in plan.edits}
    assert after == {path: "\ufeff" + _shipped()[path]}
    assert _gaps(tmp_path, {**files, path: after[path]}) == []


def test_a_marker_of_another_version_is_the_repositorys_own(tmp_path: Path) -> None:
    """Only the current marker marks a default; another version's marker is the repository's own."""
    files = _shipped()
    for path, marker, other in (
        (PATHS["github"]["bug"], YAML_MARKER, "# ethos:template default v2"),
        (PATHS["gitlab"]["bug"], MARKDOWN_MARKER, "<!-- ethos:template default v2 -->"),
    ):
        files[path] = files[path].replace(marker, other, 1)
        assert files[path].startswith(other + "\n")
    assert _gaps(tmp_path, files) == []
    plan, _planned = _plan(tmp_path, files)
    assert plan.edits == ()


def test_an_untracked_marked_default_with_choice_none_is_removed(tmp_path: Path) -> None:
    """A marked default on disk but untracked is reported and removed when its kind is none."""
    path = PATHS["github"]["feature"]
    files = _shipped()
    files.pop(path)
    files[".ethos/templates.toml"] = '[templates]\nfeature = "none"\n'
    _root(tmp_path)
    report = paradigm_report(
        tmp_path,
        {**CONFORMING, _BINDING: _RELEASE, **files, path: _shipped()[path]},
        untracked=(path,),
    )
    gaps = [ParadigmGap(**gap) for gap in report["gaps"] if gap["obligation"] == "forge-templates"]
    assert {gap.carrier for gap in gaps} == {PATHS["github"]["feature"], PATHS["gitlab"]["feature"]}
    assert all(gap.repair.endswith("it is a marked default and feature is none") for gap in gaps)
    plan = paradigm_repair_plan(tmp_path, gaps, tracked=frozenset(files))
    assert {edit.path: edit.after for edit in plan.edits} == {gap.carrier: None for gap in gaps}


def test_a_non_utf8_templates_binding_is_a_gap(tmp_path: Path) -> None:
    """A tracked templates.toml that is not UTF-8 text is reported, not read as empty."""
    binding = ".ethos/templates.toml"
    files = _shipped()
    files[binding] = ""
    _root(tmp_path)
    (tmp_path / binding).parent.mkdir(parents=True, exist_ok=True)
    (tmp_path / binding).write_bytes(b"\xff\xfe not utf-8")
    report = paradigm_report(
        tmp_path, {**CONFORMING, _BINDING: _RELEASE, **files}, missing=(binding,)
    )
    gaps = [ParadigmGap(**gap) for gap in report["gaps"] if gap["obligation"] == "forge-templates"]
    assert [(gap.carrier, gap.repair) for gap in gaps] == [
        (binding, f"make {binding} a UTF-8 text file, or remove it")
    ]


def test_an_untracked_unmarked_file_is_the_repositorys_own(tmp_path: Path) -> None:
    """An unmarked file on disk at a default path is the repository's own, tracked or not."""
    path = PATHS["github"]["feature"]
    files = _shipped()
    files.pop(path)
    _root(tmp_path)
    report = paradigm_report(
        tmp_path,
        {**CONFORMING, _BINDING: _RELEASE, **files, path: "untracked, unmarked\n"},
        untracked=(path,),
    )
    gaps = [gap for gap in report["gaps"] if gap["obligation"] == "forge-templates"]
    assert gaps == []


def test_an_untracked_marked_default_equal_to_the_shipped_text_asks_to_track(
    tmp_path: Path,
) -> None:
    """A shipped default on disk but untracked is a report-only gap naming the track step."""
    path = PATHS["github"]["feature"]
    files = _shipped()
    files.pop(path)
    _root(tmp_path)
    report = paradigm_report(
        tmp_path,
        {**CONFORMING, _BINDING: _RELEASE, **files, path: _shipped()[path]},
        untracked=(path,),
    )
    gaps = [ParadigmGap(**gap) for gap in report["gaps"] if gap["obligation"] == "forge-templates"]
    assert [(gap.carrier, gap.repair) for gap in gaps] == [
        (path, f"track {path}; the shipped default is untracked")
    ]
    plan = paradigm_repair_plan(tmp_path, gaps, tracked=frozenset(files))
    assert plan.edits == ()
    assert [gap.carrier for gap in plan.report_only] == [path]


def test_a_non_utf8_file_at_a_default_path_is_a_gap(tmp_path: Path) -> None:
    """A file that is not UTF-8 yields a gap instead of stopping the report."""
    path = PATHS["github"]["task"]
    files = _shipped()
    _root(tmp_path)
    (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
    (tmp_path / path).write_bytes(b"\xff\xfe not utf-8")
    report = paradigm_report(tmp_path, {**CONFORMING, _BINDING: _RELEASE, **files}, missing=(path,))
    gaps = [ParadigmGap(**gap) for gap in report["gaps"] if gap["obligation"] == "forge-templates"]
    assert [gap.carrier for gap in gaps] == [path]


def test_a_release_binding_with_a_byte_order_mark_gives_the_same_chooser(tmp_path: Path) -> None:
    """The report and the repair read the release binding alike, with or without a BOM."""
    files = _shipped()
    files[_BINDING] = "\ufeff" + _RELEASE
    path = CHOOSER
    files.pop(path)
    plan, _files = _plan(tmp_path, files)
    assert {edit.path: edit.after for edit in plan.edits} == {path: chooser_text(_WEB)}


def test_a_non_string_peer_id_is_no_forge(tmp_path: Path) -> None:
    """A malformed peer id is not a forge, and does not stop the report."""
    files = _shipped()
    files[_BINDING] = '[protected_refs]\ntags = ["v*"]\n\n[[publication.peers]]\nid = ["github"]\n'
    gaps = _gaps(tmp_path, files)
    assert gaps == []


def test_a_github_remote_on_another_host_gives_the_home_page(tmp_path: Path) -> None:
    """Only a GitHub ssh remote becomes a repository URL; another host is the home page."""
    files = _shipped()
    files.pop(CHOOSER)
    _root(tmp_path)
    git(tmp_path, "remote", "set-url", "github", "git@" + "gitlab.com:org/repo.git")
    plan, _files = _plan(tmp_path, files)
    assert {edit.path: edit.after for edit in plan.edits} == {
        CHOOSER: chooser_text("https://github.com")
    }


def test_handler_does_not_touch_an_unmarked_file(tmp_path: Path) -> None:
    """A marked default replaced by an unmarked file is left alone by the repair."""
    path = PATHS["github"]["feature"]
    files = _shipped()
    files[".ethos/templates.toml"] = '[templates]\nfeature = "none"\n'
    plan, _files = _plan(tmp_path, files)
    edits = {edit.path: edit for edit in plan.edits}
    assert edits[path].after is None
    handler = forge_template_handler(tmp_path, frozenset(files))
    gap = ParadigmGap(
        "forge-templates", path, f"remove {path}; it is a marked default and feature is none"
    )
    paradigm = load_repository_paradigm()
    assert handler(paradigm, gap, "our own template\n") is None
    assert handler(paradigm, gap, files[path]) == (None, "")


_UNREADABLE_PEER = (
    '[[publication.peers]]\nid = "gitlab"\ngit_remote = "upstream"\nmatrix = [\n  ["a"],\n]\n'
)


def test_a_peer_block_release_binding_still_plans_the_gitlab_defaults(tmp_path: Path) -> None:
    """A binding that needs judgment keeps its gap; its readable peer's defaults are planned."""
    files = _shipped()
    for path in PATHS["gitlab"].values():
        files.pop(path)
    files[_BINDING] = _UNREADABLE_PEER
    plan, _files = _plan(tmp_path, files)
    assert {edit.path: edit.after for edit in plan.edits} == _GITLAB_MIRRORS
    assert all(edit.before is None for edit in plan.edits)
    assert any(gap.carrier.startswith(".ethos/release.toml") for gap in plan.report_only)


def test_a_github_remote_with_irregular_shape_gives_the_home_page(tmp_path: Path) -> None:
    """A github remote with a query, fragment, user or extra path is the home page."""
    for remote in (
        "https://github.com/org/repo?x=1",
        "https://github.com/org/repo#top",
        "https://u@github.com/org/repo",
        "https://github.com/org/repo/tree",
    ):
        files = _shipped()
        files.pop(CHOOSER)
        _root(tmp_path)
        git(tmp_path, "remote", "set-url", "github", remote)
        plan, _files = _plan(tmp_path, files)
        assert {edit.path: edit.after for edit in plan.edits} == {
            CHOOSER: chooser_text("https://github.com")
        }
    git(tmp_path, "remote", "set-url", "github", "https://github.com/org/repo.git/")
    plan, _files = _plan(tmp_path, files)
    assert {edit.path: edit.after for edit in plan.edits} == {
        CHOOSER: chooser_text("https://github.com/org/repo")
    }


_GITLAB_MIRRORS = {
    ".gitlab/issue_templates/bug.md": (
        "<!-- ethos:template default v1 -->\n"
        "\n"
        "<!-- Do not report security vulnerabilities here; follow SECURITY.md and report "
        "privately. Search existing issues before opening a new one. -->\n"
        "\n"
        "## What happened\n"
        "\n"
        "<!-- Describe the problem in one or two sentences. -->\n"
        "\n"
        "## Steps to reproduce\n"
        "\n"
        "<!-- The smallest sequence that shows the problem. -->\n"
        "\n"
        "## Expected\n"
        "\n"
        "<!-- What you expected to happen. -->\n"
        "\n"
        "## Actual / logs\n"
        "\n"
        "<!-- What happened instead; paste error output or logs. -->\n"
        "\n"
        "## Version\n"
        "\n"
        "<!-- The release or commit you ran. -->\n"
        "\n"
        "## Environment\n"
        "\n"
        "<!-- Operating system, runtime and any relevant tool versions. -->\n"
        "\n"
        "## Checklist\n"
        "\n"
        "- [ ] I searched existing issues\n"
    ),
    ".gitlab/issue_templates/feature.md": (
        "<!-- ethos:template default v1 -->\n"
        "\n"
        "<!-- Describe the problem before the solution. -->\n"
        "\n"
        "## Problem / use case\n"
        "\n"
        "<!-- What you are trying to do and why the current behavior falls short. -->\n"
        "\n"
        "## Proposed solution\n"
        "\n"
        "<!-- What you would like to happen. -->\n"
        "\n"
        "## Alternatives considered\n"
        "\n"
        "<!-- Other ways you considered or tried. -->\n"
        "\n"
        "## Prior discussion link\n"
        "\n"
        "<!-- A link to any earlier issue or discussion. -->\n"
    ),
    ".gitlab/issue_templates/task.md": (
        "<!-- ethos:template default v1 -->\n"
        "\n"
        "<!-- State the goal and how completion is checked. -->\n"
        "\n"
        "## Goal\n"
        "\n"
        "<!-- What should be true when this task is done. -->\n"
        "\n"
        "## Scope / acceptance\n"
        "\n"
        "<!-- What is in scope, and how completion is checked. -->\n"
        "\n"
        "## Notes\n"
        "\n"
        "<!-- Anything else a reader needs. -->\n"
    ),
    ".gitlab/merge_request_templates/default.md": (
        "<!-- ethos:template default v1 -->\n"
        "## What and why\n"
        "\n"
        "<!-- What changes, and the problem it solves. -->\n"
        "\n"
        "## Related issue\n"
        "\n"
        'Closes #<!-- issue number, or "N/A" -->\n'
        "\n"
        "## How was this tested\n"
        "\n"
        '<!-- Commands run and their result; "not run" is fine if explained. -->\n'
        "\n"
        "## Breaking change / user-facing note\n"
        "\n"
        '<!-- "None", or what breaks and what users must do. -->\n'
        "\n"
        "## AI disclosure\n"
        "\n"
        "<!-- Did you use an AI tool for code or description? Say which and for what.\n"
        "     The author remains responsible for all changes. -->\n"
        "\n"
        "- [ ] Tests added or updated (or not applicable)\n"
        "- [ ] Docs updated (or not applicable)\n"
    ),
}
