"""Deterministic repairs derived from repository paradigm gaps."""

from typing import TYPE_CHECKING

import pytest
import tomli_w

from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.paradigm.gap import ParadigmGap
from ethos.repository.paradigm.repair import paradigm_repair_plan
from ethos.repository.paradigm.repair import set_toml_value
from ethos.repository.release.changelog import new_changelog
from tests.support.paradigm import CONFORMING
from tests.support.paradigm import paradigm_report

if TYPE_CHECKING:
    from pathlib import Path

    from ethos.repository.paradigm.repair import RepairPlan

_RELEASE = (
    '[[publication.peers]]\nid = "gitlab"\nprovider = "gitlab"\ngit_remote = "origin"\n'
    'capabilities = ["repository"]\n\n'
    '[[publication.peers]]\nid = "github"\nprovider = "github"\n'
)
_PRETTIER = ".config/checks/prettier/prettier.toml"
_TAPLO = ".config/checks/taplo/taplo.toml"
_EDITOR_DEFAULTS = "[*]\ncharset = utf-8\nend_of_line = lf\ninsert_final_newline = true\n"
_WORKSPACE = ".ethos/workspace.toml"
_PAGE = "docs/page.md"
_SCOPES = '[commit_policy]\nscopes = ["cli"]\n'
_OWN_GRAMMAR = "[commit_policy]\nsubject_pattern = '^(feat|fix): .+'\n"
_MULTI_LINE_WIDTH = 'printWidth = [\n  80,\n]\nproseWrap = "preserve"\n'
_INLINE_PACKAGE = f'package = {{ name = "root" }}\n\n{_SCOPES}'


def _plan(root: Path, changes: dict[str, str | None]) -> tuple[RepairPlan, dict]:
    """Write the conforming tree with changes, None removing a carrier, then plan its repairs."""
    merged = {**CONFORMING, **changes}
    files = {path: text for path, text in merged.items() if text is not None}
    gaps = [ParadigmGap(**gap) for gap in paradigm_report(root, files)["gaps"]]
    return paradigm_repair_plan(root, gaps), files


def _apply(root: Path, plan: RepairPlan, files: dict[str, str], prefix: str = "") -> list[str]:
    """Write the planned edits, deleting removed carriers, and return the gaps left by prefix."""
    repaired = dict(files)
    for edit in plan.edits:
        if edit.after is None:
            repaired.pop(edit.path)
            (root / edit.path).unlink()
        else:
            repaired[edit.path] = edit.after
    gaps = paradigm_report(root, repaired)["required_gaps"]
    return [gap for gap in gaps if gap.startswith(prefix)]


def test_conforming_tree_plans_nothing(tmp_path: Path) -> None:
    """A conforming repository has neither an edit nor a report-only gap."""
    plan, _ = _plan(tmp_path, {})
    assert plan.edits == plan.repaired == plan.actions == plan.report_only == ()


def test_missing_normalization_carriers_are_created(tmp_path: Path) -> None:
    """Both normalization carriers are created with the shared rule and defaults."""
    plan, files = _plan(tmp_path, {".gitattributes": None, ".editorconfig": None})
    edits = {edit.path: edit for edit in plan.edits}
    assert edits[".gitattributes"].before is None
    assert edits[".gitattributes"].after == "* text=auto eol=lf\n"
    assert edits[".editorconfig"].after.startswith("root = true\n\n[*]\n")
    assert _apply(tmp_path, plan, files) == []


def test_missing_formatter_carriers_stay_absent(tmp_path: Path) -> None:
    """The shipped settings are the formatters' baseline, so repair writes no formatter carrier."""
    plan, files = _plan(tmp_path, {_TAPLO: None, _PRETTIER: None})
    assert {_TAPLO, _PRETTIER}.isdisjoint(edit.path for edit in plan.edits)
    assert _apply(tmp_path, plan, files) == []


