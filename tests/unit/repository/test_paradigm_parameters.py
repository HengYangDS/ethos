"""A repository's declared parameters reach the adapters of its invocation."""

from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from ethos.contracts.paradigm.declaration import Parameter
from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.paradigm.parameters import parameter
from ethos.repository.paradigm.parameters import parameter_resolution
from ethos.repository.paradigm.parameters import repository_parameters

if TYPE_CHECKING:
    from pathlib import Path


def test_an_invocation_reads_its_repository_values_and_otherwise_the_defaults(
    tmp_path: Path,
) -> None:
    """A bound binding's value applies; an unbound or absent binding keeps every default."""
    (tmp_path / ".ethos").mkdir()
    (tmp_path / ".ethos/rules.toml").write_text("[paradigm.timeout]\ngit_seconds = 10\n")
    assert parameter("timeout", "git_seconds") == 30
    with repository_parameters(tmp_path):
        assert parameter("timeout", "git_seconds") == 10
        assert parameter("timeout", "gate_seconds") == 600
        with repository_parameters(tmp_path / "absent"):
            assert parameter("timeout", "git_seconds") == 30
        assert parameter("timeout", "git_seconds") == 10
    assert parameter("timeout", "git_seconds") == 30


@pytest.mark.parametrize(
    ("declared", "applied", "gaps"),
    [
        ("record_seconds = 2419200\n", 2_419_200, []),
        ("record_seconds = 86400\n", 1_209_600, ["retention-declaration"]),
        ("record_seconds = 40000000\n", 1_209_600, ["retention-declaration"]),
        ("record_seconds = 0\n", 1_209_600, ["retention-declaration"]),
        ("decode_depth = 3\n", 3, []),
        ("decode_depth = 0\n", 6, ["retention-declaration"]),
        ("host_bytes = 1024\n", 1024, []),
    ],
    ids=[
        "floor-raised",
        "floor-lowered",
        "floor-beyond-bound",
        "floor-zero",
        "ordinary-lowered",
        "ordinary-zero",
        "host-budget",
    ],
)
def test_a_retention_floor_rises_without_a_reason_and_never_falls(
    declared: str, applied: int, gaps: list[str]
) -> None:
    """A floor row inverts the ordinary rule; its other rows keep it."""
    resolution = parameter_resolution(
        f"[paradigm.retention]\n{declared}", load_repository_paradigm()
    )
    key = declared.split(" = ", maxsplit=1)[0]
    assert resolution.values["retention"][key] == applied
    assert [gap.obligation for gap in resolution.gaps] == gaps
    assert resolution.deviations == ()


def test_only_a_floor_row_starts_at_0() -> None:
    """A floor row at 0 is no floor; any other row is refused at 0, as its default is positive."""
    row = {"group": "supply", "key": "wait_seconds", "default": 0, "unit": "seconds", "bound": 60}
    assert Parameter.model_validate({**row, "floor": True}).default == 0
    with pytest.raises(ValidationError, match="starts at 0 only as a floor"):
        Parameter.model_validate(row)


@pytest.mark.parametrize(
    ("declared", "applied", "gaps"),
    [
        ("", 0, []),
        ("= 3600", 3600, []),
        ("= 0", 0, ["binding-restatement"]),
        ("= 604801", 0, ["supply-declaration"]),
        ("= -1", 0, ["supply-declaration"]),
    ],
    ids=["default", "declared", "restated", "beyond-bound", "negative"],
)
def test_ethos_release_waits_for_nothing_unless_declared(
    declared: str, applied: int, gaps: list[str]
) -> None:
    """ETHOS's own release age starts at 0 and only rises within its bound, without a reason."""
    rules = f"[paradigm.supply]\nethos_release_age_seconds {declared}\n" if declared else None
    resolution = parameter_resolution(rules, load_repository_paradigm())
    assert resolution.values["supply"]["ethos_release_age_seconds"] == applied
    assert [gap.obligation for gap in resolution.gaps] == gaps
    assert resolution.deviations == ()
