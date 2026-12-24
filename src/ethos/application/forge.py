"""Read a declared peer's forge coordinates, and read or retry one of its GitLab jobs by id.

A retry is judged on what the forge answers now: the job's commit, then whether this repository
already asked for a retry of that job, then the job's status word. The request is recorded before
it is posted and its outcome after, so a job id is posted at most once from this repository, and an
answer that was lost is an unknown outcome that names a read and no second retry.
"""

import shlex
from datetime import UTC
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING
from typing import NoReturn

from filelock import FileLock
from filelock import Timeout

from ethos.adapters.mutation.publication.forge import forge_coordinates
from ethos.adapters.mutation.publication.forge import forge_web_repository
from ethos.adapters.mutation.publication.jobs import post_retry
from ethos.adapters.mutation.publication.jobs import read_job
from ethos.adapters.repo.attestation_set import read_attestation_set
from ethos.adapters.repo.attestation_set import record_attestations
from ethos.adapters.store.state.schema import local_state_root
from ethos.contracts.codes.gaps import repair_for
from ethos.contracts.operations.forge import JobRequest
from ethos.contracts.operations.forge import RetryRequest
from ethos.contracts.operations.forge import TargetRequest
from ethos.contracts.outcome import Outcome
from ethos.contracts.outcome import OutcomeError
from ethos.contracts.outcome import outcome_of
from ethos.contracts.outcome import require
from ethos.contracts.semantic import Attestation
from ethos.contracts.semantic import canonical_json_digest
from ethos.normalization.coercion import object_sequence
from ethos.normalization.coercion import string_mapping
from ethos.normalization.coercion import string_sequence
from ethos.repository.paradigm.parameters import seconds
from ethos.repository.release.configuration import release_config
from ethos.repository.release.publication import publication_topology
from ethos.repository.release.publication import select_publication_peers
from ethos.repository.release.publication import topology_remotes
from ethos.result import EthosResult

if TYPE_CHECKING:
    from collections.abc import Mapping

    from ethos.contracts.verdict import Verdict

_RETRY = "forge:job-retry"
# The status words, as GitLab writes them, of a job that one more run may change.
_RETRYABLE = frozenset({"failed", "canceled"})
_UNREAD = "provider_query_failed"


def _refuse(*gaps: str, step: str = "", verdict: Verdict = "block") -> NoReturn:
    """End a request before it acts, with the step that the gaps leave."""
    raise OutcomeError(Outcome.of(verdict, *gaps, next_action=step or repair_for(gaps[0])))


def read_forge_target(root: Path, request: TargetRequest) -> EthosResult:
    """Run `forge.target`; only `invoke` calls it."""
    try:
        provider, remote = _peer(root, request.peer)
        url = _web_url(root, remote)
    except ValueError as error:
        return EthosResult.from_outcome("forge target", outcome_of(error))
    target = {"peer": request.peer, "provider": provider, **forge_coordinates(url)}
    return EthosResult(command="forge target", verdict="pass", state="resolved", data=target)


def show_forge_job(root: Path, request: JobRequest) -> EthosResult:
    """Run `forge.job.show`; only `invoke` calls it."""
    try:
        job = _read(root, _gitlab(root, request.peer), request)
    except ValueError as error:
        return EthosResult.from_outcome("forge job show", outcome_of(error))
    return _answered("forge job show", "read", request.peer, job)


def retry_forge_job(root: Path, request: RetryRequest) -> EthosResult:
    """Run the probe and the apply of `forge.job.retry`; only `invoke` calls it."""
    try:
        require(request.authorize or not request.apply, "authorization_required")
        url = _gitlab(root, request.peer)
        job = _read(root, url, request)
        if not request.apply:
            _judge(root, request, job)
            return _answered("forge job retry", "ready", request.peer, job, _apply(root, request))
        _claim(root, request, job)
    except ValueError as error:
        return EthosResult.from_outcome("forge job retry", outcome_of(error))
    new = _settle(root, request, post_retry(root, url, request.job))
    if new is None:
        step = f"glab ci get --repo {shlex.quote(url)} --pipeline-id {job['pipeline']}"
        lost = Outcome.of("unknown", f"{_UNREAD}:{request.peer}", next_action=step)
        return EthosResult.from_outcome("forge job retry", lost, state="outcome_unknown")
    return _answered("forge job retry", "retried", request.peer, new)


def _peer(root: Path, peer: str) -> tuple[str, str]:
    """Return one declared peer's provider and its Git remote."""
    topology = publication_topology(root, release_config(root))
    if invalid := string_sequence(topology["required_gaps"]):
        _refuse(*invalid, step=str(topology.get("next_action") or ""))
    remotes = topology_remotes(topology)
    selected, unknown = select_publication_peers(remotes, (peer,))
    if unknown:
        declared = ", ".join(sorted(remotes)) or "none"
        _refuse(*unknown, step=f"name a declared peer; declared here: {declared}")
    rows = map(string_mapping, object_sequence(topology["remotes"]))
    return next(str(row["provider"]) for row in rows if row["id"] == peer), selected[peer]


