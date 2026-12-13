"""End-to-end: a lane write needs the holder's own lineage, not the holder's label.

Session A holds the lane. A real child process whose ancestry names session B, presenting A's
holder ref in `ETHOS_ACTOR`, is blocked at `lane prewrite`, and the lease, the head and the
worktree stay as they were. After the authorized takeover to B, the same command under B is
admitted.
"""

import json
import os
import subprocess
import sys
from datetime import UTC
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING

from ethos.adapters.holder_identity import HolderIdentity
from ethos.adapters.mutation.lane_lifecycle.lease.takeover import execute_lease_takeover
from ethos.adapters.repo.attestation_set import record_attestations
from ethos.adapters.store.state.lease.lifecycle.effects import revoke_lease
from ethos.adapters.store.state.lease.lifecycle.transitions import acquire_lease
from ethos.adapters.store.state.lease.projection import observe_lease
from ethos.adapters.store.state.schema import state_database
from ethos.contracts.coordination import HolderBinding
from ethos.contracts.coordination import LeaseOperationRequest
from ethos.contracts.coordination import LeaseTakeoverRequest
from tests.support.governed_repository import commit_fixture_file
from tests.support.governed_repository import git
from tests.support.governed_repository import prepared_work_lane
from tests.support.lifecycle_cases import OBSERVED_STARTED
from tests.support.lifecycle_cases import strict_lease
from tests.support.semantic import attestation_fixture

if TYPE_CHECKING:
    import pytest

BRANCH = "work/feature"
CHANGE = "fixture-change"
SESSION_A = "local_session_a"
SESSION_B = "local_session_b"
HOLDER_A = f"agent:claude:session:{SESSION_A}"
HOLDER_B = f"agent:claude:session:{SESSION_B}"
BINDING_A = HolderBinding(
    runtime="claude",
    session_id=SESSION_A,
    control_pid=4242,
    control_started_at=OBSERVED_STARTED,
    recorded_at=datetime(2026, 12, 12, tzinfo=UTC),
)
LANE_ROOT = Path(__file__).resolve().parents[3]
CHILD_TIMEOUT = 120
CHILD = """
import os
import sys

from ethos.adapters import holder_identity
from ethos.adapters.holder_identity import ProcessEntry

session, started, *argv = sys.argv[1:]
me = os.getpid()
holder_identity.native_lineage = lambda _start=None: {
    me: ProcessEntry(pid=me, parent=90, started=started, name="zsh"),
    90: ProcessEntry(
        pid=90,
        parent=1,
        started=started,
        name="claude",
        markers={"CLAUDE_CODE_HOST_SESSION_ID": session},
    ),
}
from ethos.cli import main

sys.argv = ["ethos", *argv]
main()
"""


