"""Project human-readable decisions without losing failed output delivery."""

import json
import os
import subprocess
import sys

import pytest

import ethos.application.result_projection as result_projection
import ethos.surface.cli.output as output
from ethos.adapters.process import ProcessExecutionError
from ethos.contracts.codes.gaps import repair_for
from ethos.repository.paradigm.parameters import seconds
from ethos.result import EthosResult


def test_human_output_projects_state_next_action_and_enforcement(capsys) -> None:
    result = EthosResult(
        command="plan",
        verdict="block",
        state="gapped",
        required_gaps=("repository_invalid",),
        next_action="repair the repository",
    )

    output.emit(result, json_output=False, enforce=False)

    assert capsys.readouterr().out == (
        "plan: gapped\nwhy: repository invalid\nnext: repair the repository\n"
    )
    with pytest.raises(SystemExit, match="1"):
        output.emit(result, json_output=False)


def test_human_output_exposes_every_blocker_and_decision_boundary(capsys) -> None:
    result = EthosResult(
        command="prove",
        verdict="block",
        state="gapped",
        required_gaps=(
            "openspec_active_change_ambiguous:greenfield-formation,installed-product",
            "required_tool_unavailable",
        ),
        next_action="openspec list --json",
        user_decision_required=True,
        data={"executed": False, "not_run": ["native-static", "tests"]},
    )

    output.emit(result, json_output=False, enforce=False)

    assert capsys.readouterr().out == (
        "prove: gapped\n"
        "why: openspec active change ambiguous: greenfield-formation,installed-product\n"
        "why: required tool unavailable\n"
        "not run: native-static, tests\n"
        f"repair: {repair_for('openspec_active_change_ambiguous')}\n"
        "decision: human choice required\n"
        "next: openspec list --json\n"
    )


def test_a_result_names_the_registered_repair_of_each_listed_code_once(capsys) -> None:
    """A refused caller reads what to do; a code without a repair, and its next action, add none."""
    drift, stale = repair_for("source_format_drift"), "candidate_base_stale"
    result = EthosResult(
        command="prove",
        verdict="block",
        state="gapped",
        required_gaps=("source_format_drift:a.py", "source_format_drift:b.py", stale, "unlisted"),
        next_action=repair_for(stale),
    )

    output.emit(result_projection.with_repairs(result), json_output=True, enforce=False)
    payload = json.loads(capsys.readouterr().out)
    output.emit(result, json_output=False, enforce=False)

    note = {"severity": "note", "kind": "repair", "code": "source_format_drift", "message": drift}
    assert payload["diagnostics"] == [note]
    assert payload["required_gaps"] == list(result.required_gaps)
    assert capsys.readouterr().out.splitlines()[-2:] == [
        f"repair: {drift}",
        f"next: {result.next_action}",
    ]


@pytest.mark.parametrize(
    ("code", "step"),
    [
        ("openspec_active_change_ambiguous", "ETHOS_CHANGE"),
        ("prewrite_index_prestate_unavailable", "--target worktree"),
        ("product_reference_not_admitted_at_baseline", "system/surfaces.toml"),
    ],
)
def test_a_refusal_that_stopped_a_repository_states_its_step(code: str, step: str) -> None:
    """Each of these refusals came back to ETHOS as a defect for want of its repair."""
    assert step in repair_for(code)


def test_human_output_uses_existing_diagnostic_message_for_a_block(capsys) -> None:
    result = EthosResult(
        command="status",
        verdict="block",
        state="gapped",
        diagnostics=(
            {
                "severity": "error",
                "code": "repository_binding_missing",
                "message": "Repository binding is missing.",
            },
        ),
    )

    output.emit(result, json_output=False, enforce=False)

    assert capsys.readouterr().out == "status: gapped\nwhy: Repository binding is missing.\n"


def test_human_output_does_not_repeat_one_required_gap(capsys) -> None:
    result = EthosResult(
        command="prove",
        verdict="block",
        state="gapped",
        required_gaps=("openspec_official_cli_missing", "openspec_official_cli_missing"),
    )

    output.emit(result, json_output=False, enforce=False)

    assert capsys.readouterr().out == "prove: gapped\nwhy: openspec official cli missing\n"