def _web_url(root: Path, remote: str) -> str:
    resolved = forge_web_repository(root, remote)
    if resolved.gap:
        _refuse(resolved.gap, step=resolved.next_action)
    return resolved.url


def _gitlab(root: Path, peer: str) -> str:
    """Return the web URL of a peer whose jobs this module reads."""
    provider, remote = _peer(root, peer)
    if provider != "gitlab":
        _refuse(f"forge_job_action_unsupported:{provider}")
    return _web_url(root, remote)


def _read(root: Path, url: str, request: JobRequest) -> dict[str, object]:
    answer = read_job(root, url, request.job)
    if answer is None:
        _refuse(f"{_UNREAD}:{request.peer}", verdict="unknown")
    return answer


def _claim(root: Path, request: RetryRequest, job: Mapping[str, object]) -> None:
    """Judge the retry and record its request in one turn, so a second caller reads the record."""
    # The file stays: a waiter on a removed one and a caller of its successor would both go on.
    path = local_state_root(root) / "forge-retry.lock"
    lock = FileLock(path, mode=0o600, fallback_to_soft=False, preserve_lock_file=True)
    try:
        with lock.acquire(timeout=seconds("lock")):
            _judge(root, request, job)
            _record(root, request, "unknown", {"state": "requested"})
    except Timeout:
        # This lock, or the one that every record of the repository takes: nothing was posted.
        _refuse("forge_job_retry_busy")


def _settle(
    root: Path, request: RetryRequest, new: dict[str, object] | None
) -> dict[str, object] | None:
    """Record what the forge answered, and return the new job only where the record holds it."""
    outcome: dict[str, object] = {"state": "retried", "job": new}
    if new is None:
        outcome = {"state": "outcome_unknown"}
    attestation = _attestation(request, "unknown" if new is None else "pass", outcome)
    try:
        record_attestations(root, (attestation,))
    except Timeout, ValueError:
        # The retry was posted; a record that cannot be written leaves only its outcome unknown.
        return None
    return new


def _judge(root: Path, request: RetryRequest, job: Mapping[str, object]) -> None:
    """Refuse a retry of another commit's job, a second one, or one of a job that did not fail."""
    word = str(job["status"])
    conditions = (
        (job["head"] != request.expect_head, "forge_job_head_mismatch"),
        (_requested(root, request), "forge_job_retry_recorded"),
        (word not in _RETRYABLE, f"forge_job_not_retryable:{word}"),
    )
    if gap := next((gap for refused, gap in conditions if refused), ""):
        _refuse(gap)


def _requested(root: Path, request: RetryRequest) -> bool:
    """Whether this repository already asked for a retry of the job, whatever came of it."""
    _set, members = read_attestation_set(root)
    return any(
        member.predicate == _RETRY and member.subject == _subject(request) for member in members
    )


def _subject(request: JobRequest) -> str:
    return f"forge:{request.peer}:job:{request.job}"


def _record(
    root: Path, request: RetryRequest, verdict: Verdict, outcome: dict[str, object]
) -> None:
    """Keep the request or its outcome in the repository's own Attestation set."""
    record_attestations(root, (_attestation(request, verdict, outcome),))


def _attestation(
    request: RetryRequest, verdict: Verdict, outcome: dict[str, object]
) -> Attestation:
    """Build the member that keeps one retry request or its outcome."""
    effect = {"peer": request.peer, "job_id": request.job, "head": request.expect_head}
    return Attestation.issue(
        {
            "schema_version": 2,
            "predicate": _RETRY,
            "verifier": "ethos:forge-job-retry",
            "subject": _subject(request),
            "issued_at": datetime.now(UTC),
            "valid_from": None,
            "valid_until": None,
            "verdict": verdict,
            "payload": {"kind": _RETRY, "body": {**effect, **outcome}},
            "relations": (),
            "advisories": (),
            "commitment_digest": None,
            "facts_digest": None,
            "plan_digest": None,
            "policy_digest": None,
            "effect_digest": canonical_json_digest(effect),
            "evidence_refs": (),
            "mints_authority": False,
        }
    )


def _apply(root: Path, request: RetryRequest) -> str:
    words = ("ethos", "forge", "job", "retry", "--peer", request.peer, "--job", str(request.job))
    options = ("--expect-head", request.expect_head, "--apply", "--authorize")
    return shlex.join((*words, *options, "--root", root.as_posix(), "--json"))


def _answered(
    command: str, state: str, peer: str, job: dict[str, object], step: str = ""
) -> EthosResult:
    data = {"peer": peer, "job": job}
    return EthosResult(command=command, verdict="pass", state=state, next_action=step, data=data)
