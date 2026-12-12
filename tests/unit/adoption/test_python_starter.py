"""Qualify native Python starter generation under one formation owner."""

import os
import shutil
import subprocess
from contextlib import nullcontext
from importlib import metadata
from stat import S_IFREG
from types import SimpleNamespace
from typing import TYPE_CHECKING

import pytest

import ethos.adapters.mutation.lane_lifecycle.candidate_projection as candidate_projection
import ethos.adapters.repo.starter.formation as formation_effect
import ethos.adapters.repo.starter.generation as generator_effect
from ethos.adapters.repo.attestation_set import read_attestation_set
from ethos.application.adoption import adopt_repository
from tests.support.governed_repository import apply_reviewed_adoption
from tests.support.governed_repository import git
from tests.support.governed_repository import starter_request
from tests.support.runtime_scenarios import install_fixture_hook_runtime

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path


def test_python_library_starter_uses_pinned_native_generator(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """One selected domain starter composes with, but does not replace, the foundation."""
    target = tmp_path / "new-project"
    request = starter_request("python-library", "A verifiable Python library.")
    preview = adopt_repository(target, **request)

    assert preview.verdict == "pass"
    assert not target.exists()
    assert preview.data["source_inputs"]["starter_generator"] == "uv"
    assert preview.data["source_inputs"]["starter_generator_version"] == metadata.version("uv")
    assert {"pyproject.toml", "src/new_project/__init__.py"}.issubset(
        set(preview.data["planned_files"])
    )

    monkeypatch.setattr(
        candidate_projection, "install_hook_launchers", install_fixture_hook_runtime
    )
    applied = apply_reviewed_adoption(target, request, preview)

    assert applied.verdict == "pass"
    pyproject = (target / "pyproject.toml").read_text()
    assert "A verifiable Python library." in pyproject
    assert 'requires-python = ">=3.12"' in pyproject
    assert (target / "src/new_project/__init__.py").is_file()
    assert git(target, "status", "--porcelain") == ""
    records = [
        item
        for item in read_attestation_set(target)[1]
        if item.predicate == "effect:starter-formation"
    ]
    assert len(records) == 1
    body = records[0].payload.body
    assert body["input"]["sources"]["starter_generator_version"] == metadata.version("uv")
    assert body["output"]["head"] == git(target, "rev-parse", "HEAD")
    assert set(body["output"]["starter_outputs"]) == {
        "pyproject.toml",
        "src/new_project/__init__.py",
        "src/new_project/py.typed",
        "uv.lock",
    }


def test_python_library_starter_conforms_to_the_paradigm_it_ships(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A formed library passes the paradigm that `status` reports for it.

    The starter once shipped a `pyproject.toml` repeating `0.1.0` against `VERSION`'s
    `0.1.0-alpha.0`, and no `uv.lock`, so a repository the product had just formed read `block`
    from `status` while `adopt` passed it (install smoke, 2026-12-12).
    """
    target = tmp_path / "new-project"
    request = starter_request("python-library", "A verifiable Python library.")
    preview = adopt_repository(target, **request)
    assert preview.verdict == "pass"
    assert preview.data["paradigm_gaps"] == ()

    monkeypatch.setattr(
        candidate_projection, "install_hook_launchers", install_fixture_hook_runtime
    )
    applied = apply_reviewed_adoption(target, request, preview)
    assert applied.verdict == "pass"
    assert (target / "uv.lock").is_file()
    assert 'version = "0.1.0-alpha.0"' in (target / "pyproject.toml").read_text()
    assert "uv.lock" in git(target, "ls-files").splitlines()


def test_python_library_composition_requires_the_version_source(tmp_path: Path) -> None:
    """A caller that supplies no `VERSION` gets a gap, not uv's own default and no lock."""
    candidate = tmp_path / "candidate"
    candidate.mkdir()

    _outputs, generated, gap, detail = generator_effect.compose_starter(
        candidate, "python-library", "A governed project."
    )

    assert gap == "formation_starter_generation_failed"
    assert "VERSION" in detail
    assert generated == {}


def test_python_library_composition_validates_the_version_source(tmp_path: Path) -> None:
    """The version text is validated by its release owner before it reaches the manifest."""
    candidate = tmp_path / "candidate"
    candidate.mkdir()
    (candidate / "VERSION").write_text("0.1\n", encoding="ascii", newline="\n")

    _outputs, generated, gap, detail = generator_effect.compose_starter(
        candidate, "python-library", "A governed project."
    )

    assert gap == "formation_starter_generation_failed"
    assert "product_version_invalid" in detail
    assert generated == {}


def test_python_library_composition_names_the_running_interpreter(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A host that offers no discoverable Python still forms the starter.

    The acceptance runs `adopt --create` with a fresh HOME and a PATH holding only git and
    ssh-keygen. Both forges' host-conformance jobs blocked there with
    `formation_starter_generation_failed`, and `uv lock` reported "No interpreter found for
    Python >=3.12 in managed installations or search path" (2026-12-12, dev 6abe2b33f).
    """
    candidate = tmp_path / "candidate"
    candidate.mkdir()
    (candidate / "VERSION").write_text("0.1.0-alpha.0\n", encoding="ascii", newline="\n")
    tools = tmp_path / "tools"
    tools.mkdir()
    for name in ("git", "ssh-keygen"):
        resolved = shutil.which(name)
        assert resolved is not None, name
        (tools / name).symlink_to(resolved)
    home = tmp_path / "home"
    home.mkdir()

    with monkeypatch.context() as patch:
        patch.setenv("HOME", str(home))
        patch.setenv("PATH", str(tools))
        # uv also finds an interpreter through an active conda environment and through managed
        # installs under XDG_DATA_HOME; the acceptance's environment offers neither.
        for name in ("VIRTUAL_ENV", "UV_PYTHON", "CONDA_PREFIX", "XDG_DATA_HOME"):
            patch.delenv(name, raising=False)
        _outputs, generated, gap, detail = generator_effect.compose_starter(
            candidate, "python-library", "A governed project."
        )

    assert (gap, detail) == ("", "")
    assert (candidate / "uv.lock").is_file()
    assert "uv.lock" in generated


def _generated(manifest: str) -> Callable[[Path, str], tuple[str, str]]:
    """A generator stand-in that writes `manifest` and a package, as the native one would."""

    def generate(candidate: Path, _purpose: str) -> tuple[str, str]:
        (candidate / "pyproject.toml").write_text(manifest, encoding="utf-8", newline="\n")
        package = candidate / "src" / "sample"
        package.mkdir(parents=True)
        (package / "__init__.py").write_text("", encoding="utf-8")
        return "", ""

    return generate


def test_python_library_composition_repeats_only_the_project_version_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Only `[project]`'s `version = "…"` line is rewritten, and another form is named as such.

    Another table's version line is never touched, and a version written in another form is
    refused for its form, not reported as missing (independent review of b0a735de6..27add0225, F6).
    """
    manifest = '[tool.sample]\nversion = "9"\n\n[project]\nname = "sample"\nversion = \'0.1.0\'\n'
    monkeypatch.setattr(generator_effect, "_run_python_library_generator", _generated(manifest))
    candidate = tmp_path / "candidate"
    candidate.mkdir()
    (candidate / "VERSION").write_text("0.1.0\n", encoding="ascii", newline="\n")

    _outputs, generated, gap, detail = generator_effect.compose_starter(
        candidate, "python-library", "A governed project."
    )

    assert (gap, generated) == ("formation_starter_generation_failed", {})
    assert "version line" in detail
    assert "declares no version" not in detail
    assert (candidate / "pyproject.toml").read_text(encoding="utf-8") == manifest


def test_python_library_composition_reports_a_lock_that_cannot_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A lock step that times out is a composition gap, not an exception out of adoption.

    Review of b0a735de6..27add0225, F3: the generator's own call was guarded and the lock's was not.
    """
    manifest = '[project]\nname = "sample"\nversion = "0.1.0"\n'
    monkeypatch.setattr(generator_effect, "_run_python_library_generator", _generated(manifest))

    def expired(*_args: object, **_kwargs: object) -> object:
        command = "uv"
        raise subprocess.TimeoutExpired(command, 1)

    monkeypatch.setattr(generator_effect, "run_command", expired)
    candidate = tmp_path / "candidate"
    candidate.mkdir()
    (candidate / "VERSION").write_text("0.1.0\n", encoding="ascii", newline="\n")

    _outputs, generated, gap, _detail = generator_effect.compose_starter(
        candidate, "python-library", "A governed project."
    )

    assert (gap, generated) == ("formation_starter_generation_failed", {})


def test_python_library_changed_input_invalidates_preview(tmp_path: Path) -> None:
    """A reviewed generator output cannot be applied to a changed purpose."""
    target = tmp_path / "new-project"
    preview = adopt_repository(target, **starter_request("python-library", "First purpose."))

    result = apply_reviewed_adoption(
        target, starter_request("python-library", "Revised purpose."), preview
    )

    assert result.required_gaps == ("formation_plan_digest_mismatch",)
    assert not target.exists()


def test_python_library_generator_version_invalidates_preview(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The reviewed native-generator identity participates in the plan digest."""
    target = tmp_path / "new-project"
    request = starter_request("python-library")
    preview = adopt_repository(target, **request)
    observed_version = metadata.version

    def changed_version(name: str) -> str:
        return "changed-generator-version" if name == "uv" else observed_version(name)

    monkeypatch.setattr(formation_effect.metadata, "version", changed_version)
    result = apply_reviewed_adoption(target, request, preview)

    assert result.required_gaps == ("formation_plan_digest_mismatch",)
    assert not target.exists()


def test_python_library_ignores_ambient_uv_generator_settings(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Unreviewed host configuration cannot change the selected starter output."""
    target = tmp_path / "new-project"
    request = starter_request("python-library")
    preview = adopt_repository(target, **request)
    monkeypatch.setenv("UV_INIT_BUILD_BACKEND", "scikit")

    repeated = adopt_repository(target, **request)

    assert repeated.verdict == "pass"
    assert repeated.data["plan_digest"] == preview.data["plan_digest"]
    assert repeated.data["write_plan"] == preview.data["write_plan"]
    assert not target.exists()


def test_unknown_starter_never_invokes_generator(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Starter spelling cannot become arbitrary native-generator flags or tasks."""

    def reject_execution(*_args: object, **_kwargs: object) -> None:
        pytest.fail("unselected generator executed")

    monkeypatch.setattr(generator_effect, "run_command", reject_execution, raising=False)
    target = tmp_path / "new-project"
    result = adopt_repository(
        target, create=True, purpose="Verifiable changes.", starter="python-library --run unsafe"
    )

    assert result.required_gaps == ("formation_starter_unavailable",)
    assert not target.exists()


def test_python_library_generator_failure_is_not_a_retry_loop(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A failed native tool leaves no target and identifies the repair boundary."""

    def rejected(_root: Path, command: tuple[str, ...], **_kwargs: object) -> object:
        return subprocess.CompletedProcess(command, 1, "", "generator unavailable")

    monkeypatch.setattr(generator_effect, "run_command", rejected)
    target = tmp_path / "new-project"
    result = adopt_repository(target, **starter_request("python-library"))

    assert result.required_gaps == ("formation_starter_generation_failed",)
    assert "Repair" in result.next_action
    assert not target.exists()


def test_python_library_rejects_empty_success_from_generator(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Exit zero does not prove the selected domain output exists."""

    def empty_success(_root: Path, command: tuple[str, ...], **_kwargs: object) -> object:
        return subprocess.CompletedProcess(command, 0, "", "")

    monkeypatch.setattr(generator_effect, "run_command", empty_success)
    target = tmp_path / "new-project"
    result = adopt_repository(target, **starter_request("python-library"))

    assert result.required_gaps == ("formation_starter_output_incomplete",)
    assert not target.exists()


def test_python_library_cannot_replace_foundation_content(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A domain generator cannot silently acquire the foundation's authored files."""

    def overwrite(root: Path, command: tuple[str, ...], **_kwargs: object) -> object:
        (root / "README.md").write_text("replaced\n", encoding="utf-8")
        return subprocess.CompletedProcess(command, 0, "", "")

    monkeypatch.setattr(generator_effect, "run_command", overwrite)
    target = tmp_path / "new-project"
    result = adopt_repository(target, **starter_request("python-library"))

    assert result.required_gaps == ("formation_starter_overwrote_foundation",)
    assert result.next_action.startswith("Reject")
    assert not target.exists()


def test_python_library_rejects_generator_link_escape(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A generator cannot turn foreign bytes into reviewed project output."""
    foreign = tmp_path / "foreign.txt"
    foreign.write_text("preserve", encoding="utf-8")

    def hostile(root: Path, command: tuple[str, ...], **_kwargs: object) -> object:
        (root / "leak.txt").symlink_to(foreign)
        return subprocess.CompletedProcess(command, 0, "", "")

    monkeypatch.setattr(generator_effect, "run_command", hostile)
    target = tmp_path / "new-project"
    result = adopt_repository(target, **starter_request("python-library"))

    assert result.required_gaps == ("formation_starter_output_unsafe",)
    assert foreign.read_text(encoding="utf-8") == "preserve"
    assert not target.exists()


def test_starter_inventory_uses_complete_file_link_metadata(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A directory entry without link counts does not make a new file unsafe."""
    candidate = tmp_path / "candidate"
    candidate.mkdir()
    (candidate / "AGENTS.md").write_text("# Agent\n", encoding="utf-8")
    incomplete = SimpleNamespace(
        path=str(candidate / "AGENTS.md"),
        stat=lambda **_kwargs: SimpleNamespace(st_mode=S_IFREG, st_nlink=0),
    )
    with monkeypatch.context() as patch:
        patch.setattr(generator_effect.os, "scandir", lambda _path: nullcontext((incomplete,)))
        outputs, _generated, gap, detail = generator_effect.compose_starter(
            candidate, "foundation", "A governed project."
        )

    assert (gap, detail) == ("", "")
    assert set(outputs) == {"AGENTS.md"}


def test_starter_inventory_still_rejects_external_hardlink(tmp_path: Path) -> None:
    """Complete link metadata must retain the external-byte refusal."""
    candidate = tmp_path / "candidate"
    candidate.mkdir()
    foreign = tmp_path / "foreign.md"
    foreign.write_text("preserve\n", encoding="utf-8")
    os.link(foreign, candidate / "AGENTS.md")

    outputs, _generated, gap, detail = generator_effect.compose_starter(
        candidate, "foundation", "A governed project."
    )

    assert outputs == {}
    assert gap == "formation_starter_output_unsafe"
    assert detail == str(candidate / "AGENTS.md")
    assert foreign.read_text(encoding="utf-8") == "preserve\n"
