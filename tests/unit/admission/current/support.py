"""Official report and current-authority inputs for resolution boundary tests."""

from pathlib import Path
from typing import TYPE_CHECKING
from unittest.mock import Mock

import ethos.adapters.admission.current.resolution as resolution_adapter
from ethos.adapters.admission.current.authority import CurrentAuthority
from ethos.adapters.admission.current.resolution import CurrentResolution
from ethos.adapters.admission.current.resolution import resolve_current_resolution
from tests.support.governed_repository import commit_fixture
from tests.support.governed_repository import init_git_repo
from tests.support.governed_repository import write_active_commitment
from tests.support.openspec_lifecycle import official_validation_payload
from tests.support.semantic import commitment_fixture

if TYPE_CHECKING:
    from ethos.contracts.verdict import Verdict

ROOT = Path("/repository")
HEAD = "a" * 40
ABSENT = object()
AMBIGUOUS_PEERS = (
    "decide-before-heavy-work",
    "ethos-github-pin",
    "faster-films-less-by-hand",
    "let-narration-converge",
)
AMBIGUITY_GAP = f"openspec_active_change_ambiguous:{','.join(AMBIGUOUS_PEERS)}"
AMBIGUITY_PATHS = ("src/example.py", "CHANGELOG.md")


def authority(*, verdict: Verdict = "pass", reason: str = "matched") -> CurrentAuthority:
    return CurrentAuthority(
        verdict=verdict,
        reason=reason,
        branch="work/example",
        actor="agent:test" if verdict == "pass" else "",
        lease={
            "lease_state": "valid",
            "holder_ref": "agent:test",
            "generation": 3,
            "expires_at": "2099-01-01T00:00:00Z",
        },
        current_head=HEAD,
        current_tree="b" * 40,
    )


def receipt(payload: object, *, exit_code: int = 0) -> dict[str, object]:
    return {"exit_code": exit_code, "parse_error": "", "json": payload}


def official_artifact(
    identifier: str, output: str, *, status: str = "done", requires: tuple[str, ...] = ()
) -> dict[str, object]:
    return {"id": identifier, "outputPath": output, "status": status, "requires": list(requires)}


def official_report(
    *,
    change: str | None = None,
    gaps: tuple[str, ...] = (),
    artifacts: tuple[object, ...] = (),
    commitment: object = ABSENT,
    change_path: str | None = None,
    scope_binding: dict[str, object] | None = None,
    status_payload: dict[str, object] | None = None,
    validate_payload: dict[str, object] | None = None,
) -> dict[str, object]:
    selected = []
    if change is not None:
        row: dict[str, object] = {"name": change, "artifacts": list(artifacts), "required_gaps": []}
        if change_path is not None:
            row["path"] = change_path
        selected.append(row)
    commands = {"list": receipt({"changes": [] if change is None else [{"name": change}]})}
    if status_payload is not None:
        commands["status"] = receipt(status_payload)
    if validate_payload is not None:
        items = validate_payload["items"]
        assert isinstance(items, list)
        assert all(isinstance(item, dict) for item in items)
        validate_payload = official_validation_payload(
            Path(change_path).parents[2] if change_path else ROOT, items
        )
        commands["validate"] = receipt(validate_payload, exit_code=1)
        commands["validate"]["cwd"] = validate_payload["root"]["path"]
    report: dict[str, object] = {
        "verdict": "block",
        "official_cli": {"available": True},
        "required_gaps": list(gaps),
        "lifecycle": {"scope_binding": scope_binding or {}, "changes": selected},
        "commands": commands,
    }
    if change is not None:
        report["change"] = change
    if commitment is not ABSENT:
        report["commitment"] = commitment
    return report


def resolve_report(
    monkeypatch,
    report: dict[str, object],
    *,
    root: Path = ROOT,
    paths: tuple[str, ...] = (),
    role: str = "work_lane",
) -> CurrentResolution:
    monkeypatch.setattr(resolution_adapter, "openspec_governance_report", lambda *_a, **_k: report)
    return resolve_current_resolution(
        root,
        status={"role": role, "head": HEAD, "changed_paths": []},
        authority=authority(),
        changed=False,
        prewrite_paths=paths,
    )


def ambiguity_report(*, verdict: str) -> dict[str, object]:
    gaps = (AMBIGUITY_GAP,) if verdict == "block" else ()
    report = official_report(gaps=gaps) | {"verdict": verdict}
    report["commands"]["list"]["json"] = {"changes": [{"name": name} for name in AMBIGUOUS_PEERS]}
    return report


def archived_transition(monkeypatch) -> Mock:
    archive = Mock(
        return_value=(
            commitment_fixture(id="change:keep-github-alone"),
            {
                "authorized_paths": [
                    "openspec/changes/archive/2026-12-10-keep-github-alone/proposal.md"
                ]
            },
        )
    )
    monkeypatch.setattr(resolution_adapter, "attested_archive_transition", archive)
    return archive


def archived_closeout_repository(tmp_path: Path) -> tuple[Path, str]:
    """Build a repository whose HEAD archives keep-github-alone beside four active Changes."""
    root = init_git_repo(tmp_path / "repo")
    write_active_commitment(root, change_id="keep-github-alone")
    commit_fixture(root, "declare keep-github-alone")
    for name in AMBIGUOUS_PEERS:
        write_active_commitment(root, change_id=name)
    commit_fixture(root, "declare active changes")
    active = root / "openspec/changes/keep-github-alone"
    archived = root / "openspec/changes/archive/2026-12-10-keep-github-alone"
    archived.parent.mkdir(parents=True, exist_ok=True)
    active.rename(archived)
    tasks = archived / "tasks.md"
    tasks.write_text(tasks.read_text(encoding="utf-8").replace("- [ ]", "- [x]"), encoding="utf-8")
    return root, commit_fixture(root, "archive keep-github-alone")
