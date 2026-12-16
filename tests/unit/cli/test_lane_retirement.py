"""Bind retirement commands to exact resources, retained refs and recovery inputs."""

import json
import shlex
from datetime import UTC
from datetime import datetime
from datetime import timedelta
from pathlib import Path

import pytest

import ethos.adapters.repo.git_effects as git_effects
import ethos.application.lane.retirement as retirement
from ethos.adapters.mutation.lane_retirement.operation import load_operation
from ethos.adapters.store.state.lease.lifecycle.transitions import acquire_lease
from ethos.adapters.store.state.lease.projection import observe_lease
from ethos.adapters.store.state.schema import state_database
from ethos.application.catalog import invoke
from tests.support.ethos_cli_runner import run_ethos
from tests.support.ethos_cli_runner import run_ethos_blocked
from tests.support.ethos_cli_runner import run_ethos_raw
from tests.support.governed_repository import adopt_and_commit
from tests.support.governed_repository import commit_fixture
from tests.support.governed_repository import exact_lease
from tests.support.governed_repository import git
from tests.support.governed_repository import init_git_repo
from tests.support.governed_repository import write_test_profile
from tests.support.lane_scenarios import reviewed_entries
from tests.support.runtime_scenarios import install_fixture_hook_runtime


@pytest.mark.parametrize(
    ("command", "options"),
    [
        (("superseded",), ("--path",)),
        ((), ("abandon", "recover", "landed", "superseded", "absorbed-ref")),
        (
            ("absorbed-ref",),
            (
                "--branch",
                "--expect-head",
                "--accepted-head",
                "--authorize",
                "--confirm-irreversible",
                "--apply",
            ),
        ),
    ],
)
def test_retirement_help_exposes_recovery_inputs(command, options):
    completed = run_ethos_raw("lane", "retire", *command, "--help")
    assert completed.returncode == 0, completed.stderr
    assert all(option in completed.stdout for option in options)


def test_an_abandonment_applies_only_through_its_receipt(tmp_path, monkeypatch) -> None:
    """An apply without a receipt keeps its gap and runs nothing; a receipt runs as abandonment."""
    calls: list[dict[str, object]] = []
    ran = {"verdict": "pass", "state": "ready"}
    monkeypatch.setattr(
        retirement, "execute_retirement_operation", lambda **kw: calls.append(kw) or ran
    )
    refused = invoke("lane retire abandon", tmp_path, {"apply": True, "authorize": True})
    invoke("lane retire abandon", tmp_path, {"receipt": "r.json", "receipt_sha256": "0" * 64})

    assert refused.required_gaps == ("lane_retirement_receipt_required",)
    assert [call["expected_mode"] for call in calls] == ["abandon"]


