"""`ethos status` carries the repository paradigm's verdict, required gaps and reported gaps."""

import json
from typing import TYPE_CHECKING
from typing import cast

from ethos.application.inspection import inspect_repository
from ethos.domain.status import audit_for_root
from ethos.repository.paradigm.templates import CHOOSER
from ethos.repository.paradigm.templates import PATHS
from ethos.result import EthosResult
from ethos.result import apply_payload_budget
from ethos.result import expand_result
from tests.support.governed_repository import commit_active_change
from tests.support.governed_repository import commit_fixture
from tests.support.governed_repository import commit_fixture_file
from tests.support.governed_repository import git
from tests.support.governed_repository import prepared_work_lane
from tests.support.governed_repository import start_adopted_candidate
from tests.support.governed_repository import write_test_profile

if TYPE_CHECKING:
    from pathlib import Path

_REQUIRED = "repository_paradigm_text_normalization:.gitattributes"
_REPORTED = "repository_paradigm_agents_entry:AGENTS.md"
_FORGE = "repository_paradigm_forge_templates:"
_FORGE_GAPS = [
    *[f"{_FORGE}{path}" for path in PATHS["github"].values()],
    f"{_FORGE}{CHOOSER}",
    *[f"{_FORGE}{path}" for path in PATHS["gitlab"].values()],
]


def test_a_required_paradigm_gap_blocks_status(tmp_path: Path) -> None:
    """A tree that omits a required protocol carrier does not report a passing status."""
    repo, _candidate = start_adopted_candidate(tmp_path)
    before = inspect_repository(repo).to_dict()
    assert before["verdict"] == "pass", before["required_gaps"]

    (repo / ".gitattributes").unlink()
    git(repo, "add", "-A")
    commit_fixture(repo, "chore: drop the protocol carrier")
    after = inspect_repository(repo).to_dict()

    assert _REQUIRED in after["required_gaps"]
    assert (after["verdict"], after["state"]) == ("block", "blocked")
    paradigm = after["data"]["paradigm"]
    # Nothing else blocks, so status names the paradigm's repair as its next step.
    assert paradigm["next_action"]
    assert after["next_action"] == paradigm["next_action"]
    assert after["user_decision_required"] is False
    assert paradigm["verdict"] == "block"
    assert _REQUIRED in paradigm["required_gaps"]
    # The status section restates the audit's own paradigm report, never a second judgement.
    audit = cast("dict[str, object]", audit_for_root(repo)["paradigm"])
    assert paradigm["verdict"] == audit["verdict"]
    assert paradigm["required_gaps"] == list(audit["required_gaps"])
    assert paradigm["next_action"] == audit["next_action"]


def test_a_pending_closeout_precedes_the_paradigm_repair(tmp_path: Path) -> None:
    """With a closeout to take and a required paradigm gap, status names the closeout first.

    The closeout moves accepted to the candidate, which may carry the repair itself; the paradigm's
    repair is the next step only when nothing else blocks (review of b0a735de6..27add0225).
    """
    repo, candidate = start_adopted_candidate(tmp_path)
    (repo / ".gitattributes").unlink()
    git(repo, "add", "-A")
    accepted = commit_fixture(repo, "chore: drop the protocol carrier")
    git(candidate, "merge", "--ff-only", accepted)
    commit_fixture_file(candidate, "notes.txt", "pending\n", "docs: one candidate commit")

    payload = inspect_repository(repo).to_dict()

    assert _REQUIRED in payload["data"]["paradigm"]["required_gaps"]
    assert payload["data"]["paradigm"]["next_action"]
    assert "--closeout" in payload["next_action"]


def test_a_blocking_change_selection_precedes_the_paradigm_repair(tmp_path: Path) -> None:
    """A lane whose Change selection blocks keeps that step; a paradigm gap does not replace it.

    The paradigm's repair applies through prewrite, which needs the very selection that blocks, and
    it is no decision for a person (independent review of b0a735de6..27add0225, F1).
    """
    lane = prepared_work_lane(tmp_path).worktree
    commit_active_change(lane, change_id="second-change")
    before = inspect_repository(lane).to_dict()
    assert (
        "openspec_active_change_ambiguous:fixture-change,second-change" in before["required_gaps"]
    )
    assert before["verdict"] == "block"
    assert (before["next_action"], before["user_decision_required"]) == (
        "openspec list --json",
        True,
    )
    assert before["data"]["paradigm"]["required_gaps"] == []

    (lane / ".gitattributes").unlink()
    git(lane, "add", "-A")
    commit_fixture(lane, "chore: drop the protocol carrier")
    after = inspect_repository(lane).to_dict()

    assert _REQUIRED in after["required_gaps"]
    assert after["next_action"] == before["next_action"]
    assert after["next_action"] != after["data"]["paradigm"]["next_action"]
    assert after["user_decision_required"] == before["user_decision_required"]


