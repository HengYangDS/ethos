"""A tracked license grant is declared by its SPDX expression, linked and consistently stated."""

import json
from typing import TYPE_CHECKING

import pytest

from tests.support.paradigm import CONFORMING
from tests.support.paradigm import LINKED_README
from tests.support.paradigm import MIT_GRANT
from tests.support.paradigm import paradigm_report

if TYPE_CHECKING:
    from pathlib import Path

_CC_BY = "Attribution 4.0 International\n\nCreative Commons Corporation is not a law firm.\n"
_PROPRIETARY = "Sample Proprietary License\n\nCopyright (c) 2026 Sample Authors.\n"
_RELEASE_KEY = "license_metadata:.ethos/release.toml:release.license"


def _project(license_value: str) -> str:
    return CONFORMING["pyproject.toml"] + f"license = {license_value}\n"


def _package(license_value: object) -> str:
    return json.dumps({"scripts": {"check": "node check.mjs"}, "license": license_value}) + "\n"


def _lock(license_value: object) -> str:
    return json.dumps({"lockfileVersion": 3, "packages": {"": {"license": license_value}}}) + "\n"


def _release(license_value: str) -> str:
    return f'[release]\nlicense = "{license_value}"\n'


_MIT = {"LICENSE": MIT_GRANT, "README.md": LINKED_README, "pyproject.toml": _project('"MIT"')}
_CASES = {
    "declared": ({**_MIT, "package-lock.json": _lock("MIT")}, []),
    "departs": (
        {
            **_MIT,
            "LICENSE": MIT_GRANT.replace("MIT License", "Apache License", 1)
            .replace("free of charge", "for a fee")
            .replace("2026 Sample Authors", "<year> <copyright holders>"),
        },
        [],
    ),
    "no-grant": ({}, []),
    "not-declared": ({"LICENSE": MIT_GRANT, "README.md": LINKED_README}, ["license_grant:LICENSE"]),
    "release-not-expression": (
        {
            "LICENSE": MIT_GRANT,
            "README.md": LINKED_README,
            ".ethos/release.toml": _release("MIT License"),
        },
        ["license_grant:LICENSE"],
    ),
    "project-table": (
        {**_MIT, "pyproject.toml": _project('{ text = "MIT" }')},
        ["license_grant:LICENSE"],
    ),
    "restated": ({**_MIT, ".ethos/release.toml": _release("CC-BY-4.0")}, [_RELEASE_KEY]),
    "empty": ({**_MIT, "LICENSE": ""}, ["license_grant:LICENSE"]),
    "proprietary": (
        {
            "LICENSE": _PROPRIETARY,
            "README.md": LINKED_README,
            "package.json": _package("MIT"),
            "pyproject.toml": _project('"LicenseRef-Proprietary"'),
        },
        ["license_metadata:package.json"],
    ),
    "metadata-disagrees": (
        {**_MIT, "package.json": _package("Apache-2.0"), "package-lock.json": _lock(1)},
        ["license_metadata:package.json", "license_metadata:package-lock.json"],
    ),
    "lock-agrees": (
        {**_MIT, "package.json": _package("Apache-2.0"), "package-lock.json": _lock("MIT")},
        ["license_metadata:package.json"],
    ),
    "release-declares": (
        {
            "LICENSE": _CC_BY,
            "README.md": LINKED_README,
            ".ethos/release.toml": _release("CC-BY-4.0"),
        },
        [],
    ),
    "release-unlinked": (
        {"LICENSE": _CC_BY, ".ethos/release.toml": _release("CC-BY-4.0")},
        ["license_entry:README.md"],
    ),
    "npm-reference": (
        {
            "LICENSE": _CC_BY,
            "README.md": LINKED_README,
            "package.json": _package("SEE LICENSE IN LICENSE"),
            ".ethos/release.toml": _release("CC-BY-4.0"),
        },
        [],
    ),
    "declared-without-grant": ({"package.json": _package("MIT")}, ["license_grant:LICENSE"]),
    "release-without-grant": ({".ethos/release.toml": _release("MIT")}, ["license_grant:LICENSE"]),
    "private-unlicensed": ({"package.json": _package("UNLICENSED")}, []),
}


@pytest.mark.parametrize(("changes", "gaps"), _CASES.values(), ids=_CASES)
def test_license_grant_is_declared_linked_and_consistently_stated(
    tmp_path: Path, changes: dict[str, str], gaps: list[str]
) -> None:
    """The repository declares its own license; the paradigm does not judge the text."""
    report = paradigm_report(tmp_path, {**CONFORMING, **changes})
    assert report["required_gaps"] == [f"repository_paradigm_{gap}" for gap in gaps]
