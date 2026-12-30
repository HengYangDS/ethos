"""Repository paradigm document conventions: front matter, record names and their forms."""

from typing import TYPE_CHECKING

import pytest

from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.paradigm.documents import document_gaps
from tests.support.paradigm import CONFORMING
from tests.support.paradigm import paradigm_report

if TYPE_CHECKING:
    from pathlib import Path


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
    # A loosely named record is a record: the rename is its repair, not a move or a removal.
    assert not [
        gap
        for gap in report["gaps"]
        if gap["obligation"] == "decision-record-form" and "move it to" in gap["repair"]
    ]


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
            {
                **_record(f"{_FIELDS}decision_status: accepted\ndate: 2026-01-02\n"),
                _INDEX: CONFORMING[_INDEX] + "| _DR-0002_ | 2026-01-02 |\n",
            },
            [],
        ),
        (
            {**CONFORMING, "docs/page.md": "﻿---\nsubject: sample:page\nowner: a\n---\n"},
            ["repository_paradigm_document_metadata_keys:docs/page.md"],
        ),
        (
            _record(
                "subject: sample:cache\nrole: index\nstate: canonical\n"
                "decision_id: DR-0002\ndecision_status: accepted\ndate: 2026-01-02\n"
            ),
            [_RECORD],
        ),
        (
            _record(f"{_FIELDS}decision_status: accepted\ndate: 2026-01-02\n", "\n    Status: x\n"),
            [],
        ),
        (
            {
                **CONFORMING,
                "docs/architecture/decision-log.md": (
                    "---\nsubject: sample:decision-log\nrole: decision\nstate: canonical\n"
                    "decision_id: DR-0002\ndecision_status: accepted\ndate: 2026-01-02\n---\n"
                ),
            },
            [],
        ),
        (
            _record(
                f"{_FIELDS}decision_status: accepted\ndate: 2026-01-02\n",
                "\nprose\x0cmore\n\nStatus: x\n```\nStatus: y\n```\n",
            ),
            [_RECORD],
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
        "underscore-row",
        "byte-order-mark",
        "role-not-decision",
        "indented-example",
        "declared-record-wrong-name",
        "form-feed-before-fence",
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


@pytest.mark.parametrize(
    "opening",
    ["# Cache\n", "-----\n\n# Cache\n", "--- \n\n# Cache\n"],
    ids=["none", "dashes", "spaced"],
)
def test_a_record_without_front_matter_gets_no_record_form_gap(
    tmp_path: Path, opening: str
) -> None:
    """A page with no front matter is the front-matter gap's to report, not the record form's."""
    files = _record(f"{_FIELDS}decision_status: accepted\ndate: 2026-01-02\n")
    files[_RECORD] = opening
    report = paradigm_report(tmp_path, files)
    assert not [gap for gap in report["reported_gaps"] if gap.endswith(_RECORD)]


def test_a_tracked_record_that_is_not_on_disk_raises_nothing(tmp_path: Path) -> None:
    """An unstaged deletion of a record reads as absent, not as a crash in the report."""
    files = _record(f"{_FIELDS}decision_status: accepted\ndate: 2026-01-02\n")
    report = paradigm_report(tmp_path, files, missing=(_RECORD,))
    assert not [gap for gap in report["reported_gaps"] if "record_form" in gap]


def test_a_number_named_only_in_a_later_cell_has_no_row(tmp_path: Path) -> None:
    """A row counts for the number its first cell begins with, linked or not."""
    files = _record(f"{_FIELDS}date: 2026-01-02\n")
    files[_INDEX] = CONFORMING[_INDEX] + "| DR-0003: a later record | replaces DR-0002 |\n"
    report = paradigm_report(tmp_path, files)
    (gap,) = [gap for gap in report["gaps"] if gap["carrier"] == _INDEX]
    assert gap["repair"].startswith(f"add a row to {_INDEX}'s table for DR-0002;")


@pytest.mark.parametrize(
    ("path", "repair"),
    [
        ("docs/decisions/templates/record.md", "remove docs/decisions/templates/record.md;"),
        ("docs/decisions/sub/dr-0009-x.md", "move it to docs/decisions/"),
        ("docs/decisions/decision-index.md", "rename it to a record's name in docs/decisions/"),
    ],
    ids=["nested-other", "nested-record", "direct-other"],
)
def test_a_path_the_directory_does_not_hold_says_how_it_leaves(
    tmp_path: Path, path: str, repair: str
) -> None:
    """A nested record moves to its home; any other path the directory does not hold is removed."""
    report = paradigm_report(tmp_path, {**CONFORMING, path: "---\nsubject: sample:x\n---\n"})
    (gap,) = [gap for gap in report["gaps"] if gap["carrier"] == path]
    assert repair in gap["repair"]


def test_a_declared_record_gets_only_its_rename_when_its_name_is_off_grammar(
    tmp_path: Path,
) -> None:
    """A record the role declares keeps its fields and meets the form; only its name is the work."""
    files = {
        **CONFORMING,
        "docs/decisions/DR-12.md": (
            "---\nsubject: sample:twelve\nrole: decision\nstate: canonical\ndecision_id: DR-0012\n"
            "decision_status: accepted\ndate: 2026-01-02\n---\n\n# DR-0012: Twelve\n"
        ),
    }
    report = paradigm_report(tmp_path, files)
    assert report["required_gaps"] == [
        "repository_paradigm_decision_record:docs/decisions/DR-12.md"
    ]
    assert not [gap for gap in report["gaps"] if gap["obligation"] == "decision-record-form"]


def test_a_record_named_by_the_grammar_keeps_its_fields_whatever_its_role(
    tmp_path: Path,
) -> None:
    """The name decides that it is a record; a wrong role is the form's to repair, not a key's."""
    files = _record(
        "subject: sample:cache\nrole: index\nstate: canonical\n"
        "decision_id: DR-0002\ndecision_status: accepted\ndate: 2026-01-02\n"
    )
    report = paradigm_report(tmp_path, files)
    named = [gap for gap in report["gaps"] if gap["carrier"] == _RECORD]
    assert [gap["obligation"] for gap in named] == ["decision-record-form"]
    assert named[0]["repair"] == f"in {_RECORD}, write role: decision in its front matter"


def test_a_numbered_record_name_keeps_the_decision_fields_whatever_its_role(
    tmp_path: Path,
) -> None:
    """A name the rename obligation reads is a record's, so its date is no stray key there."""
    name = "docs/decisions/DR-0004-storage.md"
    text = "---\nsubject: sample:storage\nrole: index\nstate: canonical\ndate: 2026-01-02\n---\n"
    files = {**CONFORMING, name: text}
    report = paradigm_report(tmp_path, files)
    assert not [
        gap
        for gap in report["gaps"]
        if gap["obligation"] == "document-metadata-keys" and gap["carrier"] == name
    ]


def test_a_wrong_role_names_the_decision_fields_the_registry_then_requires(
    tmp_path: Path,
) -> None:
    """Writing role: decision brings the registry's identity check, so the repair names them."""
    files = _record("subject: sample:cache\nrole: index\nstate: canonical\ndate: 2026-01-02\n")
    report = paradigm_report(tmp_path, files)
    (gap,) = [gap for gap in report["gaps"] if gap["carrier"] == _RECORD]
    assert gap["repair"] == (
        f"in {_RECORD}, write role: decision in its front matter;"
        " write decision_id: DR-0002 and decision_status in its front matter"
    )


def test_a_declared_record_keeps_its_fields_though_its_name_is_the_rename_s_work(
    tmp_path: Path,
) -> None:
    """The registry reads the role and requires the record's name; the key order allows both."""
    files = {
        **CONFORMING,
        "docs/architecture/decision-log.md": (
            "---\nsubject: sample:decision-log\nrole: decision\nstate: canonical\n"
            "decision_id: DR-0002\ndecision_status: accepted\ndate: 2026-01-02\n---\n"
        ),
    }
    report = paradigm_report(tmp_path, files)
    assert not [gap for gap in report["gaps"] if "metadata_keys" in gap["obligation"]]


_DUE = (
    "| DR-0002: Cache | Removed on 2026-01-03; it returns with the engine that reads its status |\n"
)


@pytest.mark.parametrize("case", ["one-record", "no-record", "second-row"])
def test_a_removed_record_whose_row_says_it_returns_is_due(tmp_path: Path, case: str) -> None:
    """The engine that reports reads the statuses, so the row's own condition is met."""
    files = {**CONFORMING, _INDEX: CONFORMING[_INDEX] + _DUE}
    if case == "second-row":
        files[_INDEX] += "| DR-0002: Cache | |\n"
    if case == "no-record":
        files[_INDEX] = files[_INDEX].replace("[DR-0001: Layout](dr-0001-layout.md)", "DR-0001: x")
        del files["docs/decisions/dr-0001-layout.md"]
    report = paradigm_report(tmp_path, files)
    [gap] = [gap for gap in report["gaps"] if gap["carrier"] == _INDEX]
    assert gap["repair"].startswith("return DR-0002 to docs/decisions/ as last held,")
    assert report["required_gaps"] == []


@pytest.mark.parametrize(
    "files",
    [
        {**CONFORMING, _INDEX: CONFORMING[_INDEX] + "| DR-0002: reserved | |\n"},
        {**_record(f"{_FIELDS}date: 2026-01-02\n"), _INDEX: CONFORMING[_INDEX] + _DUE},
        {
            **CONFORMING,
            _INDEX: CONFORMING[_INDEX] + _DUE,
            "docs/decisions/DR-0002-Cache.md": f"---\n{_FIELDS}date: 2026-01-02\n---\n",
        },
    ],
    ids=["never-written", "returned", "returned-off-grammar"],
)
def test_a_number_without_a_due_return_is_not_named(tmp_path: Path, files: dict[str, str]) -> None:
    """A row that says why no record was written owes none, and a file under any name is held."""
    report = paradigm_report(tmp_path, files)
    assert [gap for gap in report["gaps"] if gap["carrier"] == _INDEX] == []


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


_HOW_TO = "---\nsubject: sample:setup\nrole: how-to\n---\n\n# Setup\n"
_EVIDENCE = "---\nsubject: sample:observed\nrole: evidence\n---\n\n# Observed\n"


@pytest.mark.parametrize(
    ("changes", "outside"),
    [
        ({"docs/reference/setup.md": _HOW_TO}, ["docs/reference/setup.md"]),
        ({"docs/architecture/observed.md": _EVIDENCE}, ["docs/architecture/observed.md"]),
        ({"docs/setup.md": _HOW_TO}, ["docs/setup.md"]),
        ({"docs/guides/setup.md": _HOW_TO}, []),
        (
            {
                "docs/README.md": "---\nsubject: sample:start\nrole: index\n---\n",
                "docs/guides/record.md": "---\nsubject: sample:shape\nrole: template\n---\n",
            },
            [],
        ),
        ({"docs/guides/tips.md": "---\nsubject: sample:tips\nrole: tip\n---\n"}, []),
    ],
    ids=[
        "how-to-outside-guides",
        "evidence-outside-research",
        "directly-in-the-docs-root",
        "conforming",
        "attached-roles",
        "no-declared-home",
    ],
)
def test_a_page_outside_its_role_home_is_reported(
    tmp_path: Path, changes: dict[str, str], outside: list[str]
) -> None:
    """A page's first-level directory is compared with its role's home, apart from exemptions."""
    report = paradigm_report(tmp_path, {**CONFORMING, **changes})
    assert report["required_gaps"] == []
    named = [gap for gap in report["gaps"] if gap["obligation"] == "document-role-home"]
    assert [gap["carrier"] for gap in named] == outside


def test_the_role_home_gap_names_the_page_its_role_and_the_home(tmp_path: Path) -> None:
    """The repair states the page, the role and the home, and the gap only reports."""
    report = paradigm_report(tmp_path, {**CONFORMING, "docs/reference/setup.md": _HOW_TO})
    [gap] = [gap for gap in report["gaps"] if gap["obligation"] == "document-role-home"]
    assert gap["repair"] == (
        "move docs/reference/setup.md to docs/guides/, or correct its role:"
        " role how-to has the home guides"
    )
    assert report["reported_gaps"] == [
        "repository_paradigm_document_role_home:docs/reference/setup.md"
    ]


def test_a_path_the_declaration_names_keeps_its_place(tmp_path: Path) -> None:
    """A page a requirement names by path is not compared with its role's home."""
    page = "docs/architecture/notes.md"
    paradigm = load_repository_paradigm()
    documents = paradigm.documents.model_copy(
        update={"required": (*paradigm.documents.required, page)}
    )
    named = paradigm.model_copy(update={"documents": documents})
    (tmp_path / "docs" / "architecture").mkdir(parents=True)
    (tmp_path / page).write_text(
        "---\nsubject: sample:notes\nrole: how-to\n---\n", encoding="utf-8"
    )
    tracked = frozenset({page})
    assert not [
        gap
        for gap in document_gaps(named, tmp_path, tracked)
        if gap.obligation == "document-role-home"
    ]
    assert [gap.obligation for gap in document_gaps(paradigm, tmp_path, tracked)] == [
        "document-role-home"
    ]
