"""Shared state constructors for lifecycle contract matrices."""

import os
from datetime import UTC
from datetime import datetime
from datetime import timedelta
from typing import TYPE_CHECKING

from ethos.adapters.holder_identity import SESSION_MARKERS
from ethos.adapters.holder_identity import ProcessEntry
from ethos.adapters.holder_identity import minted_binding
from ethos.contracts.coordination import LaneLease

if TYPE_CHECKING:
    import pytest

OBSERVED_STARTED = "Thu Dec 11 20:55:00 2026"


def observe_session(monkeypatch: pytest.MonkeyPatch, session_id: str | None) -> None:
    """Fix the caller's lineage: below a Claude ancestor naming `session_id`, or below none."""
    me = os.getpid()
    parent = ProcessEntry(pid=me, parent=90, started=OBSERVED_STARTED, name="zsh")
    marker = {SESSION_MARKERS["claude"]: session_id} if session_id else {}
    runtime = ProcessEntry(
        pid=90, parent=1, started=OBSERVED_STARTED, name="claude", markers=marker
    )
    lineage = {me: parent, 90: runtime} if session_id else {me: parent}
    monkeypatch.setattr("ethos.adapters.holder_identity.native_lineage", lambda: lineage)


def assert_public_decision(
    report: dict[str, object],
    *,
    verdict: str,
    state: str | None = None,
    gaps: list[str] | None = None,
) -> None:
    """Assert the stable public decision envelope without duplicating projections."""
    assert report["verdict"] == verdict
    assert "ok" not in report
    mutation = report.get("mutation")
    if isinstance(mutation, dict):
        decision = mutation.get("decision")
        if isinstance(decision, dict):
            assert decision["verdict"] == verdict
    if state is not None:
        assert report["state"] == state
    if gaps is not None:
        assert report["required_gaps"] == gaps


def strict_lease(
    *, branch: str = "work/example", holder: str = "agent:test:case:holder", **updates: object
) -> LaneLease:
    now = datetime.now(UTC)
    values: dict[str, object] = {
        "lane_ref": branch,
        "holder_ref": holder,
        "generation": 1,
        "expires_at": now + timedelta(days=1),
        # As `lane start` does: the creating process's binding, none where no lineage carries one.
        "holder_binding": minted_binding(),
    }
    values.update(updates)
    return LaneLease.model_validate(values)
