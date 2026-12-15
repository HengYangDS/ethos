"""Missing coordination can be reacquired without altering retained work."""

import shlex
import sqlite3
import tomllib
from contextlib import closing
from datetime import UTC
from datetime import datetime
from datetime import timedelta

import pytest

import ethos.adapters.mutation.lane_lifecycle.lease.acquisition as lease_acquisition
import ethos.adapters.store.state.lease.lifecycle.transitions as lease_storage
import ethos.adapters.store.state.lease.projection as lease_projection
from ethos.adapters.actor import ACTOR_STEP
from ethos.adapters.actor import TAKEOVER_STEP
from ethos.adapters.store.state.schema import state_database
from ethos.application.lane.lease import reacquire_lane_lease
from ethos.contracts.operations.lease import ReacquireRequest
from ethos.repository.profile import load_repository_profile
from tests.support.ethos_cli_runner import run_ethos
from tests.support.governed_repository import SOURCE_HOLDER
from tests.support.governed_repository import git
from tests.support.governed_repository import init_repo_with_candidate
from tests.support.lifecycle_cases import BINDING
from tests.support.lifecycle_cases import CASE_TARGET
from tests.support.lifecycle_cases import observe_session
from tests.support.lifecycle_cases import refuse_store_write
from tests.support.lifecycle_cases import strict_lease

SOURCE = SOURCE_HOLDER
TARGET = CASE_TARGET


def _unleased_dirty_lane(tmp_path):
    repo, _candidate = init_repo_with_candidate(tmp_path)
    target = tmp_path / "retained-work"
    git(repo, "worktree", "add", "-b", "work/retained", str(target), "dev")
    (target / "README.md").write_text("staged\n")
    git(target, "add", "README.md")
    (target / "README.md").write_text("unstaged\n")
    (target / "untracked.txt").write_bytes(b"retained\x00bytes")
    return repo, target


def _reacquire(root, target, **options):
    return lease_acquisition.reacquire_lease(root=root, path=target, holder_ref=TARGET, **options)


def _reacquire_arguments(planned):
    return {
        "expect_head": planned["head"],
        "expect_snapshot": planned["snapshot"],
        "expires_at": planned["expires_at"],
        "authorize": True,
        "apply": True,
    }


def test_reacquire_records_the_minted_binding(tmp_path, monkeypatch):
    repo, target = _unleased_dirty_lane(tmp_path)
    monkeypatch.setenv("ETHOS_ACTOR", TARGET)
    monkeypatch.setattr(lease_acquisition, "minted_binding", lambda **_options: BINDING)
    planned = _reacquire(repo, target)
    applied = _reacquire(repo, target, **_reacquire_arguments(planned))
    observed = lease_projection.observe_lease(state_database(repo), "work/retained")
    assert applied["state"] == "acquired"
    assert observed.lease is not None
    assert observed.lease.holder_binding == BINDING
    # Another session presenting the same coordinates is refused and told to take the lane over.
    other = BINDING.model_copy(update={"session_id": "local_other"})
    monkeypatch.setattr(lease_acquisition, "minted_binding", lambda **_options: other)
    refused = _reacquire(repo, target, **_reacquire_arguments(planned))
    assert refused["required_gaps"] == ["lease_binding_mismatch:work/retained"]
    assert refused["next_action"] == TAKEOVER_STEP


def test_reacquire_recognizes_the_same_session_under_a_new_process(tmp_path, monkeypatch):
    """A restarted session reacquires its own generation: the pid and start are not identity."""
    repo, target = _unleased_dirty_lane(tmp_path)
    monkeypatch.setenv("ETHOS_ACTOR", TARGET)
    monkeypatch.setattr(lease_acquisition, "minted_binding", lambda **_options: BINDING)
    planned = _reacquire(repo, target)
    _reacquire(repo, target, **_reacquire_arguments(planned))
    restarted = BINDING.model_copy(
        update={"control_pid": 5252, "control_started_at": "Fri Dec 12 01:02:03 2026"}
    )
    monkeypatch.setattr(lease_acquisition, "minted_binding", lambda **_options: restarted)
    recognized = _reacquire(repo, target, **_reacquire_arguments(planned))
    assert recognized["state"] == "recognized"
    assert recognized["lease"]["holder_ref"] == TARGET