@pytest.mark.parametrize(
    "boundary",
    ["current", "pre_adoption", "dirty", "ignored", "foreign_lease", "stale_head", "locked"],
)
def test_landed_topic_retirement_obeys_the_exact_resource_boundary(
    tmp_path: Path, boundary: str
) -> None:
    """The public command retires only exact, clean, admitted topic resources."""
    repo = init_git_repo(tmp_path / "repo")
    historical = git(repo, "rev-parse", "HEAD")
    adopt_and_commit(repo)
    accepted = git(repo, "rev-parse", "HEAD")
    source = historical if boundary == "pre_adoption" else accepted
    branch = "topic/absorbed"
    worktree = tmp_path / "absorbed"
    git(repo, "worktree", "add", "-b", branch, worktree.as_posix(), source)
    if boundary in {"dirty", "ignored"}:
        (worktree / "unique.txt").write_text("unabsorbed work\n", encoding="utf-8")
        if boundary == "ignored":
            (repo / ".git/info").mkdir(exist_ok=True)
            (repo / ".git/info/exclude").write_text("unique.txt\n")
    elif boundary == "foreign_lease":
        acquire_lease(
            state_database(repo),
            lease=exact_lease(branch=branch, holder_ref="agent:test:case:other"),
        )
    elif boundary == "locked":
        git(repo, "worktree", "lock", worktree.as_posix())
    install_fixture_hook_runtime(repo)

    args = (
        "lane",
        "retire",
        "landed",
        "--branch",
        branch,
        "--root",
        repo.as_posix(),
        "--json",
    )
    if boundary in {"current", "pre_adoption"}:
        planned = run_ethos(*args, cwd=repo)
        assert (planned["verdict"], planned["required_gaps"]) == ("pass", [])
        applied = run_ethos(*shlex.split(planned["next_action"])[1:], cwd=repo)
        assert applied["verdict"] == "pass"
        assert not worktree.exists()
        assert git(repo, "branch", "--list", branch) == ""
        assert git(repo, "rev-parse", "dev") == accepted
        assert observe_lease(state_database(repo), branch).state == "missing"
        return
    expected_head = "0" * 40 if boundary == "stale_head" else source
    blocked = run_ethos_blocked(
        *args, "--expect-head", expected_head, "--apply", "--authorize", cwd=repo
    )
    expected = {
        "dirty": "work_lane_dirty",
        "ignored": "retirement_content_review_required",
        "foreign_lease": "foreign_work_lane_retire_authority_required",
        "stale_head": "expect_head_mismatch",
    }
    if boundary in expected:
        assert expected[boundary] in blocked["required_gaps"]
    if boundary == "ignored":
        assert blocked["data"]["lanes"][0]["unreviewed_content"] == {"unique.txt": "unclassified"}
        reviewed = run_ethos(*shlex.split(blocked["next_action"])[1:], cwd=repo)
        receipt = reviewed["data"]["receipt"]
        assert reviewed["data"]["review_summary"]["entry_count"] > 0
        request = load_operation(repo, receipt["path"], receipt["sha256"])
        assert reviewed_entries(request)["unique.txt"]
    assert worktree.is_dir()
    assert git(repo, "rev-parse", branch) == source
    if boundary in {"dirty", "ignored"}:
        assert (worktree / "unique.txt").read_text(encoding="utf-8") == "unabsorbed work\n"
    if boundary == "foreign_lease":
        assert observe_lease(state_database(repo), branch).state == "valid"
        # The holder hands the lane over; nothing tells the executor to take the holder's name.
        handoff = ("decision", "lane.handoff.transfer.preview", worktree.as_posix())
        step = blocked["next"]
        assert (step["kind"], step["form"], step["binding"].get("root")) == handoff


def test_landed_topic_retirement_survives_an_accepted_identity_rename(tmp_path: Path) -> None:
    """A topic that predates the accepted line's rename still retires through the public command."""
    repo = init_git_repo(tmp_path / "repo")
    adopt_and_commit(repo)
    source = git(repo, "rev-parse", "HEAD")
    branch = "topic/absorbed"
    worktree = tmp_path / "absorbed"
    git(repo, "worktree", "add", "-b", branch, worktree.as_posix(), source)
    write_test_profile(repo, profile_id="renamed")
    accepted = commit_fixture(repo, "rename repository identity")
    install_fixture_hook_runtime(repo)

    planned = run_ethos(
        "lane",
        "retire",
        "landed",
        "--branch",
        branch,
        "--root",
        repo.as_posix(),
        "--json",
        cwd=repo,
    )
    assert (planned["verdict"], planned["required_gaps"]) == ("pass", [])
    applied = run_ethos(*shlex.split(planned["next_action"])[1:], cwd=repo)
    assert applied["verdict"] == "pass"
    assert (worktree.exists(), git(repo, "branch", "--list", branch)) == (False, "")
    assert git(repo, "rev-parse", "dev") == accepted
    assert observe_lease(state_database(repo), branch).state == "missing"


