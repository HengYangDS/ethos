"""Run and inventory one selected native repository starter."""

import hashlib
import os
import re
import stat
import subprocess
import sys
from pathlib import Path

from ethos.adapters.process import run_command
from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.adapters.repo.runtime.interpreter import PYTHON_FLAGS
from ethos.repository.paradigm.parameters import seconds


def compose_starter(
    candidate: Path, starter: str, purpose: str
) -> tuple[dict[str, str], dict[str, str], str, str]:
    """Let the selected native owner generate optional domain content."""
    foundation, gap, detail = _candidate_outputs(candidate)
    if gap or starter == "foundation":
        return foundation, {}, gap, detail
    generator_gap, detail = _run_python_library_generator(candidate, purpose)
    if generator_gap:
        return {}, {}, generator_gap, detail
    outputs, gap, detail = _candidate_outputs(candidate)
    if gap:
        return outputs, {}, gap, detail
    if any(outputs.get(path) != digest for path, digest in foundation.items()):
        return {}, {}, "formation_starter_overwrote_foundation", ""
    if "pyproject.toml" not in outputs or not any(
        path.startswith("src/") and path.endswith("/__init__.py") for path in outputs
    ):
        return {}, {}, "formation_starter_output_incomplete", "Python library files missing"
    generated = {path: digest for path, digest in outputs.items() if path not in foundation}
    return outputs, generated, "", ""


def _run_python_library_generator(candidate: Path, purpose: str) -> tuple[str, str]:
    """Run only the locked native uv initializer with fixed inert flags."""
    command = (
        sys.executable,
        *PYTHON_FLAGS,
        "-m",
        "uv",
        "init",
        "--lib",
        "--name",
        candidate.name,
        "--description",
        purpose,
        "--vcs",
        "none",
        "--no-readme",
        "--no-pin-python",
        "--no-workspace",
        "--author-from",
        "none",
        "--offline",
        "--no-python-downloads",
        "--no-config",
        "--python",
        "3.12",
        ".",
    )
    try:
        result = run_command(
            candidate,
            command,
            timeout=seconds("tool"),
            env={"UV_NO_CACHE": "1"},
            remove_env=("VIRTUAL_ENV",),
            remove_env_prefixes=("UV_",),
        )
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        return "formation_starter_generation_failed", str(error)
    if result.returncode:
        return "formation_starter_generation_failed", (
            result.stderr.strip() or "starter_generator_exit_nonzero"
        )
    return _align_version_source(candidate)


def _align_version_source(candidate: Path) -> tuple[str, str]:
    """Repeat `VERSION` in the starter's manifest and lock it.

    `uv init --lib` writes `version = "0.1.0"` and no lock, so a repository the product had just
    formed reported the shipped paradigm's `version-source` and `module-lock` gaps, and `status`,
    which reports the paradigm, refused the tree `adopt` had just passed (install smoke,
    2026-12-12).
    """
    release = load_repository_paradigm().release
    manifest = candidate / "pyproject.toml"
    if not manifest.is_file() or not (candidate / release.version_file).is_file():
        # The completeness check names a missing file with its own gap; this step adds none.
        return "", ""
    version = (candidate / release.version_file).read_text(encoding="utf-8").strip()
    aligned, replaced = re.subn(
        r'(?m)^version = "[^"]*"$',
        f'version = "{version}"',
        manifest.read_text(encoding="utf-8"),
        count=1,
    )
    if not replaced:
        return (
            "formation_starter_generation_failed",
            "the generated manifest declares no version to repeat",
        )
    manifest.write_text(aligned, encoding="utf-8", newline="\n")
    locking = run_command(
        candidate,
        (
            sys.executable,
            *PYTHON_FLAGS,
            "-m",
            "uv",
            "lock",
            "--offline",
            "--no-python-downloads",
            "--no-config",
        ),
        timeout=seconds("tool"),
        env={"UV_NO_CACHE": "1"},
        remove_env=("VIRTUAL_ENV",),
        remove_env_prefixes=("UV_",),
    )
    if locking.returncode:
        return "formation_starter_generation_failed", (
            locking.stderr.strip() or "starter_lock_exit_nonzero"
        )
    return "", ""


def _candidate_outputs(candidate: Path) -> tuple[dict[str, str], str, str]:
    """Inventory only exclusive regular files below an unlinked candidate tree."""
    files: list[Path] = []
    pending = [candidate]
    while pending:
        with os.scandir(pending.pop()) as entries:
            for entry in entries:
                path = Path(entry.path)
                info = path.lstat()
                if stat.S_ISDIR(info.st_mode):
                    pending.append(path)
                elif stat.S_ISREG(info.st_mode) and info.st_nlink == 1:
                    files.append(path)
                else:
                    return {}, "formation_starter_output_unsafe", str(path)
    outputs = {
        path.relative_to(candidate).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in files
    }
    return dict(sorted(outputs.items())), "", ""
