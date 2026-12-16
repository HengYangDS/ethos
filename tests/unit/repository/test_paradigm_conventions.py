"""Repository paradigm process and document conventions."""

from typing import TYPE_CHECKING

import pytest

from tests.support.paradigm import CONFORMING
from tests.support.paradigm import LINKED_README
from tests.support.paradigm import MIT_GRANT
from tests.support.paradigm import paradigm_report

if TYPE_CHECKING:
    from pathlib import Path


_WORKSPACE = ".ethos/workspace.toml"
_SOLE = '[[publication.peers]]\nid = "gitlab"\nprovider = "gitlab"\ngit_remote = "{gitlab}"\n'
_RELEASE = (
    _SOLE + '[[publication.peers]]\nid = "github"\nprovider = "github"\ngit_remote = "github"\n'
)


@pytest.mark.parametrize(
    ("peers", "remote", "gaps"),
    [
        (_RELEASE, "gitlab", []),
        (
            _RELEASE,
            "origin",
            ["repository_paradigm_peer_remote:.ethos/release.toml:publication.peers.gitlab"],
        ),
        (_SOLE, "origin", []),
    ],
    ids=["peer-named", "implicit-origin", "sole-origin"],
)
def test_each_publication_peer_names_its_git_remote(
    tmp_path: Path, peers: str, remote: str, gaps: list[str]
) -> None:
    """A remote beside another peer takes its peer's id; a sole peer may keep `origin`."""
    release = peers.format(gitlab=remote)
    report = paradigm_report(tmp_path, {**CONFORMING, ".ethos/release.toml": release})
    assert report["required_gaps"] == gaps
    if gaps:
        assert "git remote rename origin gitlab" in report["gaps"][0]["repair"]


_ROLE_GAP = f"repository_paradigm_branch_roles:{_WORKSPACE}:branch_roles."
_MIRROR_GAP = f"{_ROLE_GAP}release_mirror"
_ACCEPTED_MIRROR = {_WORKSPACE: '[branch_roles]\nrelease_mirror = "accepted_ff"\n'}
_BRANCH_ROLES = {
    "defaults": ({_WORKSPACE: ""}, [], ""),
    "mirror-to-move": (
        _ACCEPTED_MIRROR,
        [_MIRROR_GAP, "repository_paradigm_release_mirror:.ethos/release.toml:release.mirror"],
        'move release_mirror to .ethos/release.toml as [release] mirror = "accepted_ff"',
    ),
    "mirror-already-declared": (
        {**_ACCEPTED_MIRROR, ".ethos/release.toml": '[release]\nmirror = "accepted_ff"\n'},
        [_MIRROR_GAP],
        "remove release_mirror; .ethos/release.toml declares the release mirror",
    ),
    "independent-mirror": (
        {_WORKSPACE: '[branch_roles]\nrelease_mirror = "independent"\n'},
        [_MIRROR_GAP],
        (
            "remove release_mirror; the release mirror is independent unless "
            ".ethos/release.toml declares [release] mirror"
        ),
    ),
    "sibling-declared": (
        {_WORKSPACE: "[branch_roles]\ncanonical_sibling_worktrees = true\n"},
        [f"{_ROLE_GAP}canonical_sibling_worktrees"],
        (
            "remove canonical_sibling_worktrees; "
            "the repository paradigm places Work Lanes in sibling worktrees"
        ),
    ),
    "standard-declared": (
        {_WORKSPACE: '[branch_roles]\nrelease_branch = "main"\n'},
        [f"{_ROLE_GAP}release_branch"],
        "remove release_branch; the repository paradigm fixes it as main",
    ),
    "review-prefix": (
        {_WORKSPACE: '[branch_roles]\nproposal_branch_prefix = "submit/"\n'},
        [f"{_ROLE_GAP}proposal_branch_prefix"],
        (
            "remove proposal_branch_prefix after closeout renames the ref; "
            "the repository paradigm fixes it as proposal/"
        ),
    ),
}


@pytest.mark.parametrize(("changes", "gaps", "repair"), _BRANCH_ROLES.values(), ids=_BRANCH_ROLES)
def test_every_branch_role_field_is_retired(
    tmp_path: Path, changes: dict[str, str], gaps: list[str], repair: str
) -> None:
    """Every field is reported; an accepted mirror moves and a legacy name waits for closeout."""
    report = paradigm_report(tmp_path, {**CONFORMING, **changes})
    assert report["required_gaps"] == gaps
    assert (report["gaps"][0]["repair"] if gaps else "") == repair