def test_reacquire_recognizes_the_holders_own_run_without_a_lineage(tmp_path, monkeypatch):
    """A run the holder started outside its process tree reacquires its own bound generation.

    It mints no binding, because the lineage carries no marker, so the stored binding is compared
    with the ref the run declares; the takeover it was once sent to needs a binding such a run can
    never mint. Both steps run the real `minted_binding` over the lineage the test fixes.
    """
    repo, target = _unleased_dirty_lane(tmp_path)
    session = "agent:claude:session:local_test"
    observe_session(monkeypatch, "local_test")
    monkeypatch.setenv("ETHOS_ACTOR", session)
    planned = lease_acquisition.reacquire_lease(root=repo, path=target, holder_ref=session)
    lease_acquisition.reacquire_lease(
        root=repo, path=target, holder_ref=session, **_reacquire_arguments(planned)
    )
    observe_session(monkeypatch, None)
    recognized = lease_acquisition.reacquire_lease(
        root=repo, path=target, holder_ref=session, **_reacquire_arguments(planned)
    )
    assert recognized["state"] == "recognized"
    assert recognized["required_gaps"] == []
    assert recognized["lease"]["holder_binding"]["session_id"] == "local_test"


def test_reacquire_refuses_a_failed_identity_read_a_declared_run_would_recognize(
    tmp_path, monkeypatch
):
    """A read that failed mints nothing, exactly like a declared run, and must not pass as one.

    The label the run declares is all a failed read shares with the declared basis; the binding
    it cannot read again is what tells them apart, so the refusal is the takeover's.
    """
    repo, target = _unleased_dirty_lane(tmp_path)
    session = "agent:claude:session:local_test"
    observe_session(monkeypatch, "local_test")
    monkeypatch.setenv("ETHOS_ACTOR", session)
    planned = lease_acquisition.reacquire_lease(root=repo, path=target, holder_ref=session)
    lease_acquisition.reacquire_lease(
        root=repo, path=target, holder_ref=session, **_reacquire_arguments(planned)
    )
    monkeypatch.setattr(
        "ethos.adapters.holder_identity.native_lineage", lambda _start=None, **_options: {}
    )
    refused = lease_acquisition.reacquire_lease(
        root=repo, path=target, holder_ref=session, **_reacquire_arguments(planned)
    )
    assert refused["verdict"] == "block"
    assert refused["required_gaps"] == ["lease_binding_mismatch:work/retained"]


def test_reacquire_refuses_a_ref_that_contradicts_the_observed_session(tmp_path, monkeypatch):
    repo, target = _unleased_dirty_lane(tmp_path)
    other = "agent:claude:session:local_other"
    observe_session(monkeypatch, "local_real")
    monkeypatch.setenv("ETHOS_ACTOR", other)
    refused = lease_acquisition.reacquire_lease(root=repo, path=target, holder_ref=other)
    assert refused["verdict"] == "block"
    assert refused["required_gaps"] == [f"lease_holder_ref_contradicts_derived_identity:{other}"]
    assert lease_projection.observe_lease(state_database(repo), "work/retained").state == "missing"


