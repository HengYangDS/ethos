"""A gapped proof plan states the repair of its gaps and their remediation."""

from typing import TYPE_CHECKING

import pytest

from ethos.adapters.mutation.remediation.guidance import remediation_for_gaps
from ethos.contracts.codes.gaps import repair_for
from tests.unit.cli.test_proof_command import _arrange
from tests.unit.cli.test_proof_command import _options
from tests.unit.cli.test_proof_command import _plan
from tests.unit.cli.test_proof_command import _prove

if TYPE_CHECKING:
    from pathlib import Path


@pytest.mark.parametrize(
    ("gate", "gaps", "next_action"),
    [
        ((), ("quality_gate_undeclared:behavior",), repair_for("quality_gate_undeclared:behavior")),
        ((), ("gate_runtime_missing:repository-python",), ""),
        (("gate",), ("quality_obligation_unproven:behavior", "plan_gap"), ""),
    ],
)
def test_a_gapped_plan_carries_the_repair_and_remediation_of_its_gaps(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    gate: tuple[str, ...],
    gaps: tuple[str, ...],
    next_action: str,
) -> None:
    """The next action takes the registered repair, then the hint, and data carries the hints."""
    _repo, emitted = _arrange(monkeypatch, tmp_path, plan=_plan(gaps=gaps))

    _prove(_options(gate=gate), root=tmp_path, json_output=True)

    hints = remediation_for_gaps(gaps)
    assert emitted[-1].next_action == (next_action or str(hints[0]["next_action"]))
    assert [dict(item) for item in emitted[-1].data.get("remediation", ())] == hints