# Each repair edits or removes one carrier and leaves the repaired tree conforming.
_REPAIRS = {
    # The shared rule becomes the last catch-all pattern and earlier lines stay.
    "gitattributes-overridden": (
        ".gitattributes",
        "*.png binary\n* -text\n\n",
        "*.png binary\n* -text\n* text=auto eol=lf\n",
    ),
    "gitattributes-empty": (".gitattributes", "", "* text=auto eol=lf\n"),
    # The shared defaults land in [*], ahead of narrower sections that may refine them.
    "editorconfig-wrong-default": (
        ".editorconfig",
        "root = true\n\n[*]\ncharset = latin1\n\n[*.py]\nindent_size = 4\n",
        f"root = true\n\n{_EDITOR_DEFAULTS}\n[*.py]\nindent_size = 4\n",
    ),
    "editorconfig-narrower-only": (
        ".editorconfig",
        "root = true\n\n[*.py]\nindent_size = 4\n",
        f"root = true\n\n{_EDITOR_DEFAULTS}\n[*.py]\nindent_size = 4\n",
    ),
    "editorconfig-root": (".editorconfig", "root = true\n", f"root = true\n\n{_EDITOR_DEFAULTS}"),
    "editorconfig-blank": (".editorconfig", "\n", f"root = true\n\n{_EDITOR_DEFAULTS}"),
    # A wrong or missing setting is set without disturbing comments or other keys.
    "prettier-width": (
        _PRETTIER,
        '# shared width\nprintWidth = 80\nproseWrap = "preserve"\n',
        '# shared width\nprintWidth = 100\nproseWrap = "preserve"\n',
    ),
    "ruff-target": (
        ".config/checks/ruff/ruff.toml",
        "line-length = 100\n\n[lint]\nselect = []\n",
        'line-length = 100\ntarget-version = "py312"\n\n[lint]\nselect = []\n',
    ),
    "taplo-width": (
        _TAPLO,
        "[formatting]\nalign_entries = false\n\n[schema]\nenabled = false\n",
        "[formatting]\nalign_entries = false\ncolumn_width = 100\n\n[schema]\nenabled = false\n",
    ),
    "taplo-table": (
        _TAPLO,
        'include = ["**/*.toml"]\n',
        'include = ["**/*.toml"]\n\n[formatting]\ncolumn_width = 100\n',
    ),
    # The <!-- and --> lines go; the front matter and the body keep every byte.
    "front-matter-wrapped": (
        "docs/guide.md",
        "<!--\n---\nsubject: sample:guide\n---\n-->\n\n# Guide\n",
        "---\nsubject: sample:guide\n---\n\n# Guide\n",
    ),
    # The default mirror needs no declaration, so a binding that held only it goes.
    "independent-mirror": (
        _WORKSPACE,
        '# Branch roles.\n[branch_roles]\nrelease_mirror = "independent"\n',
        None,
    ),
    # Every header of an unread table goes; a binding left with nothing is removed.
    "legacy-schema": (
        _WORKSPACE,
        (
            '[workspace]\nmode = "monorepo"\n\n[packages.root]\npath = "."\n\n'
            '# Core.\n[packages.core]\npath = "packages/core"\n'
        ),
        None,
    ),
    # Either signing field goes; a binding left with nothing to declare is removed.
    "signature-alone": (
        _WORKSPACE,
        '# Signed commits.\n[commit_policy]\nsigning_required = false\nsigning_format = "ssh"\n',
        None,
    ),
    # The scopes the binding restricts stay with their table.
    "signature-beside-scopes": (
        _WORKSPACE,
        '[commit_policy]\nscopes = ["cli"]\nsigning_required = true\nsigning_format = "ssh"\n',
        _SCOPES,
    ),
    # A departing state moves to the lifecycle value, and so does the visible claim repeating it.
    "state-departed": (
        _PAGE,
        (
            "---\nsubject: sample:page\nrole: reference\nstate: active\nrelations: {}\n---\n\n"
            "# Page\n\nStatus: active.\n"
        ),
        (
            "---\nsubject: sample:page\nrole: reference\nstate: canonical\nrelations: {}\n---\n\n"
            "# Page\n\nStatus: canonical.\n"
        ),
    ),
    # A state that records history takes the lifecycle state that closed it.
    "state-departed-history": (
        _PAGE,
        (
            "---\nsubject: sample:page\nrole: history\nstate: superseded\nrelations: {}\n---\n\n"
            "# Page\n\nStatus: historical and superseded.\n"
        ),
        (
            "---\nsubject: sample:page\nrole: history\nstate: archived\nrelations: {}\n---\n\n"
            "# Page\n\nStatus: historical and superseded.\n"
        ),
    ),
    # A qualifier after the state word is the page's own and stays.
    "state-departed-qualified": (
        _PAGE,
        (
            "---\nsubject: sample:page\nrole: reference\nstate: active\nrelations: {}\n---\n\n"
            "# Page\n\nStatus: active projection.\n"
        ),
        (
            "---\nsubject: sample:page\nrole: reference\nstate: canonical\nrelations: {}\n---\n\n"
            "# Page\n\nStatus: canonical projection.\n"
        ),
    ),
    # The retired relation alone leaves an empty mapping, never an empty key.
    "relation-departed-alone": (
        _PAGE,
        (
            "---\nsubject: sample:page\nrole: reference\nstate: canonical\n"
            "relations:\n  canonical_for: a scope\n---\n\n# Page\n"
        ),
        (
            "---\nsubject: sample:page\nrole: reference\nstate: canonical\nrelations: {}\n---\n\n"
            "# Page\n"
        ),
    ),
    # A nested key that happens to be named state belongs to its parent and is left alone.
    "state-nested-key": (
        _PAGE,
        (
            "---\nsubject: sample:page\nrole: reference\nrelations:\n  state: active\n"
            "state: active\n---\n\n# Page\n\nStatus: active.\n"
        ),
        (
            "---\nsubject: sample:page\nrole: reference\nrelations:\n  state: active\n"
            "state: canonical\n---\n\n# Page\n\nStatus: canonical.\n"
        ),
    ),
    # A block scalar owns its body, so removing the key removes the body with it.
    "relation-departed-block-scalar": (
        _PAGE,
        (
            "---\nsubject: sample:page\nrole: reference\nstate: canonical\n"
            "relations:\n  canonical_for: |\n    a scope\n    and its reason\n"
            "  current_owner: sample:page\n---\n\n# Page\n"
        ),
        (
            "---\nsubject: sample:page\nrole: reference\nstate: canonical\n"
            "relations:\n  current_owner: sample:page\n---\n\n# Page\n"
        ),
    ),
    # A comment beside the retired key is not a mapping, so the key states the empty one it means.
    "relation-departed-comment-only": (
        _PAGE,
        (
            "---\nsubject: sample:page\nrole: reference\nstate: canonical\n"
            "relations:\n  # note\n  canonical_for: a scope\n---\n\n# Page\n"
        ),
        (
            "---\nsubject: sample:page\nrole: reference\nstate: canonical\n"
            "relations: {}\n  # note\n---\n\n# Page\n"
        ),
    ),
    # A `canonical_for:` inside a sibling's block scalar is that key's text, never the key.
    "relation-departed-decoy": (
        _PAGE,
        (
            "---\nsubject: sample:page\nrole: reference\nstate: canonical\n"
            "relations:\n  notes: |\n    canonical_for: decoy\n  canonical_for: a scope\n"
            "---\n\n# Page\n"
        ),
        (
            "---\nsubject: sample:page\nrole: reference\nstate: canonical\n"
            "relations:\n  notes: |\n    canonical_for: decoy\n---\n\n# Page\n"
        ),
    ),
    # A quoted state is the same value, and its quoted spelling is replaced by the lifecycle one.
    "state-departed-quoted": (
        _PAGE,
        (
            '---\nsubject: sample:page\nrole: reference\nstate: "active"\nrelations: {}\n---\n\n'
            "# Page\n"
        ),
        (
            "---\nsubject: sample:page\nrole: reference\nstate: canonical\nrelations: {}\n---\n\n"
            "# Page\n"
        ),
    ),
    # Beside another relation, only the retired line goes and the rest stays as written.
    "relation-departed-beside": (
        _PAGE,
        (
            "---\nsubject: sample:page\nrole: reference\nstate: canonical\n"
            "relations:\n  current_owner: sample:page\n  canonical_for: a scope\n---\n\n# Page\n"
        ),
        (
            "---\nsubject: sample:page\nrole: reference\nstate: canonical\n"
            "relations:\n  current_owner: sample:page\n---\n\n# Page\n"
        ),
    ),
}


