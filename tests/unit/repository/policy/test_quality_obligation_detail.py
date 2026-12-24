"""Bind a refused quality axis to the subjects its evidence did not claim."""

import json
from typing import TYPE_CHECKING

from ethos.repository.policy.quality.obligations import quality_obligation_detail
from ethos.repository.policy.quality.obligations import quality_obligation_gaps
from ethos.result import EthosResult
from ethos.result import apply_payload_budget

if TYPE_CHECKING:
    from pathlib import Path


_TREE = "a" * 40
_REFERENCE = "ethos.adapters.gates.code_quality:behavior_report"
_SUBJECTS = ["src/app.py", "tools/utility.py"]


def _policy(declared: object, axes: tuple[str, ...] = ("behavior",)) -> dict[str, object]:
    """Declare the subjects of each axis that one provider gate proves."""
    return {
        "owner": {
            "quality_floor_version": 2,
            "code_correctness_map": dict.fromkeys(axes, "primary"),
            "quality_subjects": dict.fromkeys(axes, declared),
        },
        "gates": [
            {
                "id": "primary",
                "execution_identity": ["provider", _REFERENCE],
                "execution_mode": "provider",
                "tool_adapter": "ethos",
                "dimensions": list(axes),
            }
        ],
    }


def _check(*selected: str) -> dict[str, object]:
    """Record the gate's passing behavior report over the selected paths."""
    evidence = {"axis": "behavior", "source_tree": _TREE, "selected_paths": list(selected)}
    report = {"verdict": "pass", "quality_evidence": evidence}
    providers = [{"provider": _REFERENCE, "report": report}]
    return {
        "action_id": "primary",
        "stdout": json.dumps({"gate": "primary", "providers": providers}),
    }


def test_an_unproven_axis_names_the_subjects_its_evidence_left_unclaimed() -> None:
    """A reader learns which path is missing without unpacking the gate's report."""
    policy, checks = _policy(_SUBJECTS), (_check(_SUBJECTS[0]),)
    assert quality_obligation_detail(policy, checks, source_tree=_TREE) == {
        "behavior": {
            "gate": "primary",
            "declared_subjects": 2,
            "observed_subjects": 1,
            "unclaimed_count": 1,
            "unclaimed": [_SUBJECTS[1]],
            "extra_count": 0,
            "extra": [],
        }
    }
    assert quality_obligation_gaps(policy, checks, source_tree=_TREE) == (
        "quality_obligation_unproven:behavior",
    )


def test_an_axis_with_an_invalid_declaration_refuses_without_detail() -> None:
    """The declaration is the repair when it is missing, empty, non-string or repeated."""
    observed = _check("src/app.py")
    for declared in ([], ["src/app.py", "src/app.py"], ["src/app.py", 3], None):
        invalid = _policy(declared)
        assert quality_obligation_detail(invalid, (observed,), source_tree=_TREE) == {}
        assert quality_obligation_gaps(invalid, (observed,), source_tree=_TREE) == (
            "quality_obligation_unproven:behavior",
        )


def test_every_declared_subject_claimed_carries_no_detail() -> None:
    """A passing axis adds nothing to the blocked proof's data."""
    policy, checks = _policy(_SUBJECTS), (_check(*_SUBJECTS),)
    assert quality_obligation_detail(policy, checks, source_tree=_TREE) == {}
    assert quality_obligation_gaps(policy, checks, source_tree=_TREE) == ()


def test_a_second_refused_axis_keeps_the_detail_under_the_inline_limit(tmp_path: Path) -> None:
    """Two refused axes with long subjects must not push the detail into a side payload."""
    axes = ("behavior", "static-analysis")
    subjects = [f"publication/records/{'x' * 60}_{index}.py" for index in range(300)]
    detail = quality_obligation_detail(_policy(subjects, axes), (_check(),), source_tree=_TREE)
    assert set(detail) == set(axes)
    for axis, entry in detail.items():
        assert entry["unclaimed_count"] == len(subjects)
        assert entry["unclaimed"], f"{axis} sample must not be empty"

    # The detail travels as one `data` entry; `apply_payload_budget` keeps it inline only while it
    # fits, and the whole point is that it does. Padding makes the overall result exceed the
    # budget, so the entry-level decision is what this asserts.
    blocked = EthosResult(
        command="prove",
        verdict="block",
        state="gapped",
        required_gaps=("quality_obligation_unproven:behavior",),
        data={"quality_obligation_detail": detail, "padding": "p" * 20_000},
    )
    bounded = apply_payload_budget(blocked, root=tmp_path)
    assert "quality_obligation_detail" in bounded.data
    assert "quality_obligation_detail" not in (bounded.bound or {}).get("moved", [])
