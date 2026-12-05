"""Qualify the paradigm's per-file owner gaps against a tool's canonical carrier."""

from typing import TYPE_CHECKING

import ethos.repository.paradigm.report as paradigm_report
from ethos.contracts.paradigm.declaration import load_repository_paradigm

if TYPE_CHECKING:
    import pytest


def test_a_path_at_its_own_canonical_carrier_is_admitted(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A carrier in its canonical place meets the rule; another place or a foreign file gaps."""
    carrier = ".config/checks/tool/sub/tool.toml"
    paradigm = load_repository_paradigm()
    tool = paradigm.tool[0].model_copy(
        update={"carrier": carrier, "root_names": frozenset({"tool.toml"}), "nested": False}
    )
    narrowed = paradigm.model_copy(update={"tool": (tool,)})
    monkeypatch.setattr(paradigm_report, "load_repository_paradigm", lambda: narrowed)

    def gaps(path: str) -> list[tuple[str, str]]:
        return [(gap.obligation, gap.carrier) for gap in paradigm_report.paradigm_path_gaps(path)]

    assert gaps(carrier) == []
    elsewhere = ".config/checks/tool/archive/tool.toml"
    assert gaps(elsewhere) == [("configuration-owner", elsewhere)]
    foreign = ".config/checks/tool/notes.txt"
    assert gaps(foreign) == [("configuration-carrier", foreign)]
