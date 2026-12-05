"""The hosted observation states a head's rehearsal behind the opt-in, and nothing moves with it."""

import json
import subprocess
from typing import TYPE_CHECKING

from ethos.application.publication.hosted import REHEARSAL_OBLIGATION
from ethos.contracts.codes.gaps import repair_for
from ethos.contracts.paradigm.declaration import load_repository_paradigm
from tests.support.ethos_cli_runner import full_result
from tests.support.ethos_cli_runner import run_ethos_raw
from tests.support.governed_repository import adopt_and_commit
from tests.support.governed_repository import git
from tests.support.governed_repository import init_git_repo
from tests.unit.cli.land.publication.support import TAG_REF
from tests.unit.cli.land.publication.support import branch_publication
from tests.unit.cli.land.publication.support import branch_publication_fixture
from tests.unit.cli.land.publication.support import released_while_gitlab_was_away
from tests.unit.cli.land.publication.test_hosted_runs import URLS
from tests.unit.cli.land.publication.test_hosted_runs import recorded_forge
from tests.unit.cli.land.publication.test_hosted_runs import run_row

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

_OPT_IN = '\n[release.rehearsal]\npeer = "github"\n'


def _dispatched(
    state: str, run: int = 7, created: str = "2026-12-03T10:00:00Z", head: str = ""
) -> dict[str, object]:
    """Return one dispatched run row of the head, with the fields an opt-in reads."""
    row = (
        run_row("github", state, run=run, head=head) if head else run_row("github", state, run=run)
    )
    return {**row, "event": "workflow_dispatch", "createdAt": created, "attempt": 1}


def _verdict(state: str) -> dict[str, object]:
    """Return the verdict job's row under the workflow's own job name."""
    word = {"passed": "success", "failed": "failure", "skipped": "skipped"}[state]
    return {"name": "release rehearsal", "status": "completed", "conclusion": word}


def _repository(tmp_path: Path, *, opt_in: bool = False) -> tuple[Path, str]:
    """Adopt one repository whose two CI peers name their web repositories."""
    repo = init_git_repo(tmp_path / "repo")
    adopt_and_commit(repo)
    for peer, url in URLS.items():
        git(repo, "remote", "add", peer, f"{url}.git")
    if opt_in:
        binding = repo / ".ethos/release.toml"
        binding.write_text(binding.read_text(encoding="utf-8") + _OPT_IN, encoding="utf-8")
    return repo, git(repo, "rev-parse", "HEAD")


def _settled(result: dict[str, object]) -> tuple[object, object, object]:
    """Return the three fields that no rehearsal may move."""
    return (result["verdict"], result["required_gaps"], result["next_action"])


def _passed_answers(head: str) -> dict[str, object]:
    """Answer each peer with one passed run; github's run is a dispatch with a passing verdict."""
    return {
        "gitlab": ([run_row("gitlab", "passed", head=head)], []),
        "github": ([_dispatched("passed", head=head)], [_verdict("passed")]),
    }


def _observe(repo: Path) -> dict[str, object]:
    """Run the explicit hosted observation over one repository."""
    return full_result(run_ethos_raw("publish", "--observe-hosted", "--json", cwd=repo))


