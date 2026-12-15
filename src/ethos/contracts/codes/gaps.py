"""The registered gap vocabulary as data, read without a model or a transport dependency."""

import re
import tomllib
from functools import lru_cache
from importlib import resources
from typing import TypedDict

_CODE = re.compile(r"[a-z][a-z0-9_]*\Z")


class GuardShapeError(ValueError):
    """A registry row's shape is one the table does not allow.

    The message carries the shape that was refused, because a reader sent to the `guards` array by
    a row whose defect is a missing `owner` repairs the wrong thing.
    """

    def __init__(self, code: str, shape: str) -> None:
        super().__init__(f"gaps.toml: {code} {shape}")
        self.code = code
        self.shape = shape


class GapRecord(TypedDict, total=False):
    """One registered code: its owner package and the facts its row states."""

    owner: str
    detail: str
    meaning: str
    repair: str
    reserved: bool
    guards: tuple[str, ...]


def gap_code(gap: str) -> str:
    """Return the code of one gap: the text before its first colon."""
    return gap.partition(":")[0]


def code_shaped(code: str) -> bool:
    """Whether a gap's code is a code rather than prose or a printed value.

    A code is a lowercase identifier of letters, digits and underscores. A message, a rendered
    list or mapping, and a bare word like `gap` that labels a message are none of them codes.
    """
    return bool(_CODE.fullmatch(code)) and code != "gap"


def parse_table(text: str) -> tuple[dict[str, GapRecord], dict[str, str]]:
    """Read the registry's text: its code rows and its family prefixes.

    `guards` is read here, not in the check that consumes it: a scalar or an inline table in the
    row would otherwise become a tuple of its characters or its keys, and the only symptom would
    be a long list of unknown titles from an architecture test instead of a refusal naming the
    row. The refusal is a `ValueError` because this module is the registry's reader and has no
    caller that turns a gap into a verdict; the architecture test that reads the table is where a
    malformed row has to fail.

    Every top-level entry but `family` is a row, so a row that is an array, a table of tables or a
    bare string is refused too: `"guards" not in row` is a substring test on a string, which would
    otherwise let that row through and hand a `str` back where a record is promised. An empty
    array is refused as well: a consumer that filters on truthiness drops it, so the row would read
    as guarded in the table while no check reaches it.

    A key outside `GapRecord` and a row without `owner` are refused for the same reason, one level
    up: `guarded = ["A Title"]` is a typo the reader cannot tell from a row that states no guard, so
    it would be accepted, filtered out by `row.get("guards")`, and never checked — while `owner` is
    the one field every consumer assumes, and its absence surfaces as a `KeyError` from a check
    that meant to name a row.

    Every field a consumer reads is checked for its type here, not only `guards`, because the
    consumer's own failure names no row: `owner = ""` passes a presence test and then satisfies the
    importable-package check by accident (`"".split(".")` is `[""]` and `joinpath("")` is the source
    root), `owner = 3` raises `AttributeError` out of `split`, and `reserved = "false"` is a truthy
    string that exempts a code the check meant to require. `family` is checked too: `registered()`
    iterates it with `startswith`, so an array or an integer value there raises `TypeError` from a
    caller that never named the table.
    """
    table = tomllib.loads(text)
    prefixes = _read_family(table.pop("family", {}))
    for code, row in table.items():
        _read_columns(code, row)
        _read_guards(code, row)
    return table, prefixes


def _read_family(prefixes: object) -> dict[str, str]:
    """Refuse a `family` that is not a table of prefix-to-meaning strings, and return it.

    A blank prefix is refused, not only a wrong type: `registered()` asks `code.startswith(prefix)`
    for every entry, so `""` matches every code and turns the unregistered-code check into an
    unconditional pass while the table still parses. `strip` is the emptiness test, the same one
    `_read_guards` uses, so `" "` is refused as `""` is. A blank meaning is refused too, because a
    family with no stated purpose is one a reader cannot check against the rule it serves.
    """
    if not isinstance(prefixes, dict) or not all(
        isinstance(prefix, str) and prefix.strip() and isinstance(meaning, str) and meaning.strip()
        for prefix, meaning in prefixes.items()
    ):
        family = "family"
        raise GuardShapeError(family, "is not a table of named prefixes and meanings")
    return prefixes


def _read_columns(code: str, row: object) -> None:
    """Refuse a row that is not a record, a key no record defines, or a column of the wrong type."""
    if not isinstance(row, dict):
        raise GuardShapeError(code, "is not a record")
    unknown = sorted(set(row) - GapRecord.__annotations__.keys())
    if unknown:
        raise GuardShapeError(code, f"states {unknown[0]!r}, which no record defines")
    for field in ("owner", "detail", "meaning", "repair"):
        if field in row and (not isinstance(row[field], str) or not row[field]):
            raise GuardShapeError(code, f"states {field} as {row[field]!r}, not a name")
    if "owner" not in row:
        raise GuardShapeError(code, "states no owner")
    if "reserved" in row and not isinstance(row["reserved"], bool):
        raise GuardShapeError(code, f"states reserved as {row['reserved']!r}, not a boolean")


def _read_guards(code: str, row: dict[str, object]) -> None:
    """Refuse a `guards` that is not a non-empty array of titles; otherwise keep it as a tuple.

    A blank title is refused with the others: `_guard_gaps` formats a miss as `f"{code}:{title}"`,
    so `guards = [""]` would read as `"some_code:"`, a code with no guard rather than a blank
    title in the row — the misdirected repair this reader exists to prevent.
    """
    if "guards" not in row:
        return
    guards = row["guards"]
    if (
        not isinstance(guards, list)
        or not guards
        or not all(isinstance(item, str) and item.strip() for item in guards)
    ):
        raise GuardShapeError(code, "guards is not an array of titles")
    row["guards"] = tuple(guards)


@lru_cache(maxsize=1)
def _registry() -> tuple[dict[str, GapRecord], dict[str, str]]:
    """Read the packaged table once, through the one reader every caller shares."""
    text = resources.files(__package__).joinpath("gaps.toml").read_text(encoding="utf-8")
    return parse_table(text)


def records() -> dict[str, GapRecord]:
    """Return a copy of every registered code row by code, families excluded."""
    return {code: row.copy() for code, row in _registry()[0].items()}


def families() -> dict[str, str]:
    """Return every family prefix that registers the codes it begins."""
    return dict(_registry()[1])


def registered(code: str) -> bool:
    """Whether one code is registered, as a row or as a member of a family prefix."""
    rows, prefixes = _registry()
    return code in rows or any(code.startswith(prefix) for prefix in prefixes)


def names_registered_code(message: str) -> bool:
    """Whether a message opens with a code-shaped registered code, as a refusal's message does.

    An error whose message passes is a refusal that names its gap; any other message is prose,
    and the error that carries it is a defect rather than a refusal.
    """
    code = gap_code(message)
    return code_shaped(code) and registered(code)


def record(code: str) -> GapRecord | None:
    """Return a copy of one code's row, or None if it has none; a family has no single row."""
    found = _registry()[0].get(code)
    return found.copy() if found is not None else None


def repair_for(gap: str) -> str:
    """Return the fixed next step a gap's row states, or the empty string."""
    found = record(gap_code(gap))
    return str(found.get("repair", "")) if found else ""