_BINDING_GAP = f"repository_paradigm_workspace_binding:{_WORKSPACE}:"


@pytest.mark.parametrize(
    ("workspace", "gaps"),
    [
        ('[commit_policy]\nscopes = ["cli"]\n', []),
        ('[[package]]\nname = "root"\npath = "."\n', [f"{_BINDING_GAP}package"]),
        (
            '[workspace]\nmode = "monorepo"\n\n[packages.root]\npath = "."\n',
            [f"{_BINDING_GAP}workspace", f"{_BINDING_GAP}packages"],
        ),
        ("[branch_roles]\n", [f"{_BINDING_GAP}branch_roles"]),
    ],
    ids=["commit-policy", "package", "legacy-schema", "empty-roles"],
)
def test_a_workspace_binding_declares_only_the_commit_policy(
    tmp_path: Path, workspace: str, gaps: list[str]
) -> None:
    """Every other workspace table is a declaration no reader consults."""
    report = paradigm_report(tmp_path, {**CONFORMING, _WORKSPACE: workspace})
    assert report["required_gaps"] == gaps
    if gaps:
        assert report["gaps"][0]["repair"].startswith(f"remove {gaps[0].rpartition(':')[2]};")


@pytest.mark.parametrize(
    ("policy", "gaps"),
    [
        ("", []),
        ('scopes = ["cli"]\n', []),
        (
            'subject_pattern = "^(fix|spec): .+"\n',
            [f"repository_paradigm_commit_grammar:{_WORKSPACE}:commit_policy.subject_pattern"],
        ),
    ],
    ids=["derived", "declared-scopes", "restated"],
)
def test_the_commit_grammar_is_not_restated(tmp_path: Path, policy: str, gaps: list[str]) -> None:
    """A binding may restrict scopes, but never declares its own subject grammar."""
    workspace = f"[commit_policy]\n{policy}"
    report = paradigm_report(tmp_path, {**CONFORMING, _WORKSPACE: workspace})
    assert report["required_gaps"] == gaps
    if gaps:
        assert "scopes = [...] restricts its scopes" in report["next_action"]


@pytest.mark.parametrize("value", ["true", "false"])
def test_the_signature_is_not_restated(tmp_path: Path, value: str) -> None:
    """The paradigm fixes the SSH signature, so either signing field restates it."""
    workspace = f'[commit_policy]\nsigning_required = {value}\nsigning_format = "ssh"\n'
    report = paradigm_report(tmp_path, {**CONFORMING, _WORKSPACE: workspace})
    assert report["required_gaps"] == [
        f"repository_paradigm_commit_signature:{_WORKSPACE}:commit_policy.{field}"
        for field in ("signing_required", "signing_format")
    ]
    assert report["gaps"][0]["repair"] == (
        "remove signing_required; the repository paradigm requires an SSH signature on every commit"
    )


