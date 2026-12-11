"""`ethos status` carries the repository paradigm's verdict, required gaps and reported gaps."""

import json
from typing import TYPE_CHECKING
from typing import cast

from ethos.application.inspection import inspect_repository
from ethos.domain.status import audit_for_root
from ethos.result import EthosResult
from ethos.result import apply_payload_budget
from ethos.result import expand_result
from tests.support.governed_repository import commit_fixture
from tests.support.governed_repository import git
from tests.support.governed_repository import start_adopted_candidate

if TYPE_CHECKING:
    from pathlib import Path

_REQUIRED = "repository_paradigm_text_normalization:.gitattributes"
_REPORTED = "repository_paradigm_agents_entry:AGENTS.md"
# The smallest declaration that loads as a valid profile, with no proof gate to run.
_PROFILE = 'profile_id = "claimed"\n\n[openspec]\nmaterial_paths = ["**"]\n'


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
    assert after["verdict"] != "pass"
    paradigm = after["data"]["paradigm"]
    assert paradigm["verdict"] != "pass"
    assert _REQUIRED in paradigm["required_gaps"]
    # The status section restates the audit's own paradigm report, never a second judgement.
    audit = cast("dict[str, object]", audit_for_root(repo)["paradigm"])
    assert paradigm["verdict"] == audit["verdict"]
    assert paradigm["required_gaps"] == list(audit["required_gaps"])
    assert paradigm["next_action"] == audit["next_action"]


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
    assert paradigm["reported_gaps"] == [_REPORTED]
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


def test_a_valid_profile_outside_git_is_still_governed(tmp_path: Path) -> None:
    """A declared profile claims the paradigm, so its missing carriers are required gaps."""
    claimed = tmp_path / "claimed"
    (claimed / ".ethos").mkdir(parents=True)
    (claimed / ".ethos/profile.toml").write_text(_PROFILE, encoding="utf-8")
    payload = inspect_repository(claimed).to_dict()
    gap = "repository_paradigm_entry_documents:AGENTS.md"
    assert gap in payload["data"]["paradigm"]["required_gaps"]
    assert gap in payload["required_gaps"]
    assert payload["verdict"] != "pass"
