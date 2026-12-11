"""Bind a refused quality axis to the subjects its evidence did not claim."""

import json

from ethos.repository.policy.quality.obligations import quality_obligation_detail
from ethos.repository.policy.quality.obligations import quality_obligation_gaps


def test_an_unproven_axis_names_the_subjects_its_evidence_left_unclaimed() -> None:
    """A reader learns which path is missing without unpacking the gate's report."""
    tree = "a" * 40
    reference = "ethos.adapters.gates.code_quality:behavior_report"
    subjects = ["src/app.py", "tools/utility.py"]
    policy = {
        "owner": {
            "quality_floor_version": 2,
            "code_correctness_map": {"behavior": "primary"},
            "quality_subjects": {"behavior": subjects},
        },
        "gates": [
            {
                "id": "primary",
                "execution_identity": ["provider", reference],
                "execution_mode": "provider",
                "tool_adapter": "ethos",
                "dimensions": ["behavior"],
            }
        ],
    }

    def check(path: str) -> dict[str, object]:
        report = {
            "verdict": "pass",
            "quality_evidence": {"axis": "behavior", "source_tree": tree, "selected_paths": [path]},
        }
        return {
            "action_id": "primary",
            "stdout": json.dumps(
                {"gate": "primary", "providers": [{"provider": reference, "report": report}]}
            ),
        }

    unclaimed_one = quality_obligation_detail(policy, (check(subjects[0]),), source_tree=tree)
    assert unclaimed_one == {
        "behavior": {
            "gate": "primary",
            "declared_subjects": 2,
            "observed_subjects": 1,
            "unclaimed_count": 1,
            "unclaimed": [subjects[1]],
            "extra_count": 0,
            "extra": [],
        }
    }
    assert quality_obligation_gaps(policy, (check(subjects[0]),), source_tree=tree) == (
        "quality_obligation_unproven:behavior",
    )


def test_an_axis_with_an_invalid_declaration_refuses_without_detail() -> None:
    """The declaration is the repair when it is missing, empty, non-string or repeated."""
    tree = "a" * 40
    reference = "ethos.adapters.gates.code_quality:behavior_report"

    def policy(declared: object) -> dict[str, object]:
        return {
            "owner": {
                "quality_floor_version": 2,
                "code_correctness_map": {"behavior": "primary"},
                "quality_subjects": {"behavior": declared},
            },
            "gates": [
                {
                    "id": "primary",
                    "execution_identity": ["provider", reference],
                    "execution_mode": "provider",
                    "tool_adapter": "ethos",
                    "dimensions": ["behavior"],
                }
            ],
        }

    report = {
        "verdict": "pass",
        "quality_evidence": {
            "axis": "behavior",
            "source_tree": tree,
            "selected_paths": ["src/app.py"],
        },
    }
    observed = {
        "action_id": "primary",
        "stdout": json.dumps(
            {"gate": "primary", "providers": [{"provider": reference, "report": report}]}
        ),
    }

    for declared in ([], ["src/app.py", "src/app.py"], ["src/app.py", 3], None):
        invalid = policy(declared)
        assert quality_obligation_detail(invalid, (observed,), source_tree=tree) == {}
        assert quality_obligation_gaps(invalid, (observed,), source_tree=tree) == (
            "quality_obligation_unproven:behavior",
        )


def test_every_declared_subject_claimed_carries_no_detail() -> None:
    """A passing axis adds nothing to the blocked proof's data."""
    tree = "a" * 40
    reference = "ethos.adapters.gates.code_quality:behavior_report"
    subjects = ["src/app.py", "tools/utility.py"]
    policy = {
        "owner": {
            "quality_floor_version": 2,
            "code_correctness_map": {"behavior": "primary"},
            "quality_subjects": {"behavior": subjects},
        },
        "gates": [
            {
                "id": "primary",
                "execution_identity": ["provider", reference],
                "execution_mode": "provider",
                "tool_adapter": "ethos",
                "dimensions": ["behavior"],
            }
        ],
    }
    report = {
        "verdict": "pass",
        "quality_evidence": {"axis": "behavior", "source_tree": tree, "selected_paths": subjects},
    }
    observed = {
        "action_id": "primary",
        "stdout": json.dumps(
            {"gate": "primary", "providers": [{"provider": reference, "report": report}]}
        ),
    }

    assert quality_obligation_detail(policy, (observed,), source_tree=tree) == {}
    assert quality_obligation_gaps(policy, (observed,), source_tree=tree) == ()
