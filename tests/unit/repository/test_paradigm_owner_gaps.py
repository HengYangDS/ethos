"""Qualify the paradigm's per-file owner gaps against a tool's canonical carrier."""

from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.paradigm.report import _owner_file_gaps as owner_file_gaps


def test_a_path_at_its_own_canonical_carrier_is_admitted() -> None:
    """A carrier in its canonical place meets the rule; another place or a foreign file gaps."""
    carrier = ".config/checks/tool/sub/tool.toml"
    paradigm = load_repository_paradigm()
    tool = paradigm.tool[0].model_copy(
        update={"carrier": carrier, "root_names": frozenset({"tool.toml"}), "nested": False}
    )
    narrowed = paradigm.model_copy(update={"tool": (tool,)})
    owners = narrowed.owner_directories()

    def gaps(path: str) -> list[tuple[str, str]]:
        parts = path.removeprefix(".config/").split("/")
        return [
            (gap.obligation, gap.carrier) for gap in owner_file_gaps(narrowed, owners, path, parts)
        ]

    assert gaps(carrier) == []
    elsewhere = ".config/checks/tool/archive/tool.toml"
    assert gaps(elsewhere) == [("configuration-owner", elsewhere)]
    foreign = ".config/checks/tool/notes.txt"
    assert gaps(foreign) == [("configuration-carrier", foreign)]
