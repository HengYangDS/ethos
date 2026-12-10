"""Two-way static checks that the gap registry and the sources agree."""

import ast
import re
from operator import itemgetter
from pathlib import Path

import pytest

import ethos.adapters.openspec.cli as openspec_cli
from ethos.contracts.codes.gaps import GuardShapeError
from ethos.contracts.codes.gaps import code_shaped
from ethos.contracts.codes.gaps import gap_code
from ethos.contracts.codes.gaps import parse_table
from ethos.contracts.codes.gaps import record
from ethos.contracts.codes.gaps import records
from ethos.contracts.codes.gaps import registered
from ethos.contracts.codes.gaps import repair_for

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "src" / "ethos"
HELPERS = {"refuse": 0, "refusal": 0, "require": 1, "present": 1, "instance": 2}
RAISED = {"ValueError", "TypeError", "RuntimeError"}
PROSE_CEILING = 127
_STRINGS = (ast.Constant, ast.JoinedStr)


def _head(node: ast.expr) -> str:
    """The literal head of a literal or f-string, or the empty string."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.JoinedStr) and node.values:
        first = node.values[0]
        if isinstance(first, ast.Constant) and isinstance(first.value, str):
            return first.value
    return ""


def _table_codes(tree: ast.Module) -> list[tuple[int, ast.expr]]:
    """Every second member of a literal table of pairs that a loop reads under the name `gap`."""
    tables = sorted(
        (
            (target.id, node.lineno, node.value)
            for node in ast.walk(tree)
            if isinstance(node, ast.Assign) and isinstance(node.value, (ast.Tuple, ast.List))
            for target in node.targets
            if isinstance(target, ast.Name)
        ),
        key=itemgetter(1),
    )
    found: list[tuple[int, ast.expr]] = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.For, ast.comprehension)):
            continue
        names = [getattr(item, "id", "") for item in getattr(node.target, "elts", ())]
        table: ast.expr = node.iter
        if isinstance(table, ast.Name):
            line = getattr(node, "lineno", node.iter.lineno)
            earlier = [run[2] for run in tables if run[0] == table.id and run[1] <= line]
            table = earlier[-1] if earlier else table
        if names[1:] == ["gap"] and isinstance(table, (ast.Tuple, ast.List)):
            found.extend(
                (pair.lineno, pair.elts[1])
                for pair in table.elts
                if isinstance(pair, ast.Tuple) and len(pair.elts) == 2
            )
    return found


def _expressions(tree: ast.Module) -> list[tuple[int, ast.expr]]:
    """Every expression that reaches a refusal helper's gap argument or a raised error's first."""
    runs = sorted(
        (
            (target.id, node.lineno, node.value)
            for node in ast.walk(tree)
            if isinstance(node, ast.Assign) and isinstance(node.value, (*_STRINGS, ast.Name))
            for target in node.targets
            if isinstance(target, ast.Name)
            and not (isinstance(node.value, ast.Constant) and not isinstance(node.value.value, str))
        ),
        key=itemgetter(1),
    )

    def resolve(node: ast.expr, line: int) -> ast.expr:
        """The value a name bound before the site holds, through at most one other name."""
        for _hop in range(2):
            if not isinstance(node, ast.Name):
                break
            earlier = [run for run in runs if run[0] == node.id and run[1] < line]
            if not earlier:
                break
            line, node = earlier[-1][1] + 1, earlier[-1][2]
        return node

    found: list[tuple[int, ast.expr]] = _table_codes(tree)
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            func = node.func
            name = func.id if isinstance(func, ast.Name) else getattr(func, "attr", "")
            if name in HELPERS and len(node.args) > HELPERS[name]:
                found.extend(
                    (node.lineno, resolve(argument, node.lineno))
                    for argument in node.args[HELPERS[name] :]
                )
        elif isinstance(node, ast.Raise) and isinstance(node.exc, ast.Call) and node.exc.args:
            label = getattr(node.exc.func, "id", getattr(node.exc.func, "attr", ""))
            if label in RAISED:
                found.append((node.lineno, resolve(node.exc.args[0], node.lineno)))
    return found


def _sources() -> list[Path]:
    return sorted(SOURCE.rglob("*.py"))


def test_every_site_that_raises_a_code_registers_it_or_speaks_prose() -> None:
    """Test (1): a literal or head at a refusal or raise position is a code or a family member."""
    unregistered: list[str] = []
    prose: set[str] = set()
    for path in _sources():
        for line, node in _expressions(ast.parse(path.read_text(encoding="utf-8"))):
            code = gap_code(_head(node))
            if not code or registered(code):
                continue
            if code_shaped(code):
                unregistered.append(f"{path.relative_to(ROOT).as_posix()}:{line}:{code}")
            else:
                prose.add(f"{path.relative_to(ROOT).as_posix()}:{line}")
    assert unregistered == []
    assert len(prose) <= PROSE_CEILING, sorted(prose)


def test_every_registered_code_occurs_or_is_declared_reserved() -> None:
    """Test (2): a row's code appears somewhere in the sources, or it is reserved on purpose.

    The search is over all source text, comments and identifiers included, so this is a floor: a
    short code such as `block` is found by prose that says the word, not only by a site raising it.
    """
    text = "\n".join(path.read_text(encoding="utf-8") for path in _sources())
    absent = [
        code for code, row in records().items() if code not in text and not row.get("reserved")
    ]
    assert absent == [], absent[:20]


def _accepted_requirement_holders() -> tuple[dict[str, list[str]], list[str]]:
    """Each accepted requirement's title and every occurrence of it, read through OpenSpec's JSON.

    A title is kept once per requirement that carries it, not once per spec, so a title carried by
    two specs and one carried twice by a single spec are both visible as lists longer than one.
    Neither is refused today: a title two specs both carry is accepted, and binding a row to
    one requirement is a change to the table, recorded in
    `due/entry-coverage-at-each-cut.md`. A requirement with no `name` is refused by its spec, once:
    folded into `""` it would match no guard and only lengthen the unknown list, leaving the one
    cause unread.
    """
    command = openspec_cli.openspec_base_command(execution_probe=False)
    assert command is not None, "the official OpenSpec CLI is required to read a requirement title"
    listed = openspec_cli.run_json(ROOT, command, ("list", "--specs", "--json"))
    assert (listed["exit_code"], listed["parse_error"]) == (0, ""), listed
    holders: dict[str, list[str]] = {}
    unnamed: list[str] = []
    # One `show` for each spec rather than one batch: `run_json_batch` admits only the read shapes
    # its own governance observation consumes, and `show --type spec` is not among them (only
    # `--type change`), so widening it is a product change of its own. The cost was measured on
    # this repository: twelve specs, 0.10 s each, 1.25 s in all. A repository where it grows past
    # a few seconds is where that read shape earns its place.
    for spec in listed["json"].get("specs") or ():
        spec_id = str(spec["id"])
        shown = openspec_cli.run_json(ROOT, command, ("show", spec_id, "--type", "spec", "--json"))
        assert (shown["exit_code"], shown["parse_error"]) == (0, ""), shown
        for item in shown["json"].get("requirements") or ():
            # A non-string `name` is a shape the CLI does not produce; stringifying it would turn a
            # schema rename into an arbitrary title that matches no guard, lengthening the unknown
            # list instead of naming the one cause. An absent name is the one represented case.
            name = item.get("name")
            assert name is None or isinstance(name, str), item
            if name:
                holders.setdefault(name, []).append(spec_id)
            elif spec_id not in unnamed:
                unnamed.append(spec_id)
    return holders, unnamed


def _guard_gaps(
    rows: dict[str, tuple[str, ...]], holders: dict[str, list[str]], tests: str
) -> list[str]:
    """A guarded title that no requirement carries, and a guarding code that no test names.

    A title two specs both carry is accepted here, so binding a row to one spec is a data change
    recorded in `due/entry-coverage-at-each-cut.md`, not a rule this check can hold yet. A test
    names a code only as a whole identifier: `proof_plan_not_admitted` does not name
    `plan_not_admitted`.
    """
    unknown = [
        f"{code}:{title}"
        for code, guarded in rows.items()
        for title in guarded
        if title not in holders
    ]
    named = {token for token in re.findall(r"[A-Za-z0-9_]+", tests) if code_shaped(token)}
    untested = [f"{code}:untested" for code in rows if code not in named]
    return sorted(unknown + untested)


def _test_corpus_files() -> list[Path]:
    """Every test file but this one: it names codes only to read the table."""
    return [
        path
        for path in sorted((ROOT / "tests").rglob("*.py"))
        if path.resolve() != Path(__file__).resolve()
    ]


def test_every_guarded_requirement_exists_and_a_test_names_every_guarding_code() -> None:
    """Test (4): `guards` names accepted requirements, and a test file names each guarding code.

    A test file that names a code is a floor; it does not show that a test observes the refusal.
    This file is left out of the corpus: it names codes only to read the table, so counting it
    would let a newly guarded code pass on the strength of the check that asks about it.
    """
    rows = {code: row["guards"] for code, row in records().items() if row.get("guards")}
    holders, unnamed = _accepted_requirement_holders()
    assert unnamed == [], unnamed
    corpus = "\n".join(path.read_text(encoding="utf-8") for path in _test_corpus_files())
    assert _guard_gaps(rows, holders, corpus) == []


def test_a_requirement_without_a_name_is_refused_by_its_spec(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A renamed `name` field is one named cause, not a long list of unknown titles."""
    monkeypatch.setattr(openspec_cli, "openspec_base_command", lambda **_options: ("openspec",))
    answers = iter(
        (
            {"specs": [{"id": "alpha"}, {"id": "beta"}]},
            {"requirements": [{"name": "Known Requirement"}, {"name": ""}, {}]},
            {
                "requirements": [
                    {"name": "Known Requirement"},
                    {"name": "Shared Requirement"},
                    {"name": "Shared Requirement"},
                ]
            },
        )
    )
    monkeypatch.setattr(
        openspec_cli,
        "run_json",
        lambda *_args, **_options: {"json": next(answers), "exit_code": 0, "parse_error": ""},
    )

    holders, unnamed = _accepted_requirement_holders()

    # One spec says nothing for one requirement (an empty name) and nothing at all for another;
    # a title carried by both specs, and one carried twice by one spec, are both kept as they are.
    assert unnamed == ["alpha"]
    assert holders == {
        "Known Requirement": ["alpha", "beta"],
        "Shared Requirement": ["beta", "beta"],
    }