_RELEASING = {
    ".ethos/release.toml": '[protected_refs]\ntags = ["v*"]\n',
    "LICENSE": MIT_GRANT,
    "README.md": LINKED_README,
    "VERSION": "1.2.0\n",
    "CHANGELOG.md": (
        "# Changelog\n\n## [Unreleased]\n\n## [1.2.0] - 2026-10-15\n\n"
        "### Fixed\n\n- Correct the release result.\n"
    ),
}
# Release tags require VERSION as the one source, v-tags, a license grant and a bracketed Keep a
# Changelog history; a manifest version other than VERSION's, an unreadable manifest and a missing
# history or grant are each reported, and an npm manifest that repeats VERSION is its projection.
_RELEASES = {
    "conforming": ({}, []),
    "unbracketed": (
        {"CHANGELOG.md": "# Changelog\n\n## Unreleased\n\n## 1.2.0 - 2026-10-15\n"},
        ["repository_paradigm_changelog:CHANGELOG.md"],
    ),
    "no-version": ({"VERSION": None}, ["repository_paradigm_version_source:VERSION"]),
    "package-version": (
        {"package.json": '{"version": "1.3.0", "scripts": {}}\n'},
        ["repository_paradigm_version_source:package.json:version"],
    ),
    "package-projects-version": ({"package.json": '{"version": "1.2.0", "scripts": {}}\n'}, []),
    "package-without-version-file": (
        {"package.json": '{"version": "1.2.0", "scripts": {}}\n', "VERSION": None},
        ["repository_paradigm_version_source:VERSION"],
    ),
    "tag-pattern": (
        {".ethos/release.toml": '[protected_refs]\ntags = ["release-*"]\n'},
        ["repository_paradigm_release_tags:.ethos/release.toml:protected_refs.tags"],
    ),
    "not-released": (
        {".ethos/release.toml": "", "VERSION": None, "CHANGELOG.md": None},
        [
            "repository_paradigm_version_source:VERSION",
            "repository_paradigm_changelog:CHANGELOG.md",
        ],
    ),
    "no-license": ({"LICENSE": None}, ["repository_paradigm_license_grant:LICENSE"]),
    "not-released-without-license": (
        {".ethos/release.toml": "", "LICENSE": None, "README.md": CONFORMING["README.md"]},
        [],
    ),
    "pyproject-version": (
        {
            "pyproject.toml": (
                '[project]\nname = "sample"\nversion = "1.3.0"\nrequires-python = ">=3.12"\n'
            )
        },
        ["repository_paradigm_version_source:pyproject.toml:project.version"],
    ),
    "pyproject-projects-version": (
        {
            "pyproject.toml": (
                '[project]\nname = "sample"\nversion = "1.2.0"\nrequires-python = ">=3.12"\n'
            )
        },
        [],
    ),
    "package-unreadable": (
        {"package.json": "{broken\n"},
        ["repository_paradigm_module_lock:package.json"],
    ),
    "pyproject-unreadable": (
        {"pyproject.toml": "[broken\n"},
        ["repository_paradigm_module_floor:pyproject.toml"],
    ),
    "no-changelog": ({"CHANGELOG.md": None}, ["repository_paradigm_changelog:CHANGELOG.md"]),
    "no-unreleased": (
        {"CHANGELOG.md": "# Changelog\n\n## [1.2.0] - 2026-10-15\n"},
        ["repository_paradigm_changelog:CHANGELOG.md"],
    ),
}


@pytest.mark.parametrize(("changes", "gaps"), _RELEASES.values(), ids=_RELEASES)
def test_a_releasing_repository_keeps_one_version_source_and_changelog(
    tmp_path: Path, changes: dict[str, str | None], gaps: list[str]
) -> None:
    """Release tags need VERSION alone, v-tags, readable manifests and a bracketed changelog."""
    merged = {**CONFORMING, **_RELEASING, **changes}
    files = {key: value for key, value in merged.items() if value is not None}
    report = paradigm_report(tmp_path, files)
    assert report["required_gaps"] == gaps


_MALFORMED = {
    "release-unreadable": ({".ethos/release.toml": "[broken\n"}, []),
    "workspace-unreadable": ({_WORKSPACE: "[broken\n"}, []),
    "roles-not-table": ({_WORKSPACE: 'branch_roles = "main"\n'}, []),
    "commit-policy-not-table": ({_WORKSPACE: 'commit_policy = "signed"\n'}, []),
    "rules-unreadable": ({".ethos/rules.toml": "[broken\n"}, []),
    "formatter-unreadable": (
        {".config/checks/ruff/ruff.toml": "[broken\n"},
        [
            "repository_paradigm_formatter_setting:.config/checks/ruff/ruff.toml:line-length",
            "repository_paradigm_formatter_setting:.config/checks/ruff/ruff.toml:target-version",
        ],
    ),
    "peers-malformed": (
        {".ethos/release.toml": '[publication]\npeers = ["gitlab", {git_remote = "x"}]\n'},
        [],
    ),
    "publication-not-table": ({".ethos/release.toml": "publication = 1\n"}, []),
}


@pytest.mark.parametrize(("changes", "gaps"), _MALFORMED.values(), ids=_MALFORMED)
def test_malformed_bindings_leave_their_owner_to_report_them(
    tmp_path: Path, changes: dict[str, str], gaps: list[str]
) -> None:
    """A binding the paradigm cannot parse is its native owner's gap, not a guessed one."""
    report = paradigm_report(tmp_path, {**CONFORMING, **changes})
    assert report["required_gaps"] == gaps


