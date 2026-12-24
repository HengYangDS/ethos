"""`ethos forge` reads one derivation of a peer's coordinates and retries a GitLab job once."""

import json
import subprocess
from typing import TYPE_CHECKING

import pytest
from filelock import FileLock
from filelock import Timeout

import ethos.adapters.process as process
import ethos.application.forge as forge
from tests.support.ethos_cli_runner import full_result
from tests.support.ethos_cli_runner import run_ethos_raw
from tests.support.governed_repository import adopt_and_commit
from tests.support.governed_repository import git
from tests.support.governed_repository import init_git_repo

if TYPE_CHECKING:
    from pathlib import Path

HEAD = "a" * 40
URLS = {"github": "https://hub.test/team/repo", "gitlab": "https://lab.test:8443/group/sub/repo"}
JOB = "projects/group%2Fsub%2Frepo/jobs/7"


def _job(status: str = "failed", *, job: int = 7, head: str = HEAD) -> dict[str, object]:
    """Return one job as GitLab answers it, with a member that ETHOS does not read."""
    members = {"commit": {"id": head}, "pipeline": {"id": 3}, "web_url": "https://lab.test/x"}
    return {"id": job, "name": "unit", "status": status, **members}


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """Adopt one repository whose two declared peers name their web repositories."""
    root = init_git_repo(tmp_path / "repo")
    adopt_and_commit(root, docs_only=False)
    for peer, url in URLS.items():
        git(root, "remote", "add", peer, f"{url}.git")
    return root


def _forge(monkeypatch: pytest.MonkeyPatch, **answers: object) -> list[str]:
    """Answer the job's `read` and its `retry`; return which of them was asked, in order."""
    native, asked = process.run_command, []

    def provider_process(root, command, **kwargs):
        if command[0] != "glab":
            return native(root, command, **kwargs)
        # A bounded query that no prompt can hold, sent to the peer's own host.
        assert (kwargs["stdin"], kwargs["timeout"]) == ("", 60)
        assert kwargs["env"]["GITLAB_HOST"] == "https://lab.test:8443"
        read = command == ("glab", "api", JOB)
        assert read or command == ("glab", "api", "-X", "POST", f"{JOB}/retry")
        asked.append("read" if read else "retry")
        answer = answers[asked[-1]]
        if isinstance(answer, Exception):
            raise answer
        text = answer if isinstance(answer, str) else json.dumps(answer)
        return subprocess.CompletedProcess(command, int(answer is None), text, "secret stderr")

    monkeypatch.setattr(process, "run_command", provider_process)
    return asked


def _run(repo: Path, *argv: str) -> dict[str, object]:
    """Run one forge command and return its full result; its exit follows its verdict."""
    completed = run_ethos_raw("forge", *argv, "--json", cwd=repo)
    result = full_result(completed)
    assert completed.returncode == (0 if result["verdict"] == "pass" else 1)
    assert "secret" not in completed.stdout
    return result


def _retry(repo: Path, *options: str, head: str = HEAD, peer: str = "gitlab") -> dict[str, object]:
    argv = ("--peer", peer, "--job", "7", "--expect-head", head)
    return _run(repo, "job", "retry", *argv, *options)


APPLY = ("--apply", "--authorize")


@pytest.mark.parametrize(
    ("peer", "path", "base", "project"),
    [
        ("github", "team/repo", "https://hub.test", "team%2Frepo"),
        ("gitlab", "group/sub/repo", "https://lab.test:8443", "group%2Fsub%2Frepo"),
    ],
)
def test_a_declared_peer_answers_all_its_coordinates(
    repo: Path, peer: str, path: str, base: str, project: str
) -> None:
    """One answer holds every coordinate, read from the remote that the peer declares."""
    data = _run(repo, "target", "--peer", peer)["data"]
    coordinates = {"web_url": URLS[peer], "repository": path, "api_base": base, "project": project}
    assert data == {"peer": peer, "provider": peer, **coordinates}


