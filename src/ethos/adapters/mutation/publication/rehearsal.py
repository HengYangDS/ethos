"""Read one head's release rehearsal from the peer's forge, inventing no fact.

A head's rehearsal is its newest dispatched run that ran the verdict job, and that job's
conclusion decides. One listing of the commit's runs names each run's event, creation time and
attempt; every dispatched run is inspected newest first, and one read of its jobs answers whether
the verdict job ran. A dispatched run of the head that has not concluded states `running`, since
its jobs cannot yet tell whether it is a rehearsal. A run whose verdict job is skipped ran no
rehearsal and is inspected past, as is a dispatch that never held the job. An answer that is
refused, late, malformed or about another commit is `unknown`, never a pass, and carries no
stderr. A read returns states and records nothing.
"""

from __future__ import annotations

import shlex
from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING

from ethos.adapters.mutation.publication.forge import forge_web_repository
from ethos.adapters.mutation.publication.forge import provider_rows

if TYPE_CHECKING:
    from pathlib import Path

# Each provider's listing of one commit's runs with the event, creation time and attempt that
# tell a dispatch apart; its read of one run's jobs; the row keys that hold a run's identity and
# its commit; and the provider's word for a dispatched run.
_READERS = {
    "github": (
        (
            "gh run list --repo {url} --commit {head} --limit {page}"
            " --json databaseId,headSha,status,conclusion,event,createdAt,attempt"
        ),
        "gh run view {run} --repo {url} --json jobs",
        "databaseId",
        "headSha",
        "workflow_dispatch",
    ),
}
# The most runs one listing reads; a full page may hide more runs, so it states nothing.
_PAGE = 100
# The verdict job's display name and its workflow identifier, either of which names it.
_VERDICT = frozenset({"release rehearsal", "release-rehearsal"})
# The provider words that mean each state of a run or a job; any other word states nothing.
_WORDS = {
    "passed": "success",
    "skipped": "skipped neutral",
    "failed": "failure failed cancelled canceled canceling timed_out action_required stale"
    " startup_failure",
    "running": "queued in_progress requested waiting pending created running"
    " waiting_for_resource preparing manual scheduled",
}
_STATES = {word: state for state, words in _WORDS.items() for word in words.split()}
_UNUSABLE = "provider_answer_unusable"
# What a person can do where no query of the reader answers.
_BY_HAND = {
    "provider_unsupported": "name a peer whose provider the reader reads, or read the head's "
    "runs on the peer's forge",
    "provider_answer_unusable": "read the head's runs on the peer's forge",
}
# Why a read states nothing, and the query that failed where one ran.
type _Unread = tuple[str, str]


@dataclass(frozen=True)
class _Listed:
    """One usable listing: the resolved web repository and the commit's run rows."""

    url: str
    rows: list[dict[str, object]]


def observe_release_rehearsal(
    root: Path, remote: str, provider: str, head: str
) -> dict[str, object]:
    """Read one peer's rehearsal of one exact commit: the state, the run and its attempt."""
    observed: dict[str, object] = {"provider": provider, "head": head}
    nothing: dict[str, object] = {
        **observed,
        "state": "missing",
        "run": None,
        "attempt": None,
    }
    listed = _rows(root, remote, provider, head)
    if isinstance(listed, tuple):
        return _unknown(nothing, *listed)
    found = _rehearsal(root, provider, listed.url, listed.rows)
    if isinstance(found, tuple):
        return _unknown(nothing, *found)
    return {**observed, **found}


def _rows(root: Path, remote: str, provider: str, head: str) -> _Listed | _Unread:
    """Read one listing of the commit's runs, or name why the answer states nothing."""
    if provider not in _READERS:
        reason = "provider_unsupported"
        return reason, _BY_HAND[reason]
    resolved = forge_web_repository(root, remote)
    if resolved.gap:
        return resolved.gap, resolved.next_action
    url, listing, _reading, identity, commit, _dispatch = (
        resolved.url,
        *_READERS[provider],
    )
    command = tuple(part.format(url=url, head=head, page=_PAGE) for part in listing.split())
    rows = provider_rows(root, provider, command, url)
    if rows is None:
        return "provider_query_failed", shlex.join(command)
    if len(rows) >= _PAGE:
        return _UNUSABLE, _BY_HAND[_UNUSABLE]
    for row in rows:
        if not row.get(identity) or row.get(commit) != head:
            return _UNUSABLE, _BY_HAND[_UNUSABLE]
    return _Listed(url, rows)


def _newest_first(
    rows: list[dict[str, object]], dispatch: object
) -> list[dict[str, object]] | _Unread:
    """Return the dispatched rows newest first, or name why their order cannot be read."""
    dispatched = [row for row in rows if row.get("event") == dispatch]
    # The newest dispatch decides, so a dispatch whose creation time cannot be read states
    # nothing rather than sorting last and letting an older run answer for the head.
    if any(_created(row) is None for row in dispatched):
        return _UNUSABLE, _BY_HAND[_UNUSABLE]
    dispatched.sort(key=lambda row: str(row.get("createdAt")), reverse=True)
    return dispatched


def _verdict_state(root: Path, provider: str, url: str, run: str) -> str | _Unread | None:
    """Read the run's verdict job: its state, None when it ran no rehearsal, or why unread."""
    command = tuple(part.format(url=url, run=run) for part in _READERS[provider][1].split())
    jobs = provider_rows(root, provider, command, url, key="jobs")
    if jobs is None:
        return "provider_query_failed", shlex.join(command)
    verdict = next((job for job in jobs if _is_verdict(job)), None)
    if verdict is None or _state(verdict) == "skipped":
        return None
    state = _state(verdict)
    return (state) if state != "unknown" else (_UNUSABLE, _BY_HAND[_UNUSABLE])


def _rehearsal(
    root: Path, provider: str, url: str, rows: list[dict[str, object]]
) -> dict[str, object] | _Unread:
    """Inspect dispatched runs newest first until one ran the verdict job; its verdict decides."""
    _listing, _reading, identity, _commit, dispatch = _READERS[provider]
    newest = _newest_first(rows, dispatch)
    if isinstance(newest, tuple):
        return newest
    for row in newest:
        run, attempt = str(row[identity]), row.get("attempt")
        state = _state(row)
        if state == "unknown":
            return _UNUSABLE, _BY_HAND[_UNUSABLE]
        if state == "running":
            return {"state": "running", "run": run, "attempt": attempt}
        verdict = _verdict_state(root, provider, url, run)
        if isinstance(verdict, tuple):
            return verdict
        if verdict is None:
            continue
        return {"state": verdict, "run": run, "attempt": attempt}
    return {"state": "missing", "run": None, "attempt": None}


def _unknown(nothing: dict[str, object], reason: str, action: str) -> dict[str, object]:
    """Return the state that states nothing, with the reason and the action a person can take."""
    return {**nothing, "state": "unknown", "reason": reason, "next_action": action}


def _is_verdict(job: dict[str, object]) -> bool:
    """Return whether a job row names the rehearsal's verdict job."""
    return str(job.get("name") or "") in _VERDICT


def _created(row: dict[str, object]) -> datetime | None:
    """Return a row's creation time, or None when it states none or not as ISO 8601."""
    value = row.get("createdAt")
    if not isinstance(value, str) or not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


def _word(row: dict[str, object]) -> str:
    """Return the provider's word for a row: its conclusion once it has one, else its status."""
    return str(row.get("conclusion") or row.get("status") or "")


def _state(row: dict[str, object]) -> str:
    """Return what a row's word means, or `unknown` for a word outside the table."""
    return _STATES.get(_word(row), "unknown")