@pytest.mark.parametrize("stale_policy", [False, True])
def test_reacquire_missing_lease_preserves_index_and_dirty_content(
    tmp_path, monkeypatch, stale_policy
):
    repo, target = _unleased_dirty_lane(tmp_path)
    if stale_policy:
        (target / ".ethos/workspace.toml").write_text('[branch_roles]\naccepted_branch="lost"\n')
    monkeypatch.setenv("ETHOS_ACTOR", TARGET)
    before = (git(target, "rev-parse", "HEAD"), git(target, "diff", "--cached"))

    planned = run_ethos(
        "lane",
        "lease",
        "reacquire",
        "--path",
        str(target),
        "--holder-ref",
        TARGET,
        "--root",
        str(target),
        "--json",
        cwd=repo,
    )
    assert planned["verdict"] == "pass"
    assert lease_projection.observe_lease(state_database(repo), "work/retained").state == "missing"
    arguments = shlex.split(planned["next_action"])
    assert arguments[:4] == ["ethos", "lane", "lease", "reacquire"]
    assert "--expect-snapshot" in arguments
    applied = run_ethos(*arguments[1:], cwd=repo)["data"]
    repeated = run_ethos(*arguments[1:], cwd=repo)["data"]
    assert applied["verdict"] == repeated["verdict"] == "pass"
    assert applied["state"] == "acquired"
    assert repeated["state"] == "recognized"
    assert applied["lease"] == repeated["lease"]
    assert applied["attestation"] == repeated["attestation"]
    assert applied["lease"]["holder_ref"] == TARGET
    assert applied["lease"]["generation"] == 1
    assert applied["attestation"]["commitment_digest"] is None
    assert (git(target, "rev-parse", "HEAD"), git(target, "diff", "--cached")) == before
    assert git(target, "show", ":README.md") == "staged"
    assert (target / "README.md").read_text() == "unstaged\n"
    assert (target / "untracked.txt").read_bytes() == b"retained\x00bytes"


def test_reacquire_recognizes_previous_complete_accepted_policy(tmp_path, monkeypatch):
    repo, target = _unleased_dirty_lane(tmp_path)
    workspace = repo / ".ethos/workspace.toml"
    workspace.parent.mkdir(parents=True, exist_ok=True)
    workspace.write_text(
        '[branch_roles]\nrelease_mirror = "independent"\ncanonical_sibling_worktrees = true\n'
    )
    git(repo, "add", workspace.as_posix())
    git(repo, "commit", "-m", "retain previous complete policy")
    monkeypatch.setenv("ETHOS_ACTOR", TARGET)
    before = (
        git(target, "rev-parse", "HEAD"),
        git(target, "diff", "--cached"),
        (target / "README.md").read_bytes(),
        (target / "untracked.txt").read_bytes(),
    )

    planned = _reacquire(repo, target)
    applied = _reacquire(repo, target, **_reacquire_arguments(planned))

    assert planned["verdict"] == "pass", planned
    assert planned["state"] == "planned"
    assert applied["verdict"] == "pass", applied
    assert applied["state"] == "acquired"
    assert before == (
        git(target, "rev-parse", "HEAD"),
        git(target, "diff", "--cached"),
        (target / "README.md").read_bytes(),
        (target / "untracked.txt").read_bytes(),
    )


@pytest.mark.parametrize(
    "drift",
    [
        "head",
        "index",
        "working",
        "untracked",
        "lease",
        "same-holder",
        "renewed",
        "lock",
        "actor",
        "expired",
        "protected",
        "foreign",
    ],
)
def test_reacquire_rejects_exact_snapshot_or_ownership_drift(tmp_path, monkeypatch, drift):
    repo, target = _unleased_dirty_lane(tmp_path)
    monkeypatch.setenv("ETHOS_ACTOR", TARGET)
    arguments = _reacquire_arguments(_reacquire(repo, target))
    if drift == "head":
        git(target, "commit", "-m", "advance retained source")
    elif drift == "index":
        git(target, "reset", "HEAD", "README.md")
    elif drift in {"working", "untracked"}:
        (target / ("README.md" if drift == "working" else "untracked.txt")).write_text("changed\n")
    elif drift in {"lease", "expired", "same-holder", "renewed"}:
        lease_storage.acquire_lease(
            state_database(repo),
            lease=strict_lease(
                branch="work/retained",
                holder=TARGET if drift in {"same-holder", "renewed"} else SOURCE,
                generation=2 if drift == "renewed" else 1,
                expires_at=(
                    datetime.fromisoformat(arguments["expires_at"])
                    if drift == "renewed"
                    else datetime.now(UTC) + timedelta(days=-1 if drift == "expired" else 1)
                ),
            ),
        )
    elif drift == "lock":
        git(repo, "worktree", "lock", str(target))
    elif drift == "actor":
        monkeypatch.setenv("ETHOS_ACTOR", SOURCE)
    elif drift == "protected":
        target = repo
    else:
        target, _candidate = init_repo_with_candidate(tmp_path / "foreign")
    result = _reacquire(repo, target, **arguments)
    assert result["verdict"] == "block", result
    # The exact refusal per drift, so a different check answering first cannot pass this matrix.
    assert (
        result["required_gaps"]
        == {
            "actor": ["lease_holder_mismatch:work/retained"],
            "expired": ["lease_reacquire_existing_lease:expired"],
            "foreign": ["lease_reacquire_worktree_not_linked"],
            "head": ["lease_reacquire_snapshot_drift"],
            "index": ["lease_reacquire_snapshot_drift"],
            "lease": ["lease_reacquire_existing_lease:valid"],
            "lock": ["lease_reacquire_worktree_locked"],
            "protected": ["lease_reacquire_work_lane_required"],
            "renewed": ["lease_reacquire_existing_lease:valid"],
            "same-holder": ["lease_reacquire_existing_lease:valid"],
            "untracked": ["lease_reacquire_snapshot_drift"],
            "working": ["lease_reacquire_snapshot_drift"],
        }[drift]
    ), result
    if drift == "actor":
        # No Lease records a holder, so the mismatch is between the process and the label it runs
        # under; that label is the repair, and no handoff can be named without a holder.
        assert result["next_action"] == ACTOR_STEP
    observed = lease_projection.observe_lease(state_database(repo), "work/retained")
    assert observed.state == {
        "lease": "valid",
        "same-holder": "valid",
        "renewed": "valid",
        "expired": "expired",
    }.get(drift, "missing")
    if drift in {"lease", "expired"}:
        assert observed.record()["holder_ref"] == SOURCE