def test_a_row_that_is_not_a_record_is_refused_by_its_code() -> None:
    """A row of any shape the table does not allow fails where the table is read.

    Each case would otherwise pass: a string answers `"guards" not in row` as a substring test, an
    array raises `TypeError` from the same test, and an empty array is dropped by a consumer that
    filters on truthiness, so the row would read as guarded while no check reaches it. The last
    three are the same failure one level up: `guarded` is a typo for `guards` that reads as a row
    stating no guard, and a row without `owner` reaches a check that names it as a `KeyError`.

    The typed fields are refused for the same reason: a value the consumer reads as if it were the
    shape it expects. `empty_owner` passes a presence test and then satisfies the importable-package
    check by accident; `numeric_owner` raises `AttributeError` from `split`; `string_reserved` is a
    truthy string that exempts a code the check meant to require; `array_family` raises `TypeError`
    from `startswith`. Each surfaces from a caller that never named the table.

    Every case also pins the shape its message names. One message for all of them reads as a
    complaint about `guards` while three of the rows have no `guards` at all, so a reader is sent
    to repair the wrong field.
    """
    for name, body, shape in (
        ("string_row", '"plain string"', "is not a record"),
        ("array_row", '["owner"]', "is not a record"),
        ("empty_guards", '{ owner = "ethos", guards = [] }', "guards is not an array of titles"),
        ("scalar_guards", '{ owner = "ethos", guards = "A Title" }', "guards is not an array"),
        ("table_guards", '{ owner = "ethos", guards = { title = "A Title" } }', "not an array"),
        ("mixed_guards", '{ owner = "ethos", guards = ["A Title", 3] }', "not an array"),
        ("misspelt_guards", '{ owner = "ethos", guarded = ["A Title"] }', "states 'guarded'"),
        ("unknown_key", '{ owner = "ethos", guard = ["A Title"] }', "states 'guard'"),
        ("no_owner", '{ meaning = "m" }', "states no owner"),
        ("empty_owner", '{ owner = "" }', "states owner as '', not a name"),
        ("numeric_owner", "{ owner = 3 }", "states owner as 3, not a name"),
        ("numeric_meaning", '{ owner = "ethos", meaning = 3 }', "states meaning as 3"),
        ("string_reserved", '{ owner = "ethos", reserved = "false" }', "not a boolean"),
        ("blank_guard", '{ owner = "ethos", guards = [""] }', "guards is not an array of titles"),
        (
            "spaced_guard",
            '{ owner = "ethos", guards = ["  "] }',
            "guards is not an array of titles",
        ),
    ):
        with pytest.raises(GuardShapeError) as refused:
            parse_table(f"{name} = {body}\n")
        assert refused.value.code == name
        assert shape in str(refused.value)


