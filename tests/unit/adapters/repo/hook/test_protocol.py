"""Native hook protocol must not initialize unused authority or command dispatch."""

import json
import platform
import sqlite3
import subprocess
import sys
from io import StringIO
from types import MappingProxyType
from typing import TYPE_CHECKING

import pytest

import ethos.adapters.repo.hook.admission as hook_admission
import ethos.adapters.repo.hook.protocol as protocol
from ethos.adapters.repo.hook.protocol import execute_hook
from ethos.adapters.repo.invocation_facts import invocation_fact
from ethos.contracts.outcome import refuse
from tests.support.governed_repository import git
from tests.support.governed_repository import init_git_repo
from tests.support.governed_repository import prepared_work_lane
from tests.support.runtime_scenarios import REPOSITORY_ROOT

if TYPE_CHECKING:
    from pathlib import Path

_PROTOCOL_PROBE = """
import sys
from pathlib import Path

sys.path.insert(0, sys.argv[1])

class UnusedAuthority:
    def find_spec(self, fullname, path=None, target=None):
        if fullname.split('.')[0] in {'cyclopts', 'pydantic'} or fullname.startswith(
            ('ethos.adapters.admission', 'ethos.adapters.repo.runtime.selection')
        ):
            raise ImportError('unused authority initialized: ' + fullname)

sys.meta_path.insert(0, UnusedAuthority())
from ethos.adapters.repo.hook.protocol import execute_hook
raise SystemExit(execute_hook(Path.cwd(), sys.argv[2], tuple(sys.argv[3:]), stdin=sys.stdin))
"""


def _protocol(root: Path, phase: str, body: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            sys.executable,
            "-B",
            "-I",
            "-c",
            _PROTOCOL_PROBE,
            str(REPOSITORY_ROOT / "src"),
            "reference-transaction",
            phase,
        ],
        cwd=root,
        input=body,
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )


@pytest.mark.parametrize(
    ("kind", "message", "gap"),
    [
        (sqlite3.OperationalError, "database is locked", "hook_store_unavailable"),
        (subprocess.SubprocessError, "git failed", "hook_process_failed"),
    ],
    ids=["store", "process"],
)
def test_a_store_or_process_failure_blocks_the_hook_under_its_own_code(
    repo: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    kind: type[Exception],
    message: str,
    gap: str,
) -> None:
    """Admission whose store or subprocess fails refuses with a registered code, not its prose."""

    def fail(*_args: object, **_kwargs: object) -> None:
        raise kind(message)

    monkeypatch.setattr(hook_admission, "admit_hook", fail)
    assert execute_hook(repo, "pre-commit", (), stdin=StringIO()) == 1
    report = json.loads(capsys.readouterr().err)
    assert (report["verdict"], report["required_gaps"]) == ("block", [gap])