@pytest.mark.parametrize(
    ("changes", "gap", "repair"),
    [
        (
            {"docs/guide.md": "<!--\n---\nsubject: sample:guide\n---\n-->\n\n# Guide\n"},
            "repository_paradigm_front_matter:docs/guide.md",
            "remove the <!-- and --> lines so YAML front matter starts docs/guide.md",
        ),
        (
            {"docs/guide.md": "# Guide\n"},
            "repository_paradigm_front_matter:docs/guide.md",
            "begin docs/guide.md with YAML front matter carrying subject, role, state",
        ),
        (
            {"docs/decisions/DR-0004-storage.md": "---\nsubject: sample:storage\n---\n"},
            "repository_paradigm_decision_record:docs/decisions/DR-0004-storage.md",
            "to docs/decisions/dr-0004-storage.md",
        ),
        (
            {"architecture/adr-4-Storage_Layer.md": "# Storage\n"},
            "repository_paradigm_decision_record:architecture/adr-4-Storage_Layer.md",
            "to architecture/dr-0004-storage-layer.md",
        ),
        (
            {"docs/decisions/DR-12.md": "---\nsubject: sample:twelve\n---\n"},
            "repository_paradigm_decision_record:docs/decisions/DR-12.md",
            "to docs/decisions/dr-0012-<topic>.md",
        ),
    ],
    ids=["front-matter-commented", "front-matter-missing", "uppercase", "prefix", "no-topic"],
)
def test_document_conventions_name_the_carrier_and_repair(
    tmp_path: Path, changes: dict[str, str], gap: str, repair: str
) -> None:
    """Front matter starts each document, and numbered decision records share one grammar."""
    report = paradigm_report(tmp_path, {**CONFORMING, **changes})
    assert report["required_gaps"] == [gap]
    assert repair in report["gaps"][0]["repair"]


def test_front_matter_follows_the_declared_docs_root(tmp_path: Path) -> None:
    """Only documents under the profile's docs root need front matter."""
    files = {
        **CONFORMING,
        ".ethos/profile.toml": 'profile_id = "sample"\n\n[roots]\ndocs = "handbook"\n',
        "docs/notes.md": "# Notes\n",
        "handbook/guide.md": "# Guide\n",
    }
    report = paradigm_report(tmp_path, files)
    assert report["required_gaps"] == ["repository_paradigm_front_matter:handbook/guide.md"]


def test_immutable_decision_records_keep_their_names(tmp_path: Path) -> None:
    """An archived record is immutable evidence, so no rename is required of it."""
    archived = "openspec/changes/archive/2026-01-01-sample/decisions/ADR-1.md"
    report = paradigm_report(tmp_path, {**CONFORMING, archived: "# Archived\n"})
    assert report["verdict"] == "pass", report


_RECORD = "docs/decisions/dr-0002-cache.md"
_INDEX = "docs/decisions/README.md"
_FIELDS = "subject: sample:cache\nrole: decision\nstate: canonical\ndecision_id: DR-0002\n"
_RECORD_FORM = f"---\n{_FIELDS}decision_status: accepted\ndate: 2026-01-02\n---\n"


def _record(keys: str, body: str = "") -> dict[str, str]:
    """Return CONFORMING with a second record, its index row, and the given keys and body."""
    row = "| [DR-0002: Cache](dr-0002-cache.md) | 2026-01-02 |\n"
    return {
        **CONFORMING,
        _INDEX: CONFORMING[_INDEX] + row,
        _RECORD: f"---\n{keys}---\n\n# DR-0002: Cache\n{body}",
    }