@pytest.mark.parametrize(("path", "before", "after"), _REPAIRS.values(), ids=_REPAIRS)
def test_a_deterministic_repair_edits_only_its_carrier(
    tmp_path: Path, path: str, before: str, after: str | None
) -> None:
    """The plan edits or removes the one carrier, and the repaired tree reports no gap."""
    plan, files = _plan(tmp_path, {path: before})
    assert [(edit.path, edit.after) for edit in plan.edits] == [(path, after)]
    assert _apply(tmp_path, plan, files) == []


def test_a_fenced_status_example_keeps_its_wording(tmp_path: Path) -> None:
    """An example that quotes the old vocabulary is the page's text, not its claim."""

    def page(state: str) -> str:
        return (
            f"---\nsubject: sample:page\nrole: reference\nstate: {state}\nrelations: {{}}\n---\n\n"
            f"# Page\n\nStatus: {state}.\n\n```yaml\nstate: active\nStatus: active\n```\n"
        )

    plan, files = _plan(tmp_path, {_PAGE: page("active")})
    assert [edit.after for edit in plan.edits] == [page("canonical")]
    assert _apply(tmp_path, plan, files) == []


def test_departures_report_without_blocking(tmp_path: Path) -> None:
    """A departing state and the retired relation are named apart from the required gaps."""
    text = (
        "---\nsubject: sample:page\nrole: reference\nstate: active\n"
        "relations:\n  canonical_for: a scope\n---\n\n# Page\n\nStatus: active.\n"
    )
    report = paradigm_report(tmp_path, {**CONFORMING, _PAGE: text})
    assert report["verdict"] == "pass"
    assert report["required_gaps"] == []
    assert report["reported_gaps"] == [
        f"repository_paradigm_document_state_departed:{_PAGE}",
        f"repository_paradigm_document_relation_departed:{_PAGE}",
    ]


