"""A shipped page keeps the links an installed reader can follow, read from the wheel table."""

from typing import TYPE_CHECKING

import pytest

from ethos.repository.registry.docs.health import docs_health_report
from ethos.repository.registry.docs.installed import installed_navigation_gaps
from tests.support.governed_repository import write_file

if TYPE_CHECKING:
    from pathlib import Path

_WHEEL = """[tool.hatch.build.targets.wheel]
packages = ["src/ethos"]

[tool.hatch.build.targets.wheel.force-include]
"docs/guide.md" = "ethos/resources/docs/guide.md"
"docs/gone.md" = "ethos/resources/docs/gone.md"
"rules" = "ethos/resources/rules"
"README.md" = "ethos/README.md"
"""


def _ship(root: Path, guide: str) -> None:
    """Ship a guide, a rule directory and a packaged skill; keep a plan only in the checkout.

    A rule and a skill page each hold one link that the installed package cannot follow.
    """
    write_file(root / "pyproject.toml", _WHEEL)
    write_file(root / "docs/guide.md", guide)
    write_file(root / "docs/plan.md", "# Plan\n")
    write_file(root / "README.md", "# Readme\n")
    write_file(root / "rules/a.md", "# A\n")
    write_file(root / "rules/my rule.md", "# Mine\n")
    write_file(root / "rules/b.md", "# B\n\n[plan](../docs/plan.md)\n")
    write_file(root / "src/ethos/resources/skills/s/SKILL.md", "# S\n\n[A](../../rules/a.md)\n")
    write_file(root / "src/ethos/resources/skills/s/more.md", "[readme](../../../README.md)\n")


def test_a_shipped_page_reports_each_link_an_installed_reader_cannot_follow(
    tmp_path: Path,
) -> None:
    """A shipped page linked a page that only the checkout holds (`documentation-vocabulary-text`).

    Pages come from a carried file, a carried directory and the package; a link is decoded, loses
    its fragment and query, and may leave the resource root and enter it again.
    """
    _ship(
        tmp_path,
        "# Guide\n\n[Plan](plan.md), [rules](../rules/), [rule](../rules/a.md#a),"
        " [mine](<../rules/my rule.md>), [query](../rules/a.md?plain=1),"
        " [again](../../resources/rules/a.md), [skill](../skills/s/SKILL.md),"
        " [site](https://example.org), [file](ftp://example.org/x), [top](#guide),"
        ' [source plan](plan.md "source-only"), [**source** plan](plan.md "source-only"),'
        ' [plan](plan.md "source-only"), [gone](gone.md), [readme](../../README.md).\n',
    )

    assert installed_navigation_gaps(tmp_path, None) == [
        "installed_navigation_unresolved:docs/guide.md -> plan.md",
        "installed_navigation_unlabelled:docs/guide.md -> plan.md",
        "installed_navigation_unresolved:docs/guide.md -> gone.md",
        "installed_navigation_unresolved:docs/guide.md -> ../../README.md",
        "installed_navigation_unresolved:rules/b.md -> ../docs/plan.md",
        "installed_navigation_unresolved:skills/s/more.md -> ../../../README.md",
    ]


def test_the_registry_report_refuses_the_gap_and_reads_only_tracked_pages(tmp_path: Path) -> None:
    """Only tracked pages are read, as the provider passes them; an unreadable page is unknown."""
    _ship(tmp_path, "# Guide\n\n[Plan](plan.md).\n")
    (tmp_path / "rules/c.md").write_bytes(b"\xff\xfe# C\n")
    tracked = ("docs/guide.md", "rules/a.md", "rules/c.md")

    report = docs_health_report(tmp_path, tracked_documents=tracked)

    required = report["required_gaps"]
    assert isinstance(required, list)
    assert "installed_navigation_unresolved:docs/guide.md -> plan.md" in required
    assert report["verdict"] == "block"
    assert installed_navigation_gaps(tmp_path, tracked) == [
        "installed_navigation_unresolved:docs/guide.md -> plan.md",
        "installed_navigation_unknown:rules/c.md",
    ]


@pytest.mark.parametrize(
    ("manifest", "gaps"),
    [
        (None, []),
        (b'[project]\nname = "p"\n', []),
        (b'[tool.hatch.build.targets.wheel]\npackages = ["src/other"]\n', []),
        (b"not = [toml", ["installed_navigation_unknown:pyproject.toml"]),
        (b"\xff\xfe", ["installed_navigation_unknown:pyproject.toml"]),
    ],
    ids=["no-manifest", "no-wheel", "nothing-below-the-root", "unparsable", "undecodable"],
)
def test_a_repository_that_ships_nothing_below_the_root_reports_nothing(
    tmp_path: Path, manifest: bytes | None, gaps: list[str]
) -> None:
    """An adopter declares no wheel; a manifest that cannot be read is unknown, not a pass."""
    write_file(tmp_path / "docs/guide.md", "[gone](gone.md)\n")
    if manifest is not None:
        (tmp_path / "pyproject.toml").write_bytes(manifest)

    assert installed_navigation_gaps(tmp_path, None) == gaps
