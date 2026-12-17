"""The provider that judges an interpreter by what the install smoke would admit."""

import sys
from pathlib import Path

import ethos.adapters.gates.interpreter_source as interpreter_source
from ethos.adapters.gates.interpreter_source import interpreter_source_report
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