def test_an_untracked_carrier_leaves_the_baseline_in_force(tmp_path: Path) -> None:
    """A carrier present on disk but untracked is no repository truth, so it is no gap to repair."""
    report = paradigm_report(tmp_path, CONFORMING, untracked=(_TAPLO,))
    plan = paradigm_repair_plan(tmp_path, [ParadigmGap(**gap) for gap in report["gaps"]])
    assert plan.edits == plan.actions == ()


_GUIDE = "docs/guide.md"
_OPEN_FRONT_MATTER = "<!--\n---\nsubject: sample:guide\n"
_UNWRAPPED_FRONT_MATTER = f"{_OPEN_FRONT_MATTER}---\n# Guide\n"
_UNREADABLE_PEER = (
    '[[publication.peers]]\nid = "gitlab"\ngit_remote = "upstream"\nmatrix = [\n  ["a"],\n]\n'
)
_LEGACY_ROLE_FIELD = f"{_WORKSPACE}:branch_roles.accepted_branch"
_LEGACY_ROLE = '[branch_roles]\naccepted_branch = "accepted/x"\n'
_JUDGMENT = {
    # A multi-line value would break the document.
    "multi-line-setting": (_PRETTIER, _MULTI_LINE_WIDTH, "carrier", f"{_PRETTIER}:printWidth"),
    # A document without a complete comment-wrapped block needs a written front matter.
    "front-matter-absent": (_GUIDE, "# Guide\n", "obligation", "front-matter"),
    "front-matter-open": (_GUIDE, _OPEN_FRONT_MATTER, "obligation", "front-matter"),
    "front-matter-unwrapped": (_GUIDE, _UNWRAPPED_FRONT_MATTER, "obligation", "front-matter"),
    # A block whose lines start like a table cannot be edited without guessing its end.
    "peer-block": (".ethos/release.toml", _UNREADABLE_PEER, "obligation", "peer-remote"),
    # A legacy name is still the ref closeout renames.
    "legacy-role-name": (_WORKSPACE, _LEGACY_ROLE, "carrier", _LEGACY_ROLE_FIELD),
    # A grammar of the repository's own needs judgment.
    "repository-commit-grammar": (_WORKSPACE, _OWN_GRAMMAR, "obligation", "commit-grammar"),
    # Only whole table blocks are deleted; an inline declaration keeps its gap.
    "inline-workspace-value": (_WORKSPACE, _INLINE_PACKAGE, "obligation", "workspace-binding"),
}