def test_a_landed_root_form_retires_the_topic_checked_out_there(tmp_path: Path) -> None:
    """The root form is one projection of the linked lane; its summary names that same branch."""
    repo = init_git_repo(tmp_path / "repo")
    historical = git(repo, "rev-parse", "HEAD")
    adopt_and_commit(repo)
    branch = "topic/absorbed"
    worktree = tmp_path / "absorbed"
    git(repo, "worktree", "add", "-b", branch, worktree.as_posix(), historical)
    install_fixture_hook_runtime(repo)

    planned = run_ethos(
        "lane", "retire", "landed", "--root", worktree.as_posix(), "--json", cwd=worktree
    )

    assert (planned["verdict"], planned["required_gaps"]) == ("pass", []), planned
    assert [lane["branch"] for lane in planned["data"]["lanes"]] == [branch]
    assert planned["summary"]["selected_branch"] == branch
    assert planned["summary"]["selected_retire_ready"] is True
    applied = run_ethos(*shlex.split(planned["next_action"])[1:], cwd=repo)
    assert applied["verdict"] == "pass"
    assert (worktree.exists(), git(repo, "branch", "--list", branch)) == (False, "")


@pytest.mark.parametrize(
    "boundary",
    [
        "retained",
        "moved",
        "cas_race",
        "owned",
        "owned_expired",
        "expired",
        "dirty",
        "foreign_lease",
        "missing",
        "unrelated",
        "self",
        "protected",
        "candidate",
        "stale_head",
        "symbolic",
        "missing_actor",
        "direct_apply",
        "wrong_root",
        "foreign_identity",
    ],
)
def test_retained_topic_retirement_binds_the_surviving_ref(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, boundary: str
) -> None:
    """Retiring a duplicate preserves history and refuses stale retention evidence."""
    repo, worktree, source, accepted, survivor, selected = _retained_topic_case(
        tmp_path, monkeypatch, boundary
    )
    branch, retained = "codex/duplicate", "refs/heads/codex/survivor"
    args = (
        "lane",
        "retire",
        "superseded",
        "--branch",
        branch,
        "--expect-head",
        "0" * 40 if boundary == "stale_head" else source,
        "--absorbed-by",
        selected,
        "--reason",
        "duplicate history retained",
        "--root",
        str(worktree if boundary == "wrong_root" else repo),
        "--json",
    )
    if boundary == "direct_apply":
        args += ("--apply", "--authorize")
    planned = (run_ethos_blocked if boundary == "direct_apply" else run_ethos)(*args, cwd=repo)
    expected = {
        "dirty": "work_lane_dirty",
        # An expiry takes nothing from the holder: a Lease in state valid or expired is decided
        # by the same comparison, so another session's expired Lease stays that session's to
        # hand off.
        "expired": "foreign_work_lane_retire_authority_required",
        "foreign_lease": "foreign_work_lane_retire_authority_required",
        "missing": "retained_ref_missing",
        "unrelated": "retained_ref_does_not_contain_target",
        "self": "retained_ref_is_target",
        "protected": "retained_ref_not_topic",
        "candidate": "retained_ref_not_topic",
        "stale_head": "expect_head_mismatch",
        "symbolic": "retained_ref_symbolic",
        "missing_actor": f"invocation_actor_missing:{branch}",
        "direct_apply": "lane_retirement_receipt_required",
        "wrong_root": "retirement_requires_accepted_control_root",
        "foreign_identity": "git_effect_repository_identity_mismatch",
    }
    if boundary in expected:
        # A known refusal: a gap that leaves the outcome unconfirmed would read `unknown`.
        assert planned["verdict"] == "block"
        assert expected[boundary] in planned["required_gaps"]
        asked = [item["flag"] for item in planned["next"].get("inputs", ())]
        assert asked == (["--actor"] if boundary == "missing_actor" else [])
        assert (
            worktree.is_dir(),
            git(repo, "rev-parse", branch),
            git(repo, "rev-parse", "dev"),
        ) == (True, source, accepted)
        return
    assert (planned["verdict"], planned["required_gaps"]) == ("pass", [])
    operation = json.loads(Path(planned["data"]["receipt"]["path"]).read_text(encoding="utf-8"))
    assert operation["git_plan"]["commitment"] is None
    assert operation["git_plan"]["facts"]["values"]["assertions"][retained] == survivor
    if boundary == "moved":
        git(repo, "update-ref", retained, accepted, survivor)
    if boundary == "cas_race":
        execute = git_effects.run_git

        def move_before_cas(*args, **kwargs):
            if args[1:3] == ("update-ref", "--stdin"):
                git(repo, "update-ref", retained, accepted, survivor)
            return execute(*args, **kwargs)

        monkeypatch.setattr(git_effects, "run_git", move_before_cas)
    command = shlex.split(planned["next_action"])[1:]
    result = (run_ethos_blocked if boundary in {"moved", "cas_race"} else run_ethos)(
        *command, cwd=repo
    )
    assert git(repo, "rev-parse", "dev") == accepted
    assert git(repo, "rev-parse", retained) == (
        accepted if boundary in {"moved", "cas_race"} else survivor
    )
    if boundary in {"moved", "cas_race"}:
        assert (
            "git_effect_cas_rejected" if boundary == "cas_race" else "git_effect_cas_mismatch"
        ) in result["required_gaps"]
        assert (worktree.is_dir(), git(repo, "rev-parse", branch)) == (boundary == "moved", source)
    else:
        assert result["state"] == "retired"
        assert (worktree.exists(), git(repo, "branch", "--list", branch)) == (False, "")
        assert git(repo, "show", f"{retained}:unique.txt") == "historical semantics"
        assert observe_lease(state_database(repo), branch).state == "missing"


