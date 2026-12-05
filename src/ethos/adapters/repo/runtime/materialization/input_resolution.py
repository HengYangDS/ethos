"""Resolve immutable wheel, project, interpreter, and build-tool inputs."""

import json
import os
import shutil
import subprocess
import sys
import urllib.request
import uuid
from importlib.metadata import PackageNotFoundError
from importlib.metadata import distribution
from pathlib import Path
from urllib.parse import urlparse

from ethos.adapters.repo.runtime.interpreter import PYTHON_FLAGS
from ethos.adapters.repo.runtime.materialization.node.supply import NodeRuntime
from ethos.adapters.repo.runtime.materialization.node.supply import NodeSupply
from ethos.adapters.repo.runtime.materialization.node_package_supply import product_node_module
from ethos.adapters.repo.runtime.materialization.node_package_supply import (
    resolve_node_package_supply,
)
from ethos.adapters.repo.runtime.materialization.observer_wheel import observer_wheel
from ethos.adapters.repo.runtime.materialization.python_environment import observe_python_facts
from ethos.adapters.repo.runtime.materialization.python_environment import same_python_path
from ethos.adapters.repo.runtime.selection import SelectedRuntime
from ethos.adapters.repo.runtime.selection import require_selected_runtime
from ethos.contracts.digest import file_sha256
from ethos.contracts.outcome import refuse
from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.release.resources import canonical_resource
from ethos.repository.release.resources import packaged_resource


def require_runtime_wheel_provenance() -> None:
    """Validate that the current package can supply one provenance-bound wheel."""
    source = Path(__file__).resolve().parents[6]
    if not (source / "pyproject.toml").is_file():
        resolve_runtime_wheel(source, Path())


def resolve_node_runtime(*, package_root: Path | None = None) -> NodeRuntime:
    """Select source build supply or shipped runtime, never adopter or ambient Node."""
    root = package_root
    npm_root = None
    if root is None:
        project = canonical_resource("pyproject.toml").parent
        root = (
            packaged_resource("node")
            if project == packaged_resource()
            else NodeSupply.read(project).installed_root(project)
        )
        npm_root = product_node_module("npm")
    return NodeRuntime.read(root, npm_root=npm_root)


def resolve_runtime_wheel(
    source: Path,
    wheel_dir: Path,
    *,
    python: Path | None = None,
) -> Path:
    """Resolve exactly one source-built, managed, or installed wheel."""
    if (source / "pyproject.toml").is_file():
        wheel_dir.parent.mkdir(parents=True, exist_ok=True)
        if wheel_dir.exists():
            refuse("hook_runtime_wheel_invalid")
        staging = wheel_dir.parent / f".{wheel_dir.name}-{uuid.uuid4().hex}"
        try:
            run_runtime_tool(
                source,
                "build",
                "--offline",
                "--no-build-isolation",
                "--wheel",
                "--out-dir",
                staging.as_posix(),
                python=python,
            )
            wheels = tuple(staging.glob("ethos-*.whl"))
            if len(wheels) != 1:
                refuse("hook_runtime_wheel_invalid")
            staging.rename(wheel_dir)
            return wheel_dir / wheels[0].name
        finally:
            shutil.rmtree(staging, ignore_errors=True)
    managed = _managed_runtime_wheel(source)
    if managed is not None:
        return managed
    try:
        metadata = distribution("ethos")
        direct_url = json.loads(metadata.read_text("direct_url.json") or "")
        parsed = urlparse(str(direct_url.get("url") or ""))
        if parsed.scheme != "file" or parsed.netloc not in {"", "localhost"}:
            refuse("hook_runtime_wheel_provenance_missing")
        wheel = Path(urllib.request.url2pathname(parsed.path))
    except (AttributeError, OSError, PackageNotFoundError, ValueError) as error:
        refuse("hook_runtime_wheel_provenance_missing", cause=error)
    if not wheel.is_file() or wheel.suffix != ".whl":
        refuse("hook_runtime_wheel_provenance_missing")
    return wheel


def resolve_runtime_project(package_source: Path) -> Path:
    """Resolve the complete source project or its shipped lock-bound inputs."""
    required = ("pyproject.toml", "uv.lock", load_repository_paradigm().release.version_file)
    if all((package_source / name).is_file() for name in required):
        return package_source
    project = packaged_resource()
    if not all((project / name).is_file() for name in required):
        refuse("hook_runtime_packaged_project_missing")
    return project