@pytest.mark.parametrize(("path", "text", "field", "expected"), _JUDGMENT.values(), ids=_JUDGMENT)
def test_a_carrier_that_needs_judgment_stays_report_only(
    tmp_path: Path, path: str, text: str, field: str, expected: str
) -> None:
    """A carrier the plan cannot rewrite without guessing keeps its gap and canonical repair."""
    plan, _ = _plan(tmp_path, {path: text})
    assert plan.edits == ()
    assert [getattr(gap, field) for gap in plan.report_only] == [expected]


def test_a_peer_remote_is_named_after_its_peer(tmp_path: Path) -> None:
    """The peer's git_remote changes and the local rename is the next action, not an effect."""
    plan, files = _plan(tmp_path, {".ethos/release.toml": _RELEASE, "VERSION": "1.0.0\n"})
    release = next(edit for edit in plan.edits if edit.path == ".ethos/release.toml")
    assert 'id = "gitlab"\nprovider = "gitlab"\ngit_remote = "gitlab"\n' in release.after
    assert 'id = "github"\ngit_remote = "github"\nprovider = "github"\n' in release.after
    assert plan.actions == ("git remote rename origin gitlab",)
    assert not _apply(tmp_path, plan, files, "repository_paradigm_peer_remote")


def test_gaps_without_a_deterministic_repair_stay_report_only(tmp_path: Path) -> None:
    """A gap that needs judgment, or a carrier the plan cannot read, keeps its repair text."""
    (tmp_path / ".gitattributes").write_bytes(b"\xff\xfe")
    gaps = [
        ParadigmGap("code-size", "src/sample/module.py", "split it"),
        ParadigmGap("text-normalization", ".gitattributes", "declare it"),
        ParadigmGap("formatter-setting", ".config/checks/eslint/eslint.config.mjs", "set it"),
        ParadigmGap("formatter-setting", ".config/checks/unknown/unknown.toml", "set it"),
        ParadigmGap("peer-remote", ".ethos/release.toml:publication.peers.absent", "rename it"),
    ]
    plan = paradigm_repair_plan(tmp_path, gaps)
    assert plan.edits == plan.repaired == plan.actions == ()
    assert plan.report_only == tuple(gaps)


def _workspace_plan(root: Path, workspace: str, gaps: list[ParadigmGap]) -> RepairPlan:
    """Plan repairs for the given gaps over one workspace binding."""
    (root / ".ethos").mkdir()
    (root / _WORKSPACE).write_text(workspace, encoding="utf-8")
    return paradigm_repair_plan(root, gaps)