def test_a_process_under_another_session_cannot_write_the_holders_lane(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = prepared_work_lane(tmp_path, holder_ref=HOLDER_A)
    worktree, database = fixture.worktree, state_database(fixture.repository)
    commit_fixture_file(worktree, "notes/feature.md", "# Feature\n", "test: add a writable note")
    _bind_to_a(database)
    lease = observe_lease(database, BRANCH).record()
    head = git(worktree, "rev-parse", "HEAD")

    blocked = _run_prewrite(worktree, session=SESSION_B, actor=HOLDER_A)
    payload = json.loads(blocked.stdout)
    assert (blocked.returncode != 0, payload["verdict"]) == (True, "block")
    # The declared actor names the holder, so the one gap is the binding that names another.
    assert payload["required_gaps"] == [f"lease_binding_mismatch:{BRANCH}"]
    assert observe_lease(database, BRANCH).record() == lease
    assert git(worktree, "rev-parse", "HEAD") == head
    assert git(worktree, "status", "--porcelain") == ""

    _take_over(worktree, database, monkeypatch)
    taken = observe_lease(database, BRANCH).record()
    assert (taken["holder_ref"], taken["generation"]) == (HOLDER_B, 2)
    assert taken["holder_binding"]["session_id"] == SESSION_B

    admitted = _run_prewrite(worktree, session=SESSION_B, actor=HOLDER_B)
    payload = json.loads(admitted.stdout)
    assert (admitted.returncode, payload["verdict"], payload["state"]) == (0, "pass", "admitted")
    assert payload["required_gaps"] == []


def _run_prewrite(worktree: Path, *, session: str, actor: str) -> subprocess.CompletedProcess[str]:
    """Run the production CLI in a real child under a lineage that names `session`."""
    return subprocess.run(
        [
            sys.executable,
            "-c",
            CHILD,
            session,
            OBSERVED_STARTED,
            "lane",
            "prewrite",
            "notes/feature.md",
            "--editor-root",
            worktree.as_posix(),
            "--require-editor-root",
            "--change",
            CHANGE,
            "--json",
        ],
        cwd=worktree,
        env=_child_environment(actor),
        capture_output=True,
        text=True,
        timeout=CHILD_TIMEOUT,
        check=False,
    )


def _child_environment(actor: str) -> dict[str, str]:
    """Keep the test's environment but drop the Git config overlay admission refuses."""
    return {
        key: value
        for key, value in {
            **os.environ,
            "PYTHONPATH": str(LANE_ROOT / "src"),
            "ETHOS_ACTOR": actor,
        }.items()
        if key != "GIT_CONFIG_COUNT"
        and not key.startswith(("GIT_CONFIG_KEY_", "GIT_CONFIG_VALUE_"))
    }


def _bind_to_a(database: Path) -> dict[str, object]:
    """Replace the fixture's lease with generation 1 held by A and bound to A's session."""
    current = observe_lease(database, BRANCH).record()
    revoke_lease(
        database,
        request=LeaseOperationRequest.model_validate(
            {
                "operation": "revoke",
                "branch": BRANCH,
                "holder_ref": current["holder_ref"],
                "generation": current["generation"],
                "expires_at": current["expires_at"],
                "apply": True,
            }
        ),
    )
    return acquire_lease(
        database, lease=strict_lease(branch=BRANCH, holder=HOLDER_A, holder_binding=BINDING_A)
    )


def _take_over(worktree: Path, database: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Execute the accepted takeover to B as B's own process would."""
    current = observe_lease(database, BRANCH).record()
    expected = {
        "branch": BRANCH,
        "holder_ref": HOLDER_A,
        "generation": current["generation"],
        "expires_at": current["expires_at"],
        "target_holder_ref": HOLDER_B,
        "source_state": "source_lost",
    }
    authorization = attestation_fixture(
        predicate="lane-resolution:takeover",
        verifier="maintainer:test:case:reviewer",
        subject=f"git:branch:{BRANCH}",
        issued_at=datetime.now(UTC),
        payload_kind="authorization:lane-takeover",
        payload_body={"authorization": expected},
        evidence_refs=("evidence:test:takeover",),
    )
    request = LeaseTakeoverRequest.model_validate(
        {
            "branch": BRANCH,
            "generation": current["generation"],
            "expires_at": current["expires_at"],
            "target_holder_ref": HOLDER_B,
            "source_holder_ref": HOLDER_A,
            "source_state": "source_lost",
            "authorization": authorization,
            "apply": True,
        }
    )
    record_attestations(worktree, (authorization,))
    monkeypatch.setenv("ETHOS_ACTOR", HOLDER_B)
    monkeypatch.setattr(
        "ethos.adapters.holder_identity.holder_identity",
        lambda *_args, **_kwargs: HolderIdentity(
            runtime="claude",
            session_id=SESSION_B,
            control_pid=90,
            control_started_at=OBSERVED_STARTED,
        ),
    )
    report = execute_lease_takeover(root=worktree, request=request)
    assert (report["verdict"], report["state"]) == ("pass", "taken_over")