def test_a_peer_reached_over_ssh_answers_once_its_local_key_is_set(repo: Path) -> None:
    """The refusal names the key, and the key alone resolves the peer."""
    git(repo, "remote", "set-url", "gitlab", "git@example.test:group/sub/repo.git")
    refused = _run(repo, "target", "--peer", "gitlab")
    assert refused["required_gaps"] == ["forge_repository_unresolved:gitlab"]
    assert "remote.gitlab.forgeRepository" in refused["next_action"]
    git(repo, "config", "--local", "remote.gitlab.forgeRepository", URLS["gitlab"])
    assert _run(repo, "target", "--peer", "gitlab")["data"]["web_url"] == URLS["gitlab"]


def test_an_undeclared_peer_and_a_job_of_a_github_peer_are_refused(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Neither refusal asks a forge anything."""
    asked = _forge(monkeypatch)
    unknown = _run(repo, "target", "--peer", "elsewhere")
    assert unknown["required_gaps"] == ["publication_peer_unknown:elsewhere"]
    assert unknown["next_action"].endswith("declared here: github, gitlab")
    # A GitHub remote is usually SSH; its missing local key is no reason to name here.
    git(repo, "remote", "set-url", "github", "git@example.test:team/repo.git")
    shown = _run(repo, "job", "show", "--peer", "github", "--job", "7")
    for refused in (shown, _retry(repo, peer="github"), _retry(repo, *APPLY, peer="github")):
        assert refused["required_gaps"] == ["forge_job_action_unsupported:github"]
    assert asked == []


def test_a_retry_that_never_gets_the_lock_is_refused_and_not_posted(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The holder may be recording the same job, so nothing is asked of the forge."""
    asked = _forge(monkeypatch, read=_job())
    monkeypatch.setattr(forge, "seconds", lambda _name: 0)
    with FileLock(repo / ".git/ethos/forge-retry.lock", preserve_lock_file=True):
        assert _retry(repo, *APPLY)["required_gaps"] == ["forge_job_retry_busy"]
    assert asked == ["read"]


def test_a_job_is_read_by_its_id(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The answer keeps the provider's word beside what the word means."""
    _forge(monkeypatch, read=_job("canceling"))
    job = _run(repo, "job", "show", "--peer", "gitlab", "--job", "7")["data"]["job"]
    known = {"id": 7, "name": "unit", "head": HEAD, "pipeline": 3}
    assert job == {**known, "status": "canceling", "state": "failed"}


@pytest.mark.parametrize(
    "answer",
    [None, "<html>", [], {"id": 7}, _job(job=8), subprocess.TimeoutExpired("glab", 60)],
    ids=["refused", "unparsable", "list", "partial", "other-job", "late"],
)
def test_an_answer_that_names_no_job_is_unknown(
    repo: Path, monkeypatch: pytest.MonkeyPatch, answer: object
) -> None:
    """A read that states nothing is no state, and a retry behind it is never posted."""
    asked = _forge(monkeypatch, read=answer)
    for result in (
        _run(repo, "job", "show", "--peer", "gitlab", "--job", "7"),
        _retry(repo, *APPLY),
    ):
        assert (result["verdict"], result["required_gaps"]) == (
            "unknown",
            ["provider_query_failed:gitlab"],
        )
    assert asked == ["read", "read"]


@pytest.mark.parametrize(
    ("status", "head", "gap"),
    [
        ("running", "b" * 40, "forge_job_head_mismatch"),
        ("running", HEAD, "forge_job_not_retryable:running"),
        ("success", HEAD, "forge_job_not_retryable:success"),
        ("canceling", HEAD, "forge_job_not_retryable:canceling"),
    ],
)
def test_a_job_that_may_not_be_retried_is_refused_before_a_write(
    repo: Path, monkeypatch: pytest.MonkeyPatch, status: str, head: str, gap: str
) -> None:
    """The commit is judged first, then the raw word; neither mode writes."""
    asked = _forge(monkeypatch, read=_job(status))
    before = git(repo, "for-each-ref")
    for options in ((), APPLY):
        assert _retry(repo, *options, head=head)["required_gaps"] == [gap]
    assert (asked, git(repo, "for-each-ref")) == (["read", "read"], before)


@pytest.mark.parametrize("status", ["failed", "canceled"])
def test_one_job_is_retried_once(repo: Path, monkeypatch: pytest.MonkeyPatch, status: str) -> None:
    """The probe writes nothing, the apply posts once, and a second apply is refused."""
    asked = _forge(monkeypatch, read=_job(status), retry=_job("pending", job=8))
    before = git(repo, "for-each-ref")
    probe = _retry(repo)
    assert (probe["verdict"], probe["state"], git(repo, "for-each-ref")) == (
        "pass",
        "ready",
        before,
    )
    assert probe["next_action"].endswith(f"--root {repo.as_posix()} --json")
    assert _retry(repo, "--apply")["required_gaps"] == ["authorization_required"]
    assert asked == ["read"]
    # A clone that never wrote local state has no directory for the lock yet.
    assert not (repo / ".git/ethos").exists()
    applied = _retry(repo, *APPLY)
    assert (applied["state"], applied["data"]["job"]["id"]) == ("retried", 8)
    assert (repo / ".git/ethos/forge-retry.lock").exists()
    for options in ((), APPLY):
        assert _retry(repo, *options)["required_gaps"] == ["forge_job_retry_recorded"]
    assert asked == ["read", "read", "retry", "read", "read"]


@pytest.mark.parametrize(
    "refusal", [Timeout("custody"), ValueError("attestation_set_cas_retry_exhausted")]
)
def test_an_outcome_that_cannot_be_recorded_is_unknown_and_not_posted_again(
    repo: Path, monkeypatch: pytest.MonkeyPatch, refusal: Exception
) -> None:
    """The forge took the retry and the record refused it: the next step is a read."""
    asked = _forge(monkeypatch, read=_job(), retry=_job("pending", job=8))
    record = forge.record_attestations

    def refuse_after_the_request(root, attestations):
        if attestations[0].payload.body["state"] != "requested":
            raise refusal
        return record(root, attestations)

    monkeypatch.setattr(forge, "record_attestations", refuse_after_the_request)
    lost = _retry(repo, *APPLY)
    assert (lost["verdict"], lost["state"]) == ("unknown", "outcome_unknown")
    assert _retry(repo, *APPLY)["required_gaps"] == ["forge_job_retry_recorded"]
    assert asked == ["read", "retry", "read"]


def test_a_member_that_cannot_be_built_is_never_a_lost_outcome(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Only the record write is forgiven after the post; a construction defect surfaces."""
    _forge(monkeypatch, read=_job(), retry=_job("pending", job=8))
    real = forge.Attestation

    class Failing:
        @staticmethod
        def issue(fields: dict[str, object]) -> object:
            body = fields["payload"]
            assert isinstance(body, dict)
            if body["body"]["state"] != "requested":
                message = "bad construction"
                raise ValueError(message)
            return real.issue(fields)

    monkeypatch.setattr(forge, "Attestation", Failing)
    with pytest.raises(ValueError, match="bad construction"):
        _retry(repo, *APPLY)


@pytest.mark.parametrize("answer", [None, "<html>", subprocess.TimeoutExpired("glab", 60)])
def test_a_lost_answer_is_recorded_as_unknown_and_never_posted_again(
    repo: Path, monkeypatch: pytest.MonkeyPatch, answer: object
) -> None:
    """The retry may have taken effect, so the next step reads the pipeline."""
    asked = _forge(monkeypatch, read=_job(), retry=answer)
    lost = _retry(repo, *APPLY)
    assert (lost["verdict"], lost["state"]) == ("unknown", "outcome_unknown")
    assert lost["next_action"] == f"glab ci get --repo {URLS['gitlab']} --pipeline-id 3"
    assert _retry(repo, *APPLY)["required_gaps"] == ["forge_job_retry_recorded"]
    assert asked == ["read", "retry", "read"]
    query = ("attestation", "query", "--predicate", "forge:job-retry", "--json")
    assert '"outcome_unknown"' in run_ethos_raw(*query, cwd=repo).stdout