def test_a_refusal_reaches_the_committer_with_every_gap_and_its_own_verdict(
    repo: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Every gap of a refusal reaches the committer; an unconfirmed one keeps it unknown."""

    def fail(*_args: object, **_kwargs: object) -> None:
        refuse("hook_install_failed", "lease_commit_uncertain:work/example")

    monkeypatch.setattr(hook_admission, "admit_hook", fail)
    assert execute_hook(repo, "pre-commit", (), stdin=StringIO()) == 1
    report = json.loads(capsys.readouterr().err)
    assert (report["verdict"], report["state"], report["required_gaps"]) == (
        "unknown",
        "unknown",
        ["hook_install_failed", "lease_commit_uncertain:work/example"],
    )
    # The hook still refuses the commit: the action is a block, its knowledge is unknown.
    assert report["decision"] == {"action": "block", "reason": "hook_install_failed"}


@pytest.mark.parametrize(
    ("phase", "body"),
    [
        ("committed", f"{'a' * 40} {'b' * 40} refs/heads/dev\n"),
        ("aborted", f"{'a' * 40} {'b' * 40} refs/heads/dev\n"),
        ("prepared", f"{'a' * 40} {'b' * 40} refs/ethos/attestations-set\n"),
        ("prepared", f"{'a' * 40} {'a' * 40} refs/heads/dev\n"),
        ("prepared", ""),
    ],
)
def test_unused_admission_cannot_become_a_notification_dependency(
    tmp_path: Path, phase: str, body: str
) -> None:
    """Eager CLI or policy initialization breaks a valid no-admission protocol."""
    result = _protocol(tmp_path, phase, body)
    assert result.returncode == 0, result.stderr
    assert result.stdout == result.stderr == ""


@pytest.mark.parametrize("phase", ["prepared", "preparing", "committed", "aborted"])
def test_malformed_protocol_fails_before_initializing_authority(tmp_path: Path, phase: str) -> None:
    """A malformed prepared envelope is rejected by its owner; other states are not governed."""
    result = _protocol(tmp_path, phase, "malformed\n")
    assert result.returncode == (phase == "prepared")
    if phase == "prepared":
        assert json.loads(result.stderr)["required_gaps"] == ["ref_update_invalid"]


@pytest.mark.parametrize(
    ("arguments", "body", "expected_gap"),
    [
        (("reference-transaction", "committed"), "", ""),
        (("reference-transaction", "prepared"), "malformed\n", "ref_update_invalid"),
        (("unknown",), "", "hook_name_invalid"),
        ((), "", "hook_name_invalid"),
    ],
)
def test_native_entrypoint_preserves_protocol_without_command_dispatch(
    tmp_path: Path, arguments: tuple[str, ...], body: str, expected_gap: str
) -> None:
    """The installed module consumes native argv and stdin without CLI loading."""
    subprocess.run(["git", "init", "--quiet", str(tmp_path)], check=True, timeout=10)
    probe = _PROTOCOL_PROBE.split("from ethos.adapters.repo.hook.protocol import", maxsplit=1)[0]
    probe += (
        "import runpy\n"
        "sys.argv = ['native-hook', *sys.argv[2:]]\n"
        "runpy.run_module('ethos.adapters.repo.hook.protocol', run_name='__main__')\n"
    )
    result = subprocess.run(
        [sys.executable, "-B", "-I", "-c", probe, str(REPOSITORY_ROOT / "src"), *arguments],
        cwd=tmp_path,
        input=body,
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    assert result.returncode == int(bool(expected_gap)), result.stderr
    if expected_gap:
        assert json.loads(result.stderr)["required_gaps"] == [expected_gap]
    else:
        assert result.stdout == result.stderr == ""


def test_prepared_branch_cannot_use_the_notification_path(tmp_path: Path) -> None:
    """Missing admission code rejects an actual prepared update, never passing it."""
    result = _protocol(tmp_path, "prepared", f"{'a' * 40} {'b' * 40} refs/heads/work/change\n")
    assert result.returncode == 1
    assert json.loads(result.stderr)["required_gaps"] == [
        "unused authority initialized: ethos.adapters.admission"
    ]


@pytest.mark.parametrize("branch", ["work/feature", "topic"])
def test_ref_admission_does_not_initialize_unrelated_write_or_publication_owners(
    tmp_path: Path, branch: str
) -> None:
    """A native ref decision must not depend on unused file or push transports."""
    fixture = prepared_work_lane(tmp_path)
    root = fixture.worktree
    old = git(root, "rev-parse", "HEAD")
    new = git(root, "commit-tree", "HEAD^{tree}", "-p", old, "-m", "next")
    probe = _PROTOCOL_PROBE.replace("{'cyclopts', 'pydantic'}", "{'cyclopts'}").replace(
        "('ethos.adapters.admission', 'ethos.adapters.repo.runtime.selection')",
        "('ethos.adapters.admission.prewrite', 'ethos.adapters.admission.publication')",
    )
    result = subprocess.run(
        [
            sys.executable,
            "-B",
            "-I",
            "-c",
            probe,
            str(REPOSITORY_ROOT / "src"),
            "reference-transaction",
            "prepared",
        ],
        cwd=root,
        input=f"{old} {new} refs/heads/{branch}\n",
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout == result.stderr == ""
    assert git(root, "rev-parse", "HEAD") == old


def test_native_entrypoint_rejects_an_unavailable_repository(tmp_path: Path) -> None:
    """A missing Git root remains a failed native result rather than a traceback."""
    result = subprocess.run(
        [
            sys.executable,
            "-B",
            "-m",
            "ethos.adapters.repo.hook.protocol",
            "reference-transaction",
            "prepared",
        ],
        cwd=tmp_path,
        input="",
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    assert result.returncode == 1
    failure = json.loads(result.stderr)
    assert failure["hook"] == "reference-transaction"
    assert failure["verdict"] == "block"
    assert failure["required_gaps"]


def test_the_hook_entry_refuses_a_host_other_than_macos_or_linux_before_its_repository(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(platform, "system", lambda: "Windows")
    monkeypatch.setattr(protocol, "repository_root", lambda _: pytest.fail("root resolved"))
    monkeypatch.setattr(sys, "argv", ["protocol", "pre-push"])
    with pytest.raises(SystemExit, match=r"^1$"):
        protocol.main()
    failure = json.loads(capsys.readouterr().err)
    assert failure["required_gaps"] == ["host_platform_unsupported:Windows"]


@pytest.mark.parametrize("verdict", ["pass", "block", "unknown"])
def test_hook_projects_nested_immutable_evidence_without_changing_the_verdict(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    verdict: str,
) -> None:
    """A transport projects immutable proof data; it does not decide admission."""
    commitment = MappingProxyType(
        {"schema_version": 3, "id": "change:publication", "acceptance": ("exact signed source",)}
    )
    report = {
        "verdict": verdict,
        "required_gaps": () if verdict == "pass" else ("accepted_closeout_effect_not_attested",),
        "proof_admission": MappingProxyType({"attestation": {"commitment": commitment}}),
        "next_action": "ethos land --json",
    }
    monkeypatch.setattr(hook_admission, "admit_hook", lambda *_args, **_kwargs: (report,))
    result = execute_hook(tmp_path, "pre-push", ("origin",), stdin=StringIO())
    captured = capsys.readouterr()
    assert result == int(verdict != "pass")
    assert captured.out == ""
    if verdict == "pass":
        assert captured.err == ""
    else:
        observed = json.loads(captured.err)
        assert observed["verdict"] == verdict
        assert observed["required_gaps"] == ["accepted_closeout_effect_not_attested"]
        assert observed["next_action"] == "ethos land --json"
        assert observed["proof_admission"]["attestation"]["commitment"] == {
            "schema_version": 3,
            "id": "change:publication",
            "acceptance": ["exact signed source"],
        }
    assert report["proof_admission"]["attestation"]["commitment"] is commitment


@pytest.mark.parametrize("invalid", [object(), float("nan"), {"unserializable"}])
def test_hook_serialization_failure_is_a_machine_readable_block(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    invalid: object,
) -> None:
    """Unexpected evidence values never escape the hook as a Python traceback."""
    report = {"verdict": "block", "required_gaps": ["original_gap"], "evidence": invalid}
    monkeypatch.setattr(hook_admission, "admit_hook", lambda *_args, **_kwargs: (report,))
    assert execute_hook(tmp_path, "pre-push", ("origin",), stdin=StringIO()) == 1
    result = json.loads(capsys.readouterr().err)
    assert result["verdict"] == "block"
    assert result["required_gaps"] == ["hook_report_not_json_native"]


@pytest.mark.parametrize(
    ("args", "remote"), [(("gitlab",), "gitlab"), ((), "")], ids=("named-remote", "no-remote")
)
def test_pre_push_evaluates_every_update_and_blocks_the_batch(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    args: tuple[str, ...],
    remote: str,
) -> None:
    calls: list[dict[str, object]] = []
    monkeypatch.setattr(hook_admission, "current_runtime", lambda _common: None)

    def admit(**kwargs: object) -> dict[str, object]:
        calls.append(kwargs)
        blocked = kwargs["target_ref"] == "refs/heads/rejected"
        return {
            "verdict": "block" if blocked else "pass",
            "state": "blocked" if blocked else "admitted",
            "required_gaps": ["commit_subject_invalid:rejected"] if blocked else [],
        }

    monkeypatch.setattr("ethos.adapters.admission.publication.push_admission_report", admit)
    zero = "0" * 40
    updates = "".join(
        (
            f"refs/heads/first {'a' * 40} refs/heads/first {'1' * 40}\n",
            f"refs/heads/deleted {zero} refs/heads/deleted {'2' * 40}\n",
            f"refs/heads/rejected {'b' * 40} refs/heads/rejected {'3' * 40}\n",
            f"refs/tags/v1 {'c' * 40} refs/tags/v1 {'4' * 40}\n",
        )
    )

    result = execute_hook(tmp_path, "pre-push", args, stdin=StringIO(updates))

    assert result == 1
    assert [(call["target_ref"], call["remote_head"], call["remote_name"]) for call in calls] == [
        ("refs/heads/first", "1" * 40, remote),
        ("refs/heads/deleted", "2" * 40, remote),
        ("refs/heads/rejected", "3" * 40, remote),
        ("refs/tags/v1", "4" * 40, remote),
    ]
    assert all("reconciliation" not in call for call in calls)
    assert json.loads(capsys.readouterr().err)["required_gaps"] == [
        "commit_subject_invalid:rejected"
    ]


def test_pre_push_admission_shares_one_invocation_scope_across_the_push_updates(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """One push of many refs observes its invocation facts once, as the reference hook does."""
    observed: list[object] = []
    monkeypatch.setattr(hook_admission, "current_runtime", lambda _common: None)

    def admit(**kwargs: object) -> dict[str, object]:
        observed.append(invocation_fact(("pre-push-probe",), object))
        return {
            "verdict": "pass",
            "state": "admitted",
            "required_gaps": [],
            "ref": kwargs["target_ref"],
        }

    monkeypatch.setattr("ethos.adapters.admission.publication.push_admission_report", admit)
    names = ("first", "second")
    updates = "".join(
        f"refs/heads/{name} {'a' * 40} refs/heads/{name} {'1' * 40}\n" for name in names
    )

    assert execute_hook(tmp_path, "pre-push", ("origin",), stdin=StringIO(updates)) == 0
    assert len(observed) == 2
    assert observed[0] is observed[1]


def test_empty_commit_admission_loads_only_its_own_authority(tmp_path: Path) -> None:
    """Native empty-index hooks retain fresh runtime reads without ref admission."""
    git(tmp_path, "init", "--quiet")
    probe = """
import sys
from io import StringIO
from pathlib import Path

sys.path.insert(0, sys.argv[1])
from ethos.adapters.repo.hook import admission
from ethos.adapters.repo.hook.protocol import execute_hook

observations = []
admission.current_runtime = lambda common: observations.append(common)
for _ in range(2):
    assert execute_hook(Path.cwd(), 'pre-commit', (), stdin=StringIO()) == 0
assert observations == [Path.cwd() / '.git'] * 2
assert 'ethos.adapters.admission.ref_move_policy' not in sys.modules
"""
    result = subprocess.run(
        [sys.executable, "-B", "-I", "-c", probe, str(REPOSITORY_ROOT / "src")],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout == result.stderr == ""


def test_tag_ref_movement_requires_admission(tmp_path: Path) -> None:
    result = _protocol(tmp_path, "prepared", f"{'0' * 40} {'b' * 40} refs/tags/v1\n")
    assert result.returncode == 1
    assert "unused authority initialized" in result.stderr


def test_a_zero_to_zero_deletion_is_governed_by_the_current_ref_value(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Git reports a deletion without its old value, and a packed deletion's twin, as zeros."""
    repo = init_git_repo(tmp_path / "repo")
    head = git(repo, "rev-parse", "HEAD")
    git(repo, "branch", "topic")
    calls: list[tuple[str, str, str]] = []
    monkeypatch.setattr(hook_admission, "current_runtime", lambda _common: None)

    def admit(
        _root: Path, ref_name: str, old: str, new: str, **_kwargs: object
    ) -> dict[str, object]:
        calls.append((ref_name, old, new))
        return {"verdict": "pass", "state": "admitted", "required_gaps": []}

    monkeypatch.setattr(hook_admission, "admit_reference", admit)
    zero = "0" * len(head)
    body = f"{zero} {zero} refs/heads/topic\n{zero} {zero} refs/heads/absent\n"

    result = execute_hook(repo, "reference-transaction", ("prepared",), stdin=StringIO(body))

    assert result == 0
    assert calls == [("refs/heads/topic", head, zero), ("refs/heads/absent", zero, zero)]
