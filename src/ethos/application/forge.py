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

from filelock import FileLock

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
from ethos.contracts.semantic import Attestation
from ethos.contracts.semantic import canonical_json_digest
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


class _RefusalError(Exception):
    """The gaps that end a request before it acts, with the step that they leave."""

    def __init__(self, gaps: tuple[str, ...], step: str = "", verdict: Verdict = "block") -> None:
        super().__init__(*gaps)
        self.gaps, self.step, self.verdict = gaps, step or repair_for(gaps[0]), verdict


def read_forge_target(root: Path, request: TargetRequest) -> EthosResult:
    """Run `forge.target`; only `invoke` calls it."""
    try:
        provider, url = _peer(root, request.peer)
    except _RefusalError as refusal:
        return _refused("forge target", refusal)
    target = {"peer": request.peer, "provider": provider, **forge_coordinates(url)}
    return EthosResult(command="forge target", verdict="pass", state="resolved", data=target)


def show_forge_job(root: Path, request: JobRequest) -> EthosResult:
    """Run `forge.job.show`; only `invoke` calls it."""
    try:
        job = _read(root, _gitlab(root, request.peer), request)
    except _RefusalError as refusal:
        return _refused("forge job show", refusal)
    return _answered("forge job show", "read", request.peer, job)


def retry_forge_job(root: Path, request: RetryRequest) -> EthosResult:
    """Run the probe and the apply of `forge.job.retry`; only `invoke` calls it."""
    try:
        url = _gitlab(root, request.peer, authorized=request.authorize or not request.apply)
        job = _read(root, url, request)
        if not request.apply:
            _judge(root, request, job)
            return _answered("forge job retry", "ready", request.peer, job, _apply(root, request))
        # Two callers judge one job in turn, so the second reads the first one's record.
        with FileLock(local_state_root(root) / "forge-retry.lock", timeout=seconds("lock")):
            _judge(root, request, job)
            _record(root, request, "unknown", {"state": "requested"})
    except _RefusalError as refusal:
        return _refused("forge job retry", refusal)
    new = post_retry(root, url, request.job)
    if new is None:
        _record(root, request, "unknown", {"state": "outcome_unknown"})
        step = f"glab ci get --repo {shlex.quote(url)} --pipeline-id {job['pipeline']}"
        lost = _RefusalError((f"{_UNREAD}:{request.peer}",), step, "unknown")
        return _refused("forge job retry", lost, "outcome_unknown")
    _record(root, request, "pass", {"state": "retried", "job": new})
    return _answered("forge job retry", "retried", request.peer, new)


def _peer(root: Path, peer: str) -> tuple[str, str]:
    """Resolve one declared peer to its provider and its web URL."""
    try:
        topology = publication_topology(root, release_config(root))
    except ValueError as error:
        raise _RefusalError((str(error),)) from error
    if invalid := tuple(string_sequence(topology["required_gaps"])):
        raise _RefusalError(invalid, str(topology.get("next_action") or ""))
    remotes = topology_remotes(topology)
    selected, unknown = select_publication_peers(remotes, (peer,))
    if unknown:
        declared = f"declared here: {', '.join(sorted(remotes)) or 'none'}"
        raise _RefusalError(tuple(unknown), f"name a declared peer; {declared}")
    resolved = forge_web_repository(root, selected[peer])
    if resolved.gap:
        raise _RefusalError((resolved.gap,), resolved.next_action)
    rows = topology["remotes"]
    declared_rows = rows if isinstance(rows, list) else []
    return next(str(row["provider"]) for row in declared_rows if row["id"] == peer), resolved.url


def _gitlab(root: Path, peer: str, *, authorized: bool = True) -> str:
    """Return the web URL of a peer whose jobs this module reads, for a request that may act."""
    if not authorized:
        raise _RefusalError(("authorization_required",))
    provider, url = _peer(root, peer)
    if provider != "gitlab":
        raise _RefusalError((f"forge_job_action_unsupported:{provider}",))
    return url


def _read(root: Path, url: str, request: JobRequest) -> dict[str, object]:
    answer = read_job(root, url, request.job)
    if answer is None:
        raise _RefusalError((f"{_UNREAD}:{request.peer}",), verdict="unknown")
    return answer


def _judge(root: Path, request: RetryRequest, job: Mapping[str, object]) -> None:
    """Refuse a retry of another commit's job, a second one, or one of a job that did not fail."""
    word = str(job["status"])
    conditions = (
        (job["head"] != request.expect_head, "forge_job_head_mismatch"),
        (_requested(root, request), "forge_job_retry_recorded"),
        (word not in _RETRYABLE, f"forge_job_not_retryable:{word}"),
    )
    if gap := next((gap for refused, gap in conditions if refused), ""):
        raise _RefusalError((gap,))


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
    effect = {"peer": request.peer, "job_id": request.job, "head": request.expect_head}
    attestation = Attestation.issue(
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
    record_attestations(root, (attestation,))


def _apply(root: Path, request: RetryRequest) -> str:
    words = ("ethos", "forge", "job", "retry", "--peer", request.peer, "--job", str(request.job))
    options = ("--expect-head", request.expect_head, "--apply", "--authorize")
    return shlex.join((*words, *options, "--root", root.as_posix(), "--json"))


def _answered(
    command: str, state: str, peer: str, job: dict[str, object], step: str = ""
) -> EthosResult:
    data = {"peer": peer, "job": job}
    return EthosResult(command=command, verdict="pass", state=state, next_action=step, data=data)


def _refused(command: str, refusal: _RefusalError, state: str = "") -> EthosResult:
    return EthosResult(
        command=command,
        verdict=refusal.verdict,
        state=state or ("unknown" if refusal.verdict == "unknown" else "blocked"),
        required_gaps=refusal.gaps,
        next_action=refusal.step,
    )