def test_a_family_that_is_not_a_table_of_names_is_refused() -> None:
    """`family` is read here too: `registered()` iterates it, so an array fails at a far caller."""
    for body in ('family = ["pre"]\n', "family = { pre = 1 }\n", "family = 3\n"):
        with pytest.raises(GuardShapeError) as refused:
            parse_table(body)
        assert refused.value.code == "family"
        assert "is not a table of named prefixes and meanings" in str(refused.value)


def test_an_empty_family_prefix_is_refused() -> None:
    """A blank prefix matches every code through `startswith`, so the unregistered check would pass.

    The spaced cases are the `strip` in `_read_family`, not the empty-string case: without them a
    reversion to `prefix` and `meaning` truthiness alone would leave the suite green while
    `family = { " " = "any" }` turned `registered()` into an unconditional pass again.
    """
    for body in (
        'family = { "" = "any" }\n',
        'family = { pre = "" }\n',
        'family = { " " = "any" }\n',
        'family = { pre = "  " }\n',
    ):
        with pytest.raises(GuardShapeError) as refused:
            parse_table(body)
        assert refused.value.code == "family"


def test_a_well_formed_row_reads_as_its_record() -> None:
    """The reader keeps a good row's guards as a tuple and leaves the family prefixes aside."""
    rows, prefixes = parse_table(
        'family = { pre ="prefix" }\n'
        'kept = { owner = "ethos", guards = ["A Title"] }\n'
        'plain = { owner = "ethos" }\n'
    )
    assert prefixes == {"pre": "prefix"}
    assert rows["kept"]["guards"] == ("A Title",)
    assert "guards" not in rows["plain"]