def resolve_locked_environment_python(project: Path) -> Path:
    """Return the Python owned by one project's exact root virtual environment."""
    environment = project.resolve() / ".venv"
    python = environment / "bin/python"
    if not python.is_file():
        refuse(f"hook_runtime_locked_environment_invalid:{python}")
    try:
        facts = observe_python_facts(python)
        if not same_python_path(facts["executable"], python) or not same_python_path(
            facts["prefix"], environment
        ):
            refuse(f"hook_runtime_locked_environment_invalid:{python}")
    except (KeyError, OSError, ValueError) as error:
        refuse(f"hook_runtime_locked_environment_invalid:{python}", cause=error)
    return python


def is_selected_runtime_source(source: Path) -> bool:
    """Return whether the invoking package belongs to an immutable selected runtime."""
    return selected_runtime_source(source) is not None


def run_runtime_tool(
    source: Path,
    *args: str,
    python: Path | None = None,
) -> subprocess.CompletedProcess[str]:
    """Run locked uv; only a source build requires full native Node supply."""
    executable = python or Path(sys.executable)
    # An environment is its prefix: two environments can share one base interpreter file.
    prefix = (
        Path(sys.prefix)
        if executable.absolute() == Path(sys.executable).absolute()
        else Path(observe_python_facts(executable)["prefix"])
    )
    environment: dict[str, str] = {
        **os.environ,
        "PYTHONDONTWRITEBYTECODE": "1",
        "UV_LINK_MODE": "copy",
        "UV_NO_CACHE": "1",
        "UV_OFFLINE": "1",
        "UV_PYTHON": executable.as_posix(),
        "VIRTUAL_ENV": prefix.as_posix(),
    }
    environment.pop("ETHOS_UV_CACHE_DIR", None)
    environment.pop("UV_CACHE_DIR", None)
    if args[:1] == ("build",) and (source / "package-lock.json").is_file():
        environment["ETHOS_NODE_PACKAGE_SUPPLY"] = resolve_node_package_supply(source).as_posix()
    completed = subprocess.run(
        (executable.as_posix(), *PYTHON_FLAGS, "-m", "uv", *args),
        cwd=source,
        capture_output=True,
        encoding="utf-8",
        check=False,
        env=environment,
    )
    if completed.returncode:
        raise ValueError(
            completed.stderr.strip()
            or completed.stdout.strip()
            or "hook_runtime_materialize_failed"
        )
    return completed


def invoking_runtime_requirement() -> str | None:
    """Name the observer wheel derived from the invoking immutable runtime's verified wheel.

    A source checkout has no immutable wheel and names none. A selected runtime
    whose package wheel is absent or changed refuses instead of naming another.
    The observer wheel is stored by digest beside the package store, never in it.
    """
    selected = selected_runtime_source(Path(__file__))
    if selected is None:
        return None
    store = _runtime_store(selected) / "observers"
    try:
        wheel = selected_runtime_wheel(selected)
    except (OSError, ValueError) as error:
        refuse("hook_runtime_wheel_provenance_missing", cause=error)
    try:
        observer, digest = observer_wheel(wheel, store)
    except ValueError as error:
        refuse(str(error), cause=error)
    except OSError as error:
        refuse("hook_runtime_wheel_provenance_missing", cause=error)
    return f"ethos @ {observer.as_uri()}#sha256={digest}"


def _managed_runtime_wheel(source: Path) -> Path | None:
    selected = selected_runtime_source(source)
    return None if selected is None else selected_runtime_wheel(selected)


def _runtime_store(selected: SelectedRuntime) -> Path:
    """Return the store holding one runtime's derived package and observer caches."""
    return selected.root.parent.parent


def selected_runtime_wheel(selected: SelectedRuntime) -> Path:
    """Return the exact wheel an installed runtime was built from, or refuse without it."""
    package_root = _runtime_store(selected) / "packages" / selected.wheel_sha256
    if package_root.is_symlink() or not package_root.is_dir():
        refuse("hook_runtime_wheel_provenance_missing")
    wheels = tuple(
        path
        for path in package_root.glob("ethos-*.whl")
        if path.is_file() and not path.is_symlink()
    )
    if len(wheels) != 1 or file_sha256(wheels[0]) != selected.wheel_sha256:
        refuse("hook_runtime_wheel_provenance_missing")
    return wheels[0]


def selected_runtime_source(source: Path) -> SelectedRuntime | None:
    """Return only the validated immutable runtime carrying the invoking package."""
    prefix = Path(sys.prefix)
    runtime = prefix.parent
    try:
        source.resolve().relative_to(prefix.resolve())
    except ValueError:
        return None
    if prefix.name != "python" or runtime.parent.name != "runtime":
        return None
    return require_selected_runtime(runtime, carrier=True)