def test_restated_standard_role_names_are_deleted(tmp_path: Path) -> None:
    """Standard role names go; the fields the paradigm leaves open and every comment stay."""
    workspace = (
        '# The native train.\n[branch_roles]\nrelease_branch = "main"\n'
        'accepted_branch = "dev"\nrelease_mirror = "accepted_ff"\n'
        'work_branch_prefix = "work/"\n\n[commit_policy]\nscopes = ["cli"]\n'
    )
    gaps = [
        ParadigmGap("branch-roles", f"{_WORKSPACE}:branch_roles.{role}", "remove it")
        for role in ("release_branch", "accepted_branch", "work_branch_prefix")
    ]
    plan = _workspace_plan(tmp_path, workspace, gaps)
    repaired = f'# The native train.\n[branch_roles]\nrelease_mirror = "accepted_ff"\n\n{_SCOPES}'
    assert [(edit.path, edit.after) for edit in plan.edits] == [(_WORKSPACE, repaired)]
    assert plan.repaired == tuple(gaps)


def test_a_restated_shared_commit_grammar_is_deleted(tmp_path: Path) -> None:
    """A subject pattern equal to the shared grammar goes, and the report no longer names it."""
    grammar = load_repository_paradigm().commit.subject_pattern()
    policy = {"commit_policy": {"subject_pattern": grammar}}
    plan, files = _plan(tmp_path, {_WORKSPACE: tomli_w.dumps(policy)})
    assert [(edit.path, edit.after) for edit in plan.edits] == [(_WORKSPACE, None)]
    assert not _apply(tmp_path, plan, files, "repository_paradigm_commit_grammar")


_NOTE = 'note = """\nrelease_branch = "x"\n"""\n'


@pytest.mark.parametrize(
    ("workspace", "field"),
    [
        ('[branch_roles]\nrelease_branch = "main"\nrelease_branch = "main"\n', "release_branch"),
        ('branch_roles.release_branch = "main"\n', "release_branch"),
        (f'[branch_roles]\n{_NOTE}release_branch = "main"\n', "release_branch"),
        # A gap that names a retired field the binding no longer declares plans no edit.
        ('[branch_roles]\nrelease_mirror = "independent"\n', "canonical_sibling_worktrees"),
    ],
    ids=["duplicate", "dotted", "in-a-string", "retired-field-absent"],
)
def test_a_standard_name_the_plan_cannot_isolate_stays_report_only(
    tmp_path: Path, workspace: str, field: str
) -> None:
    """A field that is not one plain line of its own table, beside other fields, keeps its gap."""
    gap = ParadigmGap("branch-roles", f"{_WORKSPACE}:branch_roles.{field}", "remove it")
    plan = _workspace_plan(tmp_path, workspace, [gap])
    assert plan.edits == ()
    assert plan.report_only == (gap,)


@pytest.mark.parametrize(
    "workspace",
    [
        '[branch_roles]\n"release\\u005fbranch" = "main"\n',
        '[branch_roles]\nrelease_branch = """\nmain"""\n',
    ],
)
def test_a_field_that_is_its_table_goes_with_the_table(tmp_path: Path, workspace: str) -> None:
    """Removing the only field removes its whole table block, however the field is written."""
    gap = ParadigmGap("branch-roles", f"{_WORKSPACE}:branch_roles.release_branch", "remove it")
    plan = _workspace_plan(tmp_path, workspace, [gap])
    assert [(edit.path, edit.after) for edit in plan.edits] == [(_WORKSPACE, None)]
    assert plan.repaired == (gap,)


_RELEASE_BINDING = ".ethos/release.toml"
_PUBLICATION = '[publication]\ntransport_tags = ["native-inputs-*"]\n'
_UPGRADE_FROM = '[release.upgrade_from]\n"0.1.0" = "checksum"\n'