def test_a_conforming_tree_reports_a_passing_paradigm(tmp_path: Path) -> None:
    """The payload holds the paradigm report, and a conforming tree changes no verdict."""
    repo, _candidate = start_adopted_candidate(tmp_path)
    payload = inspect_repository(repo).to_dict()
    paradigm = payload["data"]["paradigm"]
    assert paradigm["verdict"] == "pass"
    assert paradigm["required_gaps"] == []
    assert payload["verdict"] == "pass"


def test_a_reporting_gap_changes_no_status_verdict(tmp_path: Path) -> None:
    """An obligation the paradigm reports is listed apart, and blocks nothing in status."""
    repo, _candidate = start_adopted_candidate(tmp_path)
    (repo / "AGENTS.md").write_text("# Agent Entry\n\nAnother opening.\n", encoding="utf-8")
    git(repo, "add", "AGENTS.md")
    commit_fixture(repo, "chore: replace the declared opening")

    payload = inspect_repository(repo).to_dict()
    paradigm = payload["data"]["paradigm"]
    assert paradigm["reported_gaps"] == [_REPORTED, *_FORGE_GAPS]
    assert paradigm["required_gaps"] == []
    assert paradigm["verdict"] == "pass"
    assert payload["required_gaps"] == []
    assert payload["verdict"] == "pass"
    assert payload["next_action"] == ""


def test_an_ungoverned_directory_carries_no_paradigm_report(tmp_path: Path) -> None:
    """A directory with no profile is not evaluated against the paradigm."""
    plain = tmp_path / "plain"
    plain.mkdir()
    payload = json.loads(json.dumps(inspect_repository(plain).to_dict()))
    assert "paradigm" not in payload["data"]


def test_a_bounded_status_keeps_the_paradigm_gaps_reachable(tmp_path: Path) -> None:
    """A large paradigm entry never takes a required gap out of the bounded result."""
    large = ["repository_paradigm_agents_entry:AGENTS.md"] * 400
    result = EthosResult.model_validate(
        {
            "command": "status",
            "verdict": "block",
            "state": "blocked",
            "required_gaps": (_REQUIRED,),
            "data": {"paradigm": {"verdict": "block", "required_gaps": large}},
        }
    )
    bounded = apply_payload_budget(result, root=tmp_path)

    assert _REQUIRED in bounded.required_gaps
    assert bounded.data["paradigm"]["verdict"] == "block"
    assert "paradigm" in bounded.bound["partial"]
    full = expand_result(json.loads(bounded.to_json()))
    assert full["data"]["paradigm"]["required_gaps"] == large


def test_a_bounded_status_names_how_many_required_gaps_it_left_out(tmp_path: Path) -> None:
    """A large top-level gap list is halved inline, and the counts and the artifact keep every gap.

    This change feeds every paradigm required gap into `required_gaps`, so a tree with several
    hundred of them meets the budget with the gap list as the last thing to give up. The inline
    payload then holds half; `bound` reports the total and the omitted count, and the detail
    artifact holds all of them (whole-patch review of 53b07691f, finding 1).
    """
    large = tuple(f"{_REQUIRED.rsplit(':', 1)[0]}:file{index}.md" for index in range(400))
    result = EthosResult.model_validate(
        {
            "command": "status",
            "verdict": "block",
            "state": "blocked",
            "required_gaps": large,
            "data": {},
        }
    )
    bounded = apply_payload_budget(result, root=tmp_path)

    assert 0 < len(bounded.required_gaps) < len(large)
    assert bounded.bound is not None
    assert bounded.bound["required_gaps_total"] == len(large)
    assert bounded.bound["omitted_gaps"] == len(large) - len(bounded.required_gaps)
    full = expand_result(json.loads(bounded.to_json()))
    assert list(full["required_gaps"]) == list(large)


def test_a_valid_profile_outside_git_is_still_governed(tmp_path: Path) -> None:
    """A declared profile claims the paradigm, so its missing carriers are required gaps."""
    claimed = tmp_path / "claimed"
    claimed.mkdir()
    write_test_profile(claimed, openspec={"material_paths": ["**"]})
    payload = inspect_repository(claimed).to_dict()
    gap = "repository_paradigm_entry_documents:AGENTS.md"
    assert gap in payload["data"]["paradigm"]["required_gaps"]
    assert gap in payload["required_gaps"]
    assert payload["verdict"] == "block"