def test_reacquire_rejects_invalid_request_and_unreadable_state(tmp_path, monkeypatch):
    repo, target = _unleased_dirty_lane(tmp_path)
    monkeypatch.setenv("ETHOS_ACTOR", TARGET)
    arguments = _reacquire_arguments(_reacquire(repo, target))
    # A malformed or timezone-less expiry is refused under the one registered gap, never by the
    # parser's own message: `--expires-at` is an input to the CAS, not a second refusal language.
    for invalid, gap in (
        ({"authorize": False}, "authorization_required"),
        ({"expires_at": ""}, "lease_reacquire_expiry_invalid"),
        ({"expires_at": "2020-01-01T00:00:00Z"}, "lease_reacquire_expiry_invalid"),
        ({"expires_at": "not-a-date"}, "lease_reacquire_expiry_invalid"),
        ({"expires_at": "2030-01-01T00:00:00"}, "lease_reacquire_expiry_invalid"),
    ):
        refused = _reacquire(repo, target, **(arguments | invalid))
        assert (refused["verdict"], refused["required_gaps"]) == ("block", [gap])
        assert (
            lease_projection.observe_lease(state_database(repo), "work/retained").state == "missing"
        )
    state_database(repo).parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(state_database(repo))) as connection, connection:
        connection.execute("create table leases (old_id text)")
    result = _reacquire(repo, target, **arguments)
    assert result["verdict"] == "unknown"
    assert result["required_gaps"] == ["state_schema_lease_table_definition_mismatch"]


def test_reacquire_names_a_store_that_refuses_by_its_code(tmp_path, monkeypatch):
    """The store's message may carry its path; the refusal keeps only the store's condition."""
    repo, target = _unleased_dirty_lane(tmp_path)
    monkeypatch.setenv("ETHOS_ACTOR", TARGET)
    planned = _reacquire(repo, target)

    monkeypatch.setattr(lease_acquisition, "acquire_or_recognize_lease", refuse_store_write)
    request = ReacquireRequest(path=target, holder_ref=TARGET, **_reacquire_arguments(planned))
    refused = reacquire_lane_lease(repo, request)
    # The store rolled the transaction back, so the refusal is a block, as every Lease command's.
    assert (refused.verdict, refused.required_gaps) == (
        "block",
        ("lease_store_unavailable:work/retained",),
    )
    assert [dict(item) for item in refused.diagnostics] == [
        {"kind": "store_unavailable", "message": "OperationalError"}
    ]
    assert lease_projection.observe_lease(state_database(repo), "work/retained").state == "missing"


