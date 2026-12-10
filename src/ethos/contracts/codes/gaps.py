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
    """
    table = tomllib.loads(text)
    prefixes = table.pop("family", {})
    for code, row in table.items():
        if not isinstance(row, dict):
            raise GuardShapeError(code, "is not a record")
        unknown = sorted(set(row) - GapRecord.__annotations__.keys())
        if unknown:
            raise GuardShapeError(code, f"states {unknown[0]!r}, which no record defines")
        if "owner" not in row:
            raise GuardShapeError(code, "states no owner")
        if "guards" not in row:
            continue
        guards = row["guards"]
        if (
            not isinstance(guards, list)
            or not guards
            or not all(isinstance(item, str) for item in guards)
        ):
            raise GuardShapeError(code, "guards is not an array of titles")
        row["guards"] = tuple(guards)
    return table, prefixes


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


def record(code: str) -> GapRecord | None:
    """Return a copy of one code's row, or None if it has none; a family has no single row."""
    found = _registry()[0].get(code)
    return found.copy() if found is not None else None


def repair_for(gap: str) -> str:
    """Return the fixed next step a gap's row states, or the empty string."""
    found = record(gap_code(gap))
    return str(found.get("repair", "")) if found else ""