@pytest.mark.parametrize(
    ("files", "gaps"),
    [
        (
            _record(f"{_FIELDS}decision_status: accepted\ndate: 2026-01-02\nrelations: {{}}\n"),
            [],
        ),
        (
            _record(f"{_FIELDS}decision_status: accepted\ndate: 2026-01-02\nowner: a\nStatus: x\n"),
            [f"repository_paradigm_document_metadata_keys:{_RECORD}"],
        ),
        (
            _record(f"{_FIELDS}relations: {{}}\ndecision_status: accepted\ndate: 2026-01-02\n"),
            [f"repository_paradigm_document_metadata_keys:{_RECORD}"],
        ),
        (
            {**CONFORMING, "docs/page.md": "---\nsubject: sample:page\ndate: 2026-01-02\n---\n"},
            ["repository_paradigm_document_metadata_keys:docs/page.md"],
        ),
        (_record(f"{_FIELDS}decision_status: accepted\n", "\n- Date: 2026-01-02\n"), [_RECORD]),
        (_record(f"{_FIELDS}date: '2026-13-02'\n"), [_RECORD]),
        (_record(f"{_FIELDS}date: 2026-01-02T08:00:00\n"), [_RECORD]),
        (_record(f"{_FIELDS}date: 2026-01-02\n", "\n**Status:** accepted\n"), [_RECORD]),
        ({**_record(f"{_FIELDS}date: 2026-01-02\n"), _INDEX: CONFORMING[_INDEX]}, [_INDEX]),
        (
            {**CONFORMING, "docs/decisions/decision-index.md": "---\nsubject: sample:index\n---\n"},
            ["docs/decisions/decision-index.md"],
        ),
        (
            {**CONFORMING, "docs/decisions/templates/record.md": "---\n---\n"},
            ["docs/decisions/templates/record.md"],
        ),
        (
            {
                **CONFORMING,
                _INDEX: CONFORMING[_INDEX]
                + "| [DR-0002: Cache](dr-0002-cache.md) | 2026-01-02 |\n",
                _RECORD: f"---\n{_FIELDS}decision_status: accepted\ndate: 2026-01-02\n---",
            },
            [],
        ),
        (
            {**CONFORMING, "docs/decisions/sub/dr-0009-x.md": _RECORD_FORM},
            ["docs/decisions/sub/dr-0009-x.md"],
        ),
        (
            _record(
                f"{_FIELDS}relations: {{}}\nowner: a\ndecision_status: accepted\ndate: 2026-01-02\n"
            ),
            [f"repository_paradigm_document_metadata_keys:{_RECORD}"],
        ),
        (
            {
                **_record(f"{_FIELDS}decision_status: accepted\ndate: 2026-01-02\n"),
                _INDEX: CONFORMING[_INDEX] + "| **DR-0002** | 2026-01-02 |\n",
            },
            [],
        ),
        (
            {
                path: text
                for path, text in _record(
                    f"{_FIELDS}decision_status: accepted\ndate: 2026-01-02\n"
                ).items()
                if path != _INDEX
            },
            [_INDEX],
        ),
        (
            _record(
                f"{_FIELDS}decision_status: accepted\ndate: 2026-01-02\n",
                "\n```yaml\nstatus: accepted\n```\n",
            ),
            [],
        ),
        (
            _record(f"{_FIELDS}decision_status: accepted\ndate: 2026-01-02\n", "\n*Status*: x\n"),
            [_RECORD],
        ),
        (
            {
                **_record(f"{_FIELDS}decision_status: accepted\ndate: 2026-01-02\n"),
                _INDEX: CONFORMING[_INDEX]
                + "| [dr-0002: Cache](dr-0002-cache.md) | 2026-01-02 |\n",
            },
            [],
        ),
        (
            {**CONFORMING, "docs/page.md": "﻿---\nsubject: sample:page\nowner: a\n---\n"},
            ["repository_paradigm_document_metadata_keys:docs/page.md"],
        ),
    ],
    ids=[
        "conforming",
        "extra-keys",
        "out-of-order",
        "date-off-a-record",
        "body-date-line",
        "no-such-day",
        "a-time",
        "body-status-line",
        "number-without-row",
        "second-index",
        "template",
        "record-at-closing-line",
        "record-in-a-subdirectory",
        "two-causes-one-gap",
        "bold-number-cell",
        "no-readme",
        "fenced-example",
        "italic-status-line",
        "lowercase-row",
        "byte-order-mark",
    ],
)
def test_document_forms_are_reported_without_blocking(
    tmp_path: Path, files: dict[str, str], gaps: list[str]
) -> None:
    """Undeclared keys and the decision-record form are named apart from the required gaps."""
    report = paradigm_report(tmp_path, files)
    assert report["required_gaps"] == []
    named = [
        gap for gap in report["reported_gaps"] if "metadata_keys" in gap or "record_form" in gap
    ]
    expected = [
        gap if gap.startswith("repository_") else f"repository_paradigm_decision_record_form:{gap}"
        for gap in gaps
    ]
    assert named == expected