def test_this_file_is_not_part_of_the_corpus_it_searches() -> None:
    """A code this module names only to read the table does not count as a test that names it.

    Without this, a newly guarded code would pass on the strength of the very check that asks
    whether any test names it. The check cannot tell a code a case observes from one this file
    prints, so the module leaves itself out; this pins that it does.
    """
    searched = {path.resolve() for path in _test_corpus_files()}
    assert Path(__file__).resolve() not in searched
    # The file is read by the other tests, so the corpus is not empty for a reason of its own.
    assert searched


def test_the_guard_check_refuses_an_unknown_title_and_an_untested_code() -> None:
    rows = {
        "a_code": ("Known Requirement", "Missing Requirement"),
        "b_code": ("Shared Requirement",),
    }
    holders = {
        "Known Requirement": ["alpha"],
        "Shared Requirement": ["alpha", "beta"],
    }
    assert _guard_gaps(rows, holders, '"a_code:x" and "the_b_code"') == [
        "a_code:Missing Requirement",
        "b_code:untested",
    ]
    # A shared title is accepted for now; the holders keep both specs, which is what a per-spec
    # binding would need, and `due/entry-coverage-at-each-cut.md` records the change that adds it.
    assert holders["Shared Requirement"] == ["alpha", "beta"]


def test_every_row_names_a_package_owner_and_the_rows_are_sorted() -> None:
    """Test (3): each owner is an importable package, and the table reads in code order."""
    codes = list(records())
    assert codes == sorted(codes)
    for code, row in records().items():
        owner = row["owner"]
        assert owner == "ethos" or (SOURCE.joinpath(*owner.split(".")) / "__init__.py").exists()
        assert code == code.lower()
        assert ":" not in code


@pytest.mark.parametrize(
    ("gap", "known", "repair"),
    [
        ("repository_paradigm_docs:AGENTS.md", True, ""),
        ("no_such_family_member", False, ""),
        ("candidate_base_stale:x", True, "ethos lane refresh-base"),
        ("source_format_drift:docs/a.md", True, "run ethos lane format --apply"),
    ],
)
def test_the_loader_registers_families_and_reports_the_unknown(
    gap: str, repair: str, *, known: bool
) -> None:
    assert registered(gap_code(gap)) is known
    assert repair_for(gap).startswith(repair)


def test_a_row_handed_to_a_reader_is_its_own_copy() -> None:
    """A reader that changes a row it was handed changes no later read of the registry."""
    row = record("candidate_base_stale")
    assert row is not None
    row["repair"] = "changed by one reader"
    records()["candidate_base_stale"]["repair"] = "changed by another"
    assert repair_for("candidate_base_stale:x").startswith("ethos lane refresh-base")
    # One named row anchors the coercion, so a loader that stopped emitting `guards` fails here,
    # and the sweep then holds every other guarded row to the same contract.
    anchored = record("plan_not_admitted")
    assert anchored is not None
    assert isinstance(anchored["guards"], tuple)
    mutable: list[str] = []
    for code, held in records().items():
        guards: object = held.get("guards")
        if guards is not None and not isinstance(guards, tuple):
            mutable.append(code)
    assert mutable == [], mutable


@pytest.mark.parametrize(
    ("gap", "code"),
    [
        ("repository_invalid", "repository_invalid"),
        ("host_declaration_invalid:slots", "host_declaration_invalid"),
        ("", ""),
    ],
)
def test_a_gaps_code_is_the_text_before_its_first_colon(gap: str, code: str) -> None:
    assert gap_code(gap) == code