def test_human_output_keeps_distinct_diagnostics_without_codes(capsys) -> None:
    result = EthosResult(
        command="status",
        verdict="block",
        state="gapped",
        diagnostics=(
            {"severity": "warning", "message": "Policy observation unavailable."},
            {"severity": "error", "message": "Runtime binding unavailable."},
        ),
    )

    output.emit(result, json_output=False, enforce=False)

    assert capsys.readouterr().out == (
        "status: gapped\nwhy: Policy observation unavailable.\nwhy: Runtime binding unavailable.\n"
    )


def test_human_output_keeps_distinct_messages_for_one_reason_code(capsys) -> None:
    result = EthosResult(
        command="prove",
        verdict="block",
        state="gapped",
        required_gaps=("gate_failed",),
        diagnostics=(
            {"severity": "warning", "code": "gate_failed", "message": "Unit tests failed."},
            {"severity": "error", "code": "gate_failed", "message": "Coverage is low."},
        ),
    )

    output.emit(result, json_output=False, enforce=False)

    assert capsys.readouterr().out == (
        "prove: gapped\nwhy: Unit tests failed.\nwhy: Coverage is low.\n"
    )


@pytest.mark.parametrize("error", [BrokenPipeError(), BlockingIOError()])
def test_output_pipe_failure_cannot_erase_a_blocked_verdict(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], error: OSError
) -> None:
    monkeypatch.setattr(sys.stdout, "write", lambda _text: (_ for _ in ()).throw(error))

    with pytest.raises(SystemExit) as exit_info:
        output.emit(
            EthosResult(
                command="status",
                verdict="block",
                state="gapped",
                required_gaps=("repository_invalid",),
            ),
            json_output=False,
        )

    assert exit_info.value.code == 3
    expected = "output_closed" if isinstance(error, BrokenPipeError) else "output_backpressure"
    assert expected in capsys.readouterr().err


def test_short_json_write_is_not_a_completed_report(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys.stdout, "write", lambda _text: 3)

    with pytest.raises(SystemExit) as exit_info:
        output.emit(EthosResult(command="status", verdict="pass", state="done"), json_output=True)

    assert exit_info.value.code == 3
    assert "output_partial" in capsys.readouterr().err


def test_flush_failure_after_write_is_not_reported_as_success(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    class FailingFlush:
        def write(self, text: str) -> int:
            return len(text)

        def flush(self) -> None:
            raise BrokenPipeError

    with monkeypatch.context() as scoped:
        scoped.setattr(sys, "stdout", FailingFlush())
        with pytest.raises(SystemExit) as exit_info:
            output.emit(
                EthosResult(command="status", verdict="pass", state="done"), json_output=True
            )

    assert exit_info.value.code == 3
    assert "output_closed" in capsys.readouterr().err


def test_real_full_nonblocking_pipe_preserves_one_failed_exit() -> None:
    read_fd, write_fd = os.pipe()
    os.set_blocking(write_fd, False)
    try:
        try:
            while True:
                os.write(write_fd, b"x" * 8192)
        except BlockingIOError:
            pass
        script = (
            "from ethos.result import EthosResult; "
            "from ethos.surface.cli.output import emit; "
            "emit(EthosResult(command='status', verdict='block', state='gapped', "
            "required_gaps=('probe',)), "
            "json_output=True)"
        )
        process = subprocess.Popen(
            [sys.executable, "-B", "-c", script], stdout=write_fd, stderr=subprocess.PIPE
        )
        os.close(write_fd)
        write_fd = -1
        _, stderr = process.communicate(timeout=seconds("tool"))
        assert process.returncode == 3
        assert stderr == b"ethos: output_backpressure\n"
    finally:
        if write_fd >= 0:
            os.close(write_fd)
        os.close(read_fd)


def test_an_unresolvable_store_leaves_the_result_inline(
    tmp_path, monkeypatch: pytest.MonkeyPatch, capsys
) -> None:
    """When Git cannot name the store, the bound keeps the result inline and says why."""
    failure = ProcessExecutionError(
        "git_process_spawn_failed", reason="missing_binary", command=("git",), cwd="/"
    )

    def unavailable(_anchor):
        raise failure

    monkeypatch.setattr(result_projection, "git_common_dir", unavailable)
    result = EthosResult(command="status", verdict="pass", state="ready", data={"x": "y" * 40_000})
    output.emit(result, json_output=True, artifact_root=tmp_path)
    bound = json.loads(capsys.readouterr().out)["bound"]
    assert (bound["detail_unavailable"], "detail" in bound) == ("OSError", False)