def test_reacquire_reports_a_commit_it_cannot_know_as_unknown(tmp_path, monkeypatch):
    """A commit that failed may have landed, so its outcome is unknown, never a store refusal."""
    repo, target = _unleased_dirty_lane(tmp_path)
    monkeypatch.setenv("ETHOS_ACTOR", TARGET)
    planned = _reacquire(repo, target)

    def uncertain(*_args: object, **_kwargs: object) -> None:
        msg = "work/retained"
        raise lease_storage.CommitUncertainError(msg, sqlite3.OperationalError("disk I/O error"))

    monkeypatch.setattr(lease_acquisition, "acquire_or_recognize_lease", uncertain)
    request = ReacquireRequest(path=target, holder_ref=TARGET, **_reacquire_arguments(planned))
    unknown = reacquire_lane_lease(repo, request)
    # The report does not read the store back to guess, so its verdict says the outcome is
    # unknown; the store's condition is carried beside the code for the reader.
    assert (unknown.verdict, unknown.state) == ("unknown", "unknown")
    assert unknown.required_gaps == ("lease_commit_uncertain:work/retained",)
    assert [dict(item) for item in unknown.diagnostics] == [
        {"kind": "store_unavailable", "message": "OperationalError"}
    ]
    # The same reacquire is the next step: run again, it recognizes a generation that landed.
    assert unknown.next_action == planned["next_action"]


def test_a_failed_store_commit_reaches_the_unknown_outcome_from_its_own_connection(
    tmp_path, monkeypatch
):
    """The connection the write runs on raises the failure; the report still says unknown.

    The stub above proves the mapping from `CommitUncertainError`; this drives the origin of that
    error, so the code from `connection.commit()` to the reported outcome is the real one.
    """
    repo, target = _unleased_dirty_lane(tmp_path)
    monkeypatch.setenv("ETHOS_ACTOR", TARGET)
    planned = _reacquire(repo, target)
    connect = sqlite3.connect

    class CommitFailure(sqlite3.Connection):
        def commit(self) -> None:
            message = "disk I/O error"
            raise sqlite3.OperationalError(message)

    monkeypatch.setattr(
        sqlite3,
        "connect",
        lambda *args, **options: connect(*args, factory=CommitFailure, **options),
    )
    unknown = _reacquire(repo, target, **_reacquire_arguments(planned))
    # The adapter reports the outcome it cannot know; the application layer names the state.
    assert (unknown["verdict"], unknown["state"]) == ("unknown", "blocked")
    assert unknown["required_gaps"] == ["lease_commit_uncertain:work/retained"]
    assert unknown["next_action"] == planned["next_action"]


def test_reacquire_rolls_back_lease_when_content_changes_during_insertion(tmp_path, monkeypatch):
    repo, target = _unleased_dirty_lane(tmp_path)
    monkeypatch.setenv("ETHOS_ACTOR", TARGET)
    planned = _reacquire(repo, target)
    insert = lease_storage.acquire_lease_from_connection

    def drift(connection, *, lease):
        result = insert(connection, lease=lease)
        (target / "README.md").write_text("concurrent edit\n")
        return result

    monkeypatch.setattr(lease_storage, "acquire_lease_from_connection", drift)
    result = _reacquire(repo, target, **_reacquire_arguments(planned))

    assert result["verdict"] == "block"
    assert "lease_reacquire_snapshot_drift" in result["required_gaps"]
    assert lease_projection.observe_lease(state_database(repo), "work/retained").state == "missing"
    assert (target / "README.md").read_text() == "concurrent edit\n"


def test_reacquire_recovers_evidence_failure_without_replacing_committed_lease(
    tmp_path, monkeypatch
):
    repo, target = _unleased_dirty_lane(tmp_path)
    monkeypatch.setenv("ETHOS_ACTOR", TARGET)
    planned = _reacquire(repo, target)
    record = lease_acquisition.record_attestations

    def unavailable(*_args):
        message = "evidence unavailable"
        raise ValueError(message)

    monkeypatch.setattr(lease_acquisition, "record_attestations", unavailable)
    partial = _reacquire(repo, target, **_reacquire_arguments(planned))
    # The generation landed and the attestation did not, so the report names both facts.
    assert (partial["verdict"], partial["state"]) == ("block", "partial_transition")
    lease = lease_projection.observe_lease(state_database(repo), "work/retained").record()
    assert lease["holder_ref"] == TARGET
    monkeypatch.setattr(lease_acquisition, "record_attestations", record)
    recovered = _reacquire(repo, target, **_reacquire_arguments(planned))
    assert recovered["verdict"] == "pass"
    assert recovered["lease"] == lease


