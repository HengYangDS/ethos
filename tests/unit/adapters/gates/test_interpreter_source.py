"""The readiness gate that refuses an interpreter the install smoke could not copy."""

import sys
from pathlib import Path

import ethos.adapters.gates.interpreter_source as interpreter_source
from ethos.adapters.gates.interpreter_source import interpreter_source_report
from ethos.adapters.gates.runner import readiness_tier
from ethos.adapters.repo.gate_policy import resolve_gate_policy
from ethos.contracts.outcome import refusal


def _venv(root: Path) -> Path:
    python = root / ".venv/bin/python"
    python.parent.mkdir(parents=True)
    python.touch()
    return python


def test_an_admitted_interpreter_passes_and_names_its_image_source(tmp_path, monkeypatch):
    python = _venv(tmp_path)
    checked: list[Path] = []

    def admit(path: Path) -> dict[str, str]:
        checked.append(path)
        return {"executable": "/standalone/bin/python3.14"}

    monkeypatch.setattr(interpreter_source, "require_python_image_source", admit)
    report = interpreter_source_report(tmp_path)
    assert checked == [python]
    assert report == {
        "verdict": "pass",
        "interpreter": python.as_posix(),
        "image_source": "/standalone/bin/python3.14",
        "required_gaps": [],
    }


def test_a_refused_interpreter_blocks_with_every_gap_of_the_refusal(tmp_path, monkeypatch):
    python = _venv(tmp_path)
    gaps = (
        "hook_runtime_interpreter_source_unavailable",
        "hook_runtime_interpreter_framework_build",
    )
    checked: list[Path] = []

    def refuse(path: Path) -> dict[str, str]:
        checked.append(path)
        raise refusal(*gaps)

    monkeypatch.setattr(interpreter_source, "require_python_image_source", refuse)
    report = interpreter_source_report(tmp_path)
    assert checked == [python]
    assert report == {
        "verdict": "block",
        "interpreter": python.as_posix(),
        "required_gaps": list(gaps),
    }


def test_a_venv_interpreter_that_cannot_run_blocks_with_the_errno(tmp_path) -> None:
    """The probe's own failure is a refusal of the gate, not an error of the runner."""
    python = _venv(tmp_path)
    report = interpreter_source_report(tmp_path)
    assert report == {
        "verdict": "block",
        "interpreter": python.as_posix(),
        "required_gaps": ["hook_runtime_interpreter_source_unavailable:EACCES"],
    }


def test_a_checkout_without_its_own_venv_checks_the_running_interpreter(tmp_path, monkeypatch):
    checked: list[Path] = []
    monkeypatch.setattr(
        interpreter_source,
        "require_python_image_source",
        lambda path: checked.append(path) or {"executable": str(path)},
    )
    assert interpreter_source_report(tmp_path)["verdict"] == "pass"
    assert checked == [Path(sys.executable)]


def test_the_full_proof_skips_the_install_smoke_when_the_interpreter_is_refused() -> None:
    """Neither a test nor a package gate and waiting on nothing, it runs before the slot wait."""
    root = Path(__file__).resolve().parents[4]
    full = resolve_gate_policy(root, full=True)
    tier = readiness_tier(full.nodes, full.registry)
    assert "interpreter-source" in tier
    assert "local-install-smoke" not in tier
    # Its kind is what keeps it before the slot wait; a `package` kind would move it after.
    assert full.registry["interpreter-source"].kind == "package-readiness"
    # A refused interpreter skips the install smoke through its own dependency, and `build`, which
    # only packages, keeps running beside it.
    assert "interpreter-source" in full.registry["local-install-smoke"].depends_on
    assert "interpreter-source" not in full.registry["build"].depends_on
    # The policy resolves every declared provider before any gate runs; an unresolved one is a gap.
    assert not [gap for gap in full.gaps if "interpreter-source" in gap]
