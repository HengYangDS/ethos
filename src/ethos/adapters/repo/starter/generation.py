"""Run and inventory one selected native repository starter."""

import hashlib
import os
import re
import stat
import subprocess
import sys
import tomllib
from pathlib import Path

from ethos.adapters.process import run_command
from ethos.adapters.repo.runtime.interpreter import PYTHON_FLAGS
from ethos.contracts.outcome import OutcomeError
from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.paradigm.parameters import seconds
from ethos.repository.release.identity import product_version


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
    outputs, gap, detail = _composed_outputs(candidate, foundation)
    if gap:
        return outputs, {}, gap, detail
    generated = {path: digest for path, digest in outputs.items() if path not in foundation}
    return outputs, generated, "", ""


def _composed_outputs(
    candidate: Path, foundation: dict[str, str]
) -> tuple[dict[str, str], str, str]:
    """Judge the generator's tree, then repeat the version source and judge its tree again."""
    outputs, gap, detail = _candidate_outputs(candidate)
    if gap:
        return outputs, gap, detail
    gap, detail = _generated_tree_gap(outputs, foundation)
    if gap:
        return {}, gap, detail
    gap, detail = _align_version_source(candidate)
    if not gap:
        outputs, gap, detail = _candidate_outputs(candidate)
        if not gap:
            gap, detail = _generated_tree_gap(outputs, foundation)
    return ({} if gap else outputs), gap, detail


def _generated_tree_gap(outputs: dict[str, str], foundation: dict[str, str]) -> tuple[str, str]:
    """Refuse a tree that rewrote the foundation's bytes or is not a library starter."""
    if any(outputs.get(path) != digest for path, digest in foundation.items()):
        return "formation_starter_overwrote_foundation", ""
    if "pyproject.toml" not in outputs or not any(
        path.startswith("src/") and path.endswith("/__init__.py") for path in outputs
    ):
        return "formation_starter_output_incomplete", "Python library files missing"
    return "", ""


# The command that writes the Python module's lock, as evolution names it for the adopter to run
# in its own environment, where uv finds the project's interpreter. Formation runs it inside the
# product, offline, apart from ambient settings and with the product's interpreter named
# (`_align_version_source`); that path would mean nothing on the adopter's host.
LOCK_COMMAND = ("uv", "lock")


def _run_python_library_generator(candidate: Path, purpose: str) -> tuple[str, str]:
    """Run only the locked native uv initializer with fixed inert flags."""
    arguments = (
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
    return _run_uv(candidate, arguments, "starter_generator_exit_nonzero")


def _run_uv(candidate: Path, arguments: tuple[str, ...], failed: str) -> tuple[str, str]:
    """Run the locked uv in the candidate, apart from ambient uv settings; a failure is a gap.

    A process that cannot start or that times out is a composition gap like a nonzero exit: the
    lock step once let both escape adoption (independent review of b0a735de6..27add0225, F3).
    """
    try:
        result = run_command(
            candidate,
            (sys.executable, *PYTHON_FLAGS, "-m", *arguments),
            timeout=seconds("tool"),
            env={"UV_NO_CACHE": "1"},
            remove_env=("VIRTUAL_ENV",),
            remove_env_prefixes=("UV_",),
        )
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        return "formation_starter_generation_failed", str(error)
    if result.returncode:
        return "formation_starter_generation_failed", result.stderr.strip() or failed
    return "", ""


def _align_version_source(candidate: Path) -> tuple[str, str]:
    """Repeat the validated `VERSION` in the starter's manifest and lock it.

    `uv init --lib` writes `version = "0.1.0"` and no lock, so a repository the product had just
    formed reported the shipped paradigm's `version-source` and `module-lock` gaps, and `status`,
    which reports the paradigm, refused the tree `adopt` had just passed (install smoke,
    2026-12-12). Formation writes the version identity before it composes, so a caller that hands
    this step no version source is refused rather than left with uv's own default.
    """
    release = load_repository_paradigm().release
    manifest = candidate / "pyproject.toml"
    if not manifest.is_file() or not (candidate / release.version_file).is_file():
        return (
            "formation_starter_generation_failed",
            f"the formed starter has no {release.version_file} to repeat",
        )
    try:
        version = product_version(candidate)
    except OutcomeError as error:
        return "formation_starter_generation_failed", " ".join(error.outcome.gaps) or str(error)
    detail, aligned = _manifest_repeating(manifest, version)
    if detail:
        return "formation_starter_generation_failed", detail
    manifest.write_text(aligned, encoding="utf-8", newline="\n")
    # The lock names the interpreter that runs the product, as the generator names its floor:
    # the acceptance forms a starter on a host whose minimal environment offers no Python to
    # discover, and there discovery alone failed `uv lock` (2026-12-12, dev 6abe2b33f).
    return _run_uv(
        candidate,
        (
            *LOCK_COMMAND,
            "--offline",
            "--no-python-downloads",
            "--no-config",
            "--python",
            sys.executable,
        ),
        "starter_lock_exit_nonzero",
    )


def _manifest_repeating(manifest: Path, version: str) -> tuple[str, str]:
    """Return `[project]`'s manifest text repeating `version`, or the reason it cannot."""
    try:
        text = manifest.read_text(encoding="utf-8")
        declared = tomllib.loads(text).get("project")
    except OSError, UnicodeError, tomllib.TOMLDecodeError:
        return "the generated manifest is unreadable", ""
    unversioned = "the generated manifest declares no version to repeat"
    if not isinstance(declared, dict) or "version" not in declared:
        return unversioned, ""
    lines = text.splitlines(keepends=True)
    in_project = False
    for index, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            in_project = stripped == "[project]"
        elif in_project and re.fullmatch(r'version = "[^"]*"', stripped):
            lines[index] = f'version = "{version}"\n'
            return "", "".join(lines)
    # tomllib read a version that no line holds in the form uv writes (independent review of
    # b0a735de6..27add0225, F6): name the form, not a missing version.
    return 'the generated manifest\'s [project] version line is not in the form version = "…"', ""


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