def test_the_explicit_observation_states_a_passed_rehearsal(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """With the opt-in the observation names the peer, the run and its attempt, and no gap."""
    repo, head = _repository(tmp_path)
    recorded_forge(monkeypatch, _passed_answers(head))
    before = _observe(repo)
    assert "rehearsal" not in before["data"]["hosted_observation"]
    repo, head = _repository(tmp_path / "opted", opt_in=True)
    commands = recorded_forge(monkeypatch, _passed_answers(head))
    after = _observe(repo)
    member = after["data"]["hosted_observation"]["rehearsal"]
    assert (member["peer"], member["state"], member["run"], member["attempt"]) == (
        "github",
        "passed",
        "7",
        1,
    )
    assert "gap" not in member
    # A clean entry of two CI peers with the member stays inline.
    assert len(json.dumps(after["data"]["hosted_observation"], indent=2)) < 1024
    # The rehearsal cost its own listing and one read of the verdict job's run.
    assert len(commands) == 4
    # Nothing moves: the verdict, the required gaps and the next action are the same facts.
    assert _settled(after) == _settled(before)


def test_a_newer_failed_rehearsal_names_its_gap(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The newest dispatch decides whatever an older one said, and a failure carries its gap."""
    repo, head = _repository(tmp_path, opt_in=True)
    rows = [
        _dispatched("failed", run=9, created="2026-12-03T12:00:00Z", head=head),
        _dispatched("passed", run=8, created="2026-12-03T10:00:00Z", head=head),
    ]
    recorded_forge(
        monkeypatch,
        {
            "gitlab": ([run_row("gitlab", "passed", head=head)], []),
            "github": (rows, [_verdict("failed")]),
        },
    )
    observation = _observe(repo)["data"]["hosted_observation"]
    member = observation["rehearsal"]
    assert (member["state"], member["run"], member["gap"]) == (
        "failed",
        "9",
        "release_rehearsal_unproven:failed",
    )


def test_no_rehearsal_run_states_missing_with_its_gap(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A head whose runs are no dispatch holds no rehearsal: `missing`, never a pass."""
    repo, head = _repository(tmp_path)
    answers = {
        "gitlab": ([run_row("gitlab", "passed", head=head)], []),
        "github": ([run_row("github", "passed", head=head)], []),
    }
    recorded_forge(monkeypatch, answers)
    before = _observe(repo)
    repo, head = _repository(tmp_path / "opted", opt_in=True)
    answers = {
        "gitlab": ([run_row("gitlab", "passed", head=head)], []),
        "github": ([run_row("github", "passed", head=head)], []),
    }
    recorded_forge(monkeypatch, answers)
    after = _observe(repo)
    member = after["data"]["hosted_observation"]["rehearsal"]
    assert (member["state"], member["run"], member["attempt"]) == ("missing", None, None)
    assert member["gap"] == "release_rehearsal_unproven:missing"
    assert _settled(after) == _settled(before)


def test_a_running_rehearsal_states_running_with_its_gap(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An unconcluded dispatch states `running`; its jobs cannot yet tell what it is."""
    repo, head = _repository(tmp_path, opt_in=True)
    recorded_forge(
        monkeypatch,
        {
            "gitlab": ([run_row("gitlab", "passed", head=head)], []),
            "github": ([_dispatched("running", run=9, head=head)], []),
        },
    )
    member = _observe(repo)["data"]["hosted_observation"]["rehearsal"]
    assert (member["state"], member["run"], member["gap"]) == (
        "running",
        "9",
        "release_rehearsal_unproven:running",
    )


def test_a_refused_answer_states_unknown_with_its_gap(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A refused read is `unknown`, never a pass, and the observation still carries no stderr."""
    repo, head = _repository(tmp_path, opt_in=True)
    recorded_forge(
        monkeypatch,
        {
            "gitlab": ([run_row("gitlab", "passed", head=head)], []),
            "github": subprocess.CompletedProcess((), 1, "", "authentication required"),
        },
    )
    observation = _observe(repo)["data"]["hosted_observation"]
    member = observation["rehearsal"]
    assert (member["state"], member["gap"]) == ("unknown", "release_rehearsal_unproven:unknown")
    # The member says why and names the query to run by hand, as an unknown peer does.
    assert member["reason"] == "provider_query_failed"
    assert str(member["next_action"]).startswith("gh run list ")
    assert "authentication" not in str(observation)


def test_a_table_naming_an_unresolvable_peer_states_unknown(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A table whose peer this binding does not declare states unknown and reads no forge."""
    repo, head = _repository(tmp_path)
    binding = repo / ".ethos/release.toml"
    binding.write_text(
        binding.read_text(encoding="utf-8") + '\n[release.rehearsal]\npeer = "nowhere"\n',
        encoding="utf-8",
    )
    commands = recorded_forge(monkeypatch, _passed_answers(head))
    member = _observe(repo)["data"]["hosted_observation"]["rehearsal"]
    assert (member["peer"], member["state"], member["run"], member["attempt"]) == (
        "nowhere",
        "unknown",
        None,
        None,
    )
    assert member["gap"] == "release_rehearsal_unproven:unknown"
    # No peer to read: the observation costs the two CI peers' listings and nothing more.
    assert len(commands) == 2


def test_without_the_opt_in_no_command_runs_for_a_rehearsal(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A binding that declares no rehearsal table costs no provider command and names none."""
    repo, head = _repository(tmp_path)
    commands = recorded_forge(monkeypatch, _passed_answers(head))
    observation = _observe(repo)["data"]["hosted_observation"]
    assert "rehearsal" not in observation
    assert len(commands) == 2


def test_the_landing_preview_reads_no_rehearsal(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The preview states each peer's runs and nothing of a rehearsal, even with the opt-in."""
    repo, head = _repository(tmp_path, opt_in=True)
    commands = recorded_forge(monkeypatch, _passed_answers(head))
    preview = full_result(run_ethos_raw("land", "--json", cwd=repo))
    observation = preview["data"]["hosted_observation"]
    assert "rehearsal" not in observation
    assert len(commands) == 2


def test_the_release_branch_probe_reads_no_rehearsal(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The probe of the release branch reads no rehearsal, even with the opt-in."""
    repo, _peers, head = branch_publication_fixture(tmp_path, accepted=True)
    for peer, url in URLS.items():
        git(repo, "config", "--local", f"remote.{peer}.forgeRepository", url)
    binding = repo / ".ethos/release.toml"
    binding.write_text(binding.read_text(encoding="utf-8") + _OPT_IN, encoding="utf-8")
    commands = recorded_forge(monkeypatch, _passed_answers(head))
    probe = branch_publication(repo, head, target_ref="refs/heads/main")
    observation = probe["data"]["hosted_observation"]
    assert "rehearsal" not in observation
    assert len(commands) == 2


def test_a_release_tag_probe_states_the_rehearsal_and_moves_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The tag probe carries the rehearsal, `passed` then `missing`, and no verdict moves."""
    repo, _peers, head, accepted = released_while_gitlab_was_away(tmp_path)
    for peer, url in URLS.items():
        git(repo, "config", "--local", f"remote.{peer}.forgeRepository", url)
    recorded_forge(monkeypatch, _passed_answers(head))
    before = branch_publication(repo, accepted, "--peer", "github", target_ref=TAG_REF)
    assert "rehearsal" not in before["data"]["hosted_observation"]
    binding = repo / ".ethos/release.toml"
    binding.write_text(binding.read_text(encoding="utf-8") + _OPT_IN, encoding="utf-8")
    commands = recorded_forge(monkeypatch, _passed_answers(head))
    after = branch_publication(repo, accepted, "--peer", "github", target_ref=TAG_REF)
    member = after["data"]["hosted_observation"]["rehearsal"]
    assert (member["peer"], member["state"], member["run"]) == ("github", "passed", "7")
    assert "gap" not in member
    # A clean entry of two CI peers with the member stays inline.
    assert len(json.dumps(after["data"]["hosted_observation"], indent=2)) < 1024
    # The rehearsal cost its own listing and one read of the verdict job's run.
    assert len(commands) == 4
    # Nothing moves: the verdict, the required gaps and the next action are the same facts.
    assert _settled(after) == _settled(before)
    # A tagged head with no rehearsal carries `missing` and its gap; still no verdict moves.
    recorded_forge(
        monkeypatch,
        {
            "gitlab": ([run_row("gitlab", "passed", head=head)], []),
            "github": ([run_row("github", "passed", head=head)], []),
        },
    )
    missing = branch_publication(repo, accepted, "--peer", "github", target_ref=TAG_REF)
    member = missing["data"]["hosted_observation"]["rehearsal"]
    assert (member["state"], member["gap"]) == (
        "missing",
        "release_rehearsal_unproven:missing",
    )
    assert _settled(missing) == _settled(before)


def test_the_rehearsal_rule_is_listed_as_reporting_and_refuses_nothing() -> None:
    """The rule sits in the paradigm's reporting list: armed is false and its gap has a repair.

    The probe's refusing branch is gated on `armed`, so while the name is listed it cannot run;
    the tag-probe cases above pin that no verdict, gap or next action moves with the member.
    """
    paradigm = load_repository_paradigm()
    assert not paradigm.armed(REHEARSAL_OBLIGATION)
    assert repair_for("release_rehearsal_unproven")