def test_a_record_without_front_matter_gets_no_record_form_gap(tmp_path: Path) -> None:
    """A page with no front matter is the front-matter gap's to report, not the record form's."""
    files = _record(f"{_FIELDS}decision_status: accepted\ndate: 2026-01-02\n")
    files[_RECORD] = "# Cache\n"
    report = paradigm_report(tmp_path, files)
    assert not [gap for gap in report["reported_gaps"] if gap.endswith(_RECORD)]


def test_a_tracked_record_that_is_not_on_disk_raises_nothing(tmp_path: Path) -> None:
    """An unstaged deletion of a record reads as absent, not as a crash in the report."""
    files = _record(f"{_FIELDS}decision_status: accepted\ndate: 2026-01-02\n")
    report = paradigm_report(tmp_path, files, missing=(_RECORD,))
    assert not [gap for gap in report["reported_gaps"] if "record_form" in gap]


def test_a_crlf_record_does_not_name_its_own_front_matter_date(tmp_path: Path) -> None:
    """A record saved with CRLF keeps its date in the front matter; its body writes no date line."""
    files = _record(f"{_FIELDS}decision_status: accepted\ndate: 2026-01-02\n")
    files[_RECORD] = _RECORD_FORM.replace("\n", "\r\n")
    report = paradigm_report(tmp_path, files, line_endings={_RECORD: ("auto", "crlf")})
    assert not [gap for gap in report["reported_gaps"] if "record_form" in gap]


def test_a_number_named_only_in_a_later_cell_has_no_row(tmp_path: Path) -> None:
    """A row counts for the number its first cell begins with, linked or not."""
    files = _record(f"{_FIELDS}date: 2026-01-02\n")
    files[_INDEX] = CONFORMING[_INDEX] + "| DR-0003: a later record | replaces DR-0002 |\n"
    report = paradigm_report(tmp_path, files)
    (gap,) = [gap for gap in report["gaps"] if gap["carrier"] == _INDEX]
    assert gap["repair"].startswith(f"add a row to {_INDEX}'s table for DR-0002;")


def test_a_missing_index_names_the_table_to_create(tmp_path: Path) -> None:
    """A decisions directory with no README is asked for one, naming the rows its table needs."""
    files = {
        path: text
        for path, text in _record(f"{_FIELDS}date: 2026-01-02\n").items()
        if path != _INDEX
    }
    report = paradigm_report(tmp_path, files)
    [gap] = [gap for gap in report["gaps"] if gap["carrier"] == _INDEX]
    assert gap["repair"] == f"create {_INDEX} with a table and a row for DR-0001, DR-0002"


def test_two_causes_in_one_page_keep_both_repairs(tmp_path: Path) -> None:
    """A stray key and a wrong order in one page are joined, and neither repair is lost."""
    files = _record(
        f"{_FIELDS}relations: {{}}\nowner: a\ndecision_status: accepted\ndate: 2026-01-02\n"
    )
    report = paradigm_report(tmp_path, files)
    [gap] = [
        gap
        for gap in report["gaps"]
        if gap["carrier"] == _RECORD and gap["obligation"] == "document-metadata-keys"
    ]
    assert "remove owner" in gap["repair"]
    assert f"write {_RECORD}'s front matter in the order" in gap["repair"]


def test_a_record_in_a_subdirectory_is_told_where_its_home_is(tmp_path: Path) -> None:
    """A record filed below the decisions directory is told the directory it belongs in."""
    nested = "docs/decisions/sub/dr-0009-x.md"
    report = paradigm_report(tmp_path, {**CONFORMING, nested: _RECORD_FORM})
    [gap] = [gap for gap in report["gaps"] if gap["carrier"] == nested]
    assert gap["repair"] == (
        f"remove {nested} or move it to docs/decisions/;"
        " docs/decisions/ holds records and README.md"
    )


def test_a_missing_version_names_the_manifest_version(tmp_path: Path) -> None:
    """Without VERSION a manifest version is the only source, and its repair names the value."""
    manifest = '{"version": "1.4.0", "scripts": {}}\n'
    merged = {**CONFORMING, "VERSION": None, "package.json": manifest}
    files = {key: value for key, value in merged.items() if value is not None}
    report = paradigm_report(tmp_path, files)
    assert report["required_gaps"] == ["repository_paradigm_version_source:VERSION"]
    [gap] = [gap for gap in report["gaps"] if gap["carrier"] == "VERSION"]
    assert "1.4.0" in gap["repair"]