def _retained_topic_case(tmp_path, monkeypatch, boundary):
    """Construct retained history and one independently varied admission boundary."""
    repo = init_git_repo(tmp_path / "repo")
    branch, retained = "codex/duplicate", "refs/heads/codex/survivor"
    worktree = tmp_path / "duplicate"
    git(repo, "worktree", "add", "-b", branch, str(worktree))
    (worktree / "unique.txt").write_text("historical semantics\n", encoding="utf-8")
    source = commit_fixture(worktree, "historical work")
    if boundary == "foreign_identity":
        adopt_and_commit(worktree)
        write_test_profile(worktree, profile_id="foreign")
        source = commit_fixture(worktree, "foreign identity")
    survivor = git(
        repo,
        "commit-tree",
        git(worktree, "rev-parse", "HEAD^{tree}"),
        "-p",
        source,
        "-m",
        "retain historical work",
    )
    git(repo, "update-ref", retained, survivor)
    adopt_and_commit(repo)
    accepted = git(repo, "rev-parse", "HEAD")
    install_fixture_hook_runtime(repo)
    if boundary in {"owned", "owned_expired", "expired", "foreign_lease"}:
        own = boundary in {"owned", "owned_expired"}
        lease = exact_lease(
            branch=branch,
            holder_ref="agent:test:case:agent-test" if own else "agent:test:case:other",
        )
        # The caller's own expired Lease is still its own to retire, through the full apply.
        if boundary in {"expired", "owned_expired"}:
            lease = lease.model_copy(update={"expires_at": datetime.now(UTC) - timedelta(days=1)})
        acquire_lease(state_database(repo), lease=lease)
    if boundary == "dirty":
        (worktree / "pending.txt").write_text("preserve overlay", encoding="utf-8")
    if boundary == "missing_actor":
        monkeypatch.delenv("ETHOS_ACTOR", raising=False)
    selected = {
        "missing": "refs/heads/missing",
        "self": f"refs/heads/{branch}",
        "protected": "refs/heads/dev",
        "candidate": "refs/heads/candidate/dev",
    }.get(boundary, retained)
    if boundary == "unrelated":
        git(repo, "update-ref", retained, accepted, survivor)
    if boundary == "symbolic":
        selected = "refs/heads/alias"
        git(repo, "symbolic-ref", selected, retained)
    return repo, worktree, source, accepted, survivor, selected