@pytest.mark.parametrize("declared_roles", [False, True])
def test_reacquire_preserves_invalid_historical_profile_before_repair(
    tmp_path, monkeypatch, declared_roles
):
    """Missing coordination must not depend on accepting the profile it will repair."""
    repo, target = _unleased_dirty_lane(tmp_path)
    profile = repo / ".ethos/profile.toml"
    profile_id = tomllib.loads(profile.read_text())["profile_id"]
    profile.write_text(f'profile_id = "{profile_id}"\nprofile_version = "1"\n')
    workspace = repo / ".ethos/workspace.toml"
    workspace.write_text(
        '[branch_roles]\nrelease_branch = "main"\naccepted_branch = "dev"\n'
        'candidate_branch = "candidate/dev"\nwork_branch_prefix = "work/"\n'
        'proposal_branch_prefix = "proposal/"\nrelease_mirror = "independent"\n'
        "canonical_sibling_worktrees = true\n"
        if declared_roles
        else '[workspace]\nmode = "monorepo"\n'
    )
    git(repo, "add", str(profile), str(workspace))
    git(repo, "commit", "-m", "retain historical profile before repair")
    monkeypatch.setenv("ETHOS_ACTOR", TARGET)
    before = (
        git(repo, "rev-parse", "HEAD"),
        profile.read_bytes(),
        workspace.read_bytes(),
        git(target, "rev-parse", "HEAD"),
        git(target, "diff", "--cached"),
        (target / "README.md").read_bytes(),
        (target / "untracked.txt").read_bytes(),
    )

    planned = _reacquire(repo, target)
    assert planned["verdict"] == "pass", planned
    assert lease_projection.observe_lease(state_database(repo), "work/retained").state == "missing"
    arguments = shlex.split(planned["next_action"])
    applied = run_ethos(*arguments[1:], cwd=repo)["data"]

    assert applied["verdict"] == "pass", applied
    assert applied["state"] == "acquired"
    assert load_repository_profile(repo).state == "invalid"
    assert applied["attestation"]["payload"]["body"]["repository"] == f"repository:{profile_id}"
    assert before == (
        git(repo, "rev-parse", "HEAD"),
        profile.read_bytes(),
        workspace.read_bytes(),
        git(target, "rev-parse", "HEAD"),
        git(target, "diff", "--cached"),
        (target / "README.md").read_bytes(),
        (target / "untracked.txt").read_bytes(),
    )


@pytest.mark.parametrize("invalid_owner", ["release", "identity"])
def test_reacquire_rejects_unproved_control_roles_or_historical_identity(
    tmp_path, monkeypatch, invalid_owner
):
    """A historical profile does not excuse an explicitly invalid control boundary."""
    repo, target = _unleased_dirty_lane(tmp_path)
    relative, content, gap = (
        (
            ".ethos/release.toml",
            '[release]\nmirror = "invalid"\n',
            "lease_reacquire_control_root_unreadable",
        )
        if invalid_owner == "release"
        else (
            ".ethos/profile.toml",
            'profile_id = ""\nprofile_version = "1"\n',
            "repository_historical_identity_invalid:.ethos/profile.toml",
        )
    )
    (repo / relative).write_text(content)
    git(repo, "add", relative)
    git(repo, "commit", "-m", "retain invalid control boundary")
    monkeypatch.setenv("ETHOS_ACTOR", TARGET)
    before = (git(repo, "rev-parse", "HEAD"), git(target, "status", "--porcelain"))

    planned = _reacquire(repo, target)

    assert planned["verdict"] == "block"
    assert gap in planned["required_gaps"]
    assert lease_projection.observe_lease(state_database(repo), "work/retained").state == "missing"
    assert before == (git(repo, "rev-parse", "HEAD"), git(target, "status", "--porcelain"))