@pytest.mark.parametrize(
    ("release", "repaired"),
    [
        (None, '[release]\nmirror = "accepted_ff"\n'),
        (_PUBLICATION, f'{_PUBLICATION}\n[release]\nmirror = "accepted_ff"\n'),
        (
            f'[release]\nversion_source = "VERSION"\n\n{_PUBLICATION}',
            f'[release]\nmirror = "accepted_ff"\n\n{_PUBLICATION}',
        ),
    ],
    ids=["no-release-binding", "no-release-table", "release-table"],
)
def test_an_accepted_mirror_moves_to_the_release_binding(
    tmp_path: Path, release: str | None, repaired: str
) -> None:
    """The mirror leaves the workspace with its emptied table and lands in `[release] mirror`."""
    workspace = (
        '[[package]]\nname = "root"\npath = "."\n\n'
        "# The native train keeps main release-facing.\n"
        f'[branch_roles]\nrelease_branch = "main"\nrelease_mirror = "accepted_ff"\n\n{_SCOPES}'
    )
    plan, files = _plan(tmp_path, {_WORKSPACE: workspace, _RELEASE_BINDING: release})
    edits = {edit.path: edit.after for edit in plan.edits}
    assert edits == {_WORKSPACE: _SCOPES, _RELEASE_BINDING: repaired}
    assert _apply(tmp_path, plan, files) == []


@pytest.mark.parametrize("value", ["true", "false"])
def test_the_retired_sibling_worktree_setting_is_deleted(tmp_path: Path, value: str) -> None:
    """No reader consults the setting, so either value goes and the report no longer names it."""
    workspace = (
        f"{_SCOPES}\n# Lanes live beside the repository.\n"
        f"[branch_roles]\ncanonical_sibling_worktrees = {value}\n"
    )
    plan, files = _plan(tmp_path, {_WORKSPACE: workspace})
    assert [(edit.path, edit.after) for edit in plan.edits] == [(_WORKSPACE, _SCOPES)]
    assert not _apply(tmp_path, plan, files, "repository_paradigm_branch_roles")


_RULES = ".ethos/rules.toml"
_PROFILES = '[profiles]\nactive = ["python"]\n'


@pytest.mark.parametrize(
    ("rules", "repaired"),
    [
        ('[formats]\nline_endings = "LF"\n\n[gates]\nproof = "ethos prove --json"\n', None),
        (f'{_PROFILES}\n[formats]\nline_endings = "LF"\n', _PROFILES),
    ],
    ids=["only-unread-tables", "beside-the-profiles"],
)
def test_an_unread_rules_table_is_deleted(tmp_path: Path, rules: str, repaired: str | None) -> None:
    """A rules table no reader consults goes, and a binding left with no table goes with it."""
    plan, files = _plan(tmp_path, {_RULES: rules})
    assert [(edit.path, edit.after) for edit in plan.edits] == [(_RULES, repaired)]
    assert not _apply(tmp_path, plan, files, "repository_paradigm_rules")


@pytest.mark.parametrize(
    ("rules", "unread"),
    [
        ('[artifacts]\ndurable_evidence_roots = ["evidence"]\n', []),
        ("[quality.code_size]\nlines = 400\n\n[quality.other]\nkept = 1\n", []),
        ('[paradigm.size]\ncode_effective_lines = 400\n\n[[rule]]\nid = "x"\n', []),
        ('formats = "TOML"\n', ["formats"]),
    ],
    ids=["record-binding", "restated-size", "read-tables", "bare-value"],
)
def test_a_rules_key_that_is_read_moves_or_is_bare_is_never_deleted(
    tmp_path: Path, rules: str, unread: list[str]
) -> None:
    """Read tables and tables with their own move keep them; a bare value is reported only."""
    plan, _ = _plan(tmp_path, {_RULES: rules})
    gaps = [*plan.repaired, *plan.report_only]
    named = [gap.carrier.rpartition(":")[2] for gap in gaps if gap.obligation == "rules-binding"]
    assert named == unread
    assert not [edit for edit in plan.edits if edit.path == _RULES and edit.after != rules]


@pytest.mark.parametrize(
    ("release", "repaired"),
    [
        ('[release]\nversion_source = "VERSION"\ntag_pattern = "v{version}"\n', None),
        (
            '[release]\nversion_source = "VERSION"\nmirror = "accepted_ff"\n',
            '[release]\nmirror = "accepted_ff"\n',
        ),
        ('# Unread keys.\n[release]\ntag_pattern = "v*"\n\n' + _PUBLICATION, _PUBLICATION),
        (f'[release]\ntag_pattern = "v*"\n\n{_UPGRADE_FROM}', f"[release]\n\n{_UPGRADE_FROM}"),
    ],
    ids=["only-unread", "beside-the-mirror", "with-its-comment", "beside-the-predecessors"],
)
def test_an_unread_release_key_is_deleted(
    tmp_path: Path, release: str, repaired: str | None
) -> None:
    """Every `[release]` key that no reader consults goes, and a table left empty goes too."""
    plan, files = _plan(tmp_path, {_RELEASE_BINDING: release})
    assert [(edit.path, edit.after) for edit in plan.edits] == [(_RELEASE_BINDING, repaired)]
    assert not _apply(tmp_path, plan, files, "repository_paradigm_release")


@pytest.mark.parametrize(
    "record",
    [
        "upgrade_from = 3\n",
        _UPGRADE_FROM.replace("checksum", "attested"),
        _UPGRADE_FROM.replace("0.1.0", "0.1"),
    ],
    ids=["not-a-table", "another-class", "inexact-version"],
)
def test_a_record_of_predecessors_that_its_reader_refuses_is_reported_and_left(
    tmp_path: Path, record: str
) -> None:
    """The paradigm reads the record through its owner; only its author can correct a value."""
    release = f'[release]\nmirror = "accepted_ff"\n{record}'
    plan, _ = _plan(tmp_path, {_RELEASE_BINDING: release})
    assert plan.edits == ()
    assert [gap.carrier for gap in plan.report_only] == [f"{_RELEASE_BINDING}:release.upgrade_from"]


def test_an_unread_release_key_on_several_lines_beside_the_mirror_stays_reported(
    tmp_path: Path,
) -> None:
    """A value that spans lines beside the mirror is reported and left; alone it is its table."""
    release = '[release]\ntag_pattern = """\nv*"""\nmirror = "accepted_ff"\n'
    plan, _ = _plan(tmp_path, {_RELEASE_BINDING: release})
    assert plan.edits == ()
    assert [gap.carrier for gap in plan.report_only] == [f"{_RELEASE_BINDING}:release.tag_pattern"]


@pytest.mark.parametrize(
    ("changelog", "repaired"),
    [(None, new_changelog()), ("# Changelog\n\n## 1.0.0\n", None)],
    ids=["absent", "malformed"],
)
def test_only_an_absent_changelog_is_created(
    tmp_path: Path, changelog: str | None, repaired: str | None
) -> None:
    """The repair seeds a missing changelog and leaves a malformed one to its owner."""
    plan, _ = _plan(tmp_path, {"CHANGELOG.md": changelog})
    edits = [(edit.path, edit.after) for edit in plan.edits if edit.path == "CHANGELOG.md"]
    assert edits == ([("CHANGELOG.md", repaired)] if repaired else [])


@pytest.mark.parametrize(
    ("text", "edited"),
    [
        ("line-length =\n", "line-length = 100\n"),
        ("line-length = # agreed\n", "line-length = 100 # agreed\n"),
        ('note = """\nline-length = 1\n"""\n', None),
        ('note = """\nline-length = 1"""\n"""\n', None),
    ],
    ids=["mends-a-broken-line", "keeps-its-comment", "never-in-a-string", "never-in-a-broken-one"],
)
def test_a_toml_value_is_set_only_where_its_key_is(text: str, edited: str | None) -> None:
    """An edit that would change anything but its key is refused; a broken line it may mend."""
    assert set_toml_value(text, "line-length", 100) == edited
