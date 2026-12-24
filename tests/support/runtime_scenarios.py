"""Reusable scenarios for immutable runtime and hook contract tests."""

import hashlib
import os
import platform
import shutil
import subprocess
import sys
import uuid
from functools import cache
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING

import ethos
import ethos.adapters.repo.config_effects as config_effects
import ethos.adapters.repo.runtime.materialization.effect as runtime_materialization
import ethos.adapters.repo.runtime.pin_selection as pin_selection
import ethos.adapters.repo.runtime.transition as identity_transition
from ethos.adapters.repo.git import git_common_dir
from ethos.adapters.repo.hook.activation import materialize_hook_launchers
from ethos.adapters.repo.hook.observation import hook_runtime_binding
from ethos.adapters.repo.runtime.authority import expected_runtime_build
from ethos.adapters.repo.runtime.authority import runtime_build_identity
from ethos.adapters.repo.runtime.filesystem import runtime_executable
from ethos.adapters.repo.runtime.filesystem import runtime_python
from ethos.adapters.repo.runtime.filesystem import runtime_scripts
from ethos.adapters.repo.runtime.interpreter import PYTHON_FLAGS
from ethos.adapters.repo.runtime.manifest import runtime_digest
from ethos.adapters.repo.runtime.manifest import runtime_environment
from ethos.adapters.repo.runtime.manifest import runtime_file_inventory
from ethos.adapters.repo.runtime.manifest import runtime_manifest_bytes
from ethos.adapters.repo.runtime.materialization.python_environment import (
    observe_runtime_environment,
)
from ethos.adapters.repo.runtime.materialization.python_environment import same_python_identity
from ethos.adapters.repo.runtime.materialization.python_environment import same_python_path
from ethos.adapters.repo.runtime.pin_selection import mise_platform
from ethos.adapters.repo.runtime.selection import activate_runtime
from ethos.adapters.toolchain.mise import MISE_CONFIG
from ethos.adapters.toolchain.mise import MISE_LOCK
from ethos.contracts.digest import file_sha256
from ethos.repository.profile import load_repository_profile
from ethos.repository.release.identity import BuildIdentity
from ethos.repository.release.identity import build_identity
from ethos.repository.release.pin import ATTESTED_PROVENANCE
from ethos.repository.release.pin import PIN_KEY
from ethos.repository.release.pin import bare_entry
from ethos.repository.release.pin import pin_line

if TYPE_CHECKING:
    from collections.abc import Mapping

    import pytest

    from ethos.adapters.repo.hook.observation import HookRuntimeBinding

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
_GOVERNANCE_PYTHON: Path | None = None


def install_fixture_hook_runtime(
    root: Path, *, native_executables: Mapping[str, Path] | None = None
) -> HookRuntimeBinding:
    """Install a small valid runtime for non-runtime governance fixtures.

    Its build is the one the repository's hooks expect: the invoking build, resolved once per
    worker and source tree, or what `expected_runtime_build` selects for an `ethos` profile.
    """
    common = Path(git_common_dir(root))
    runtime_root = common / "ethos/runtime"
    staging = runtime_root / f".fixture-{uuid.uuid4().hex}"
    package = b"ethos fixture wheel\n"
    wheel_sha256 = hashlib.sha256(package).hexdigest()
    wheel = common / "ethos/packages" / wheel_sha256 / "ethos-fixture.whl"
    profile = load_repository_profile(root).declaration
    build = (
        expected_runtime_build(root).identity
        if profile is not None and profile.profile_id == "ethos"
        else _invoking_build(Path(ethos.__file__).resolve().parents[2])
    )
    environment = observe_runtime_environment(REPOSITORY_ROOT, Path(sys.executable))
    try:
        create_fixture_python(
            staging / "python",
            shared_executable=_GOVERNANCE_PYTHON,
            native_executables=native_executables,
        )
        runtime_files = runtime_file_inventory(staging)
        digest = runtime_digest(
            wheel_sha256=wheel_sha256,
            build=build,
            environment=environment,
            runtime_files=runtime_files,
        )
        target = runtime_root / digest
        (staging / "manifest.json").write_bytes(
            runtime_manifest_bytes(
                digest=digest,
                wheel_sha256=wheel_sha256,
                build=build,
                environment=environment,
                runtime_files=runtime_files,
            )
        )
        runtime_root.mkdir(parents=True, exist_ok=True)
        if target.exists():
            shutil.rmtree(staging)
        else:
            staging.rename(target)
        wheel.parent.mkdir(parents=True, exist_ok=True)
        wheel.write_bytes(package)
        assert file_sha256(wheel) == wheel_sha256
        activate_runtime(common, target)
        hooks = materialize_hook_launchers(common / "ethos/hooks")
        config_effects.set_common_config(
            root,
            {
                "extensions.worktreeConfig": "true",
                "gc.packRefs": "false",
                "core.hooksPath": hooks.as_posix(),
            },
        )
        binding = hook_runtime_binding(root, expected_build=build)
        if not binding["current"]:
            raise AssertionError(binding)
        return binding
    finally:
        shutil.rmtree(staging, ignore_errors=True)


@cache
def _invoking_build(source: Path) -> BuildIdentity:
    """Resolve one source tree's build once per worker, which runs that tree's code throughout."""
    return runtime_build_identity(source)


def create_fixture_python(
    target: Path,
    *,
    shared_executable: Path | None = None,
    native_executables: Mapping[str, Path] | None = None,
) -> None:
    """Bind fixture children to the invoking candidate and shared dependencies."""
    scripts = runtime_scripts(target)
    scripts.mkdir(parents=True)
    entry = scripts / "ethos"
    entry.write_text(runtime_materialization.render_console_script("ethos"))
    entry.chmod(0o755)
    source_python = Path(sys.executable).absolute()
    fixture_python = runtime_python(target)
    if shared_executable is None:
        shutil.copy(source_python, fixture_python)
        fixture_python.chmod(0o755)
    else:
        if shared_executable.stat().st_mode & 0o222:
            message = "shared fixture executable must be read-only"
            raise ValueError(message)
        os.link(shared_executable, fixture_python)
    for name, source in (native_executables or {}).items():
        executable = runtime_executable(target, name)
        shutil.copy(source, executable)
        executable.chmod(0o555)
    home = source_python.resolve().parent
    target.joinpath("pyvenv.cfg").write_text(
        f"home = {home.as_posix()}\n"
        "include-system-site-packages = false\n"
        f"version = {platform.python_version()}\n"
        f"executable = {source_python.as_posix()}\n",
        encoding="utf-8",
    )
    version = f"python{sys.version_info.major}.{sys.version_info.minor}"
    relative_site = Path(f"lib/{version}/site-packages")
    site_packages = target / relative_site
    source_site = Path(sys.prefix) / relative_site
    site_packages.mkdir(parents=True, exist_ok=True)
    candidate = Path(ethos.__file__).resolve().parent
    entries = [candidate.parent.as_posix(), source_site.resolve().as_posix()]
    # A fixture child that runs the real product directly follows the suite's hermetic rule too:
    # the host's own agent runtime above this test is not a runtime the child observes. A stub
    # candidate has no product to import, so it gets no line.
    if (candidate / "adapters/holder_identity.py").is_file():
        entries.append(REPOSITORY_ROOT.as_posix())
        entries.append(
            "import tests.support.hermetic_lineage as _hermetic; "
            "_hermetic.install_hermetic_lineage()"
        )
    # Fixture hooks run isolated (-B -I), which ignores the gate's PYTHONPYCACHEPREFIX; reading its
    # hash-checked bytecode spares every hook compiling its imports again.
    if sys.pycache_prefix:
        entries.append(
            f"import sys; sys.pycache_prefix = sys.pycache_prefix or {sys.pycache_prefix!r}"
        )
    (site_packages / "ethos-fixture.pth").write_text("\n".join(entries) + "\n", encoding="utf-8")
    declaration = candidate / "adapters/repo/hook/binding.toml"
    if declaration.is_file():
        destination = site_packages / "ethos/adapters/repo/hook/binding.toml"
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(declaration, destination)


def git_process(root: Path, *args: object, stdin: str = "") -> subprocess.CompletedProcess[str]:
    """Run Git and retain the complete process result for assertion-rich scenarios."""
    return subprocess.run(
        ("git", *(str(arg) for arg in args)),
        cwd=root,
        input=stdin,
        capture_output=True,
        text=True,
        check=False,
    )


def runtime_build(commit: str, tree: str, *, release: bool = False) -> BuildIdentity:
    """Construct one exact test build identity."""
    return build_identity(
        product="0.2.0-alpha.2", source_commit=commit, source_tree=tree, release=release
    )


def pinned_release_files(
    version: str, *, attested: bool = True, platform: str = ""
) -> dict[str, str]:
    """Render the Mise configuration and lock that pin one release for a fixture adopter.

    An attested pin is the bare entry with its setting and a lock entry that names the host's
    platform with provenance; any other is the pin line alone and an entry without provenance.
    """
    table = f'tools."{PIN_KEY}"'
    recorded = f'provenance = "{ATTESTED_PROVENANCE}"\n' if attested else ""
    return {
        MISE_CONFIG: bare_entry(version) if attested else f"[tools]\n{pin_line(version)}\n",
        MISE_LOCK: f'[[{table}]]\nversion = "{version}"\n\n'
        f'[{table}."platforms.{platform or mise_platform()}"]\n'
        f'checksum = "sha256:{"0" * 64}"\nurl = "https://example.invalid/ethos.tar.gz"\n{recorded}',
    }


def mise_installs(monkeypatch: pytest.MonkeyPatch, installs: Mapping[str, Path]) -> list[str]:
    """Answer `mise where` from the given installs by version, and record each tool asked for."""
    asked: list[str] = []

    def where(
        _root: Path, arguments: tuple[str, ...], **_kwargs: object
    ) -> subprocess.CompletedProcess[str]:
        asked.append(arguments[1])
        install = installs.get(arguments[1].rpartition("@")[2])
        return subprocess.CompletedProcess(arguments, install is None, f"{install or ''}\n", "")

    monkeypatch.setattr(pin_selection, "run_mise", where)
    return asked


def fixture_runtime_generation(
    runtime: Path, name: str, *, repository_private: bool = True, build: BuildIdentity | None = None
) -> Path:
    """Create a manifest-bound private generation for retirement scenarios."""
    staging = runtime.parent / f".{name}"
    staging.mkdir()
    (staging / "payload").write_bytes(name.encode())
    python = runtime_python(staging / "python")
    python.parent.mkdir(parents=True)
    python.write_bytes(b"fixture executable")
    identity = {
        "wheel_sha256": "f" * 64,
        "build": build or runtime_build("a" * 40, "a" * 40),
        "environment": runtime_environment(
            python_abi="fixture",
            python_version="3.12",
            python_implementation="cpython",
            dependency_lock_sha256="d" * 64,
        ),
        "runtime_files": runtime_file_inventory(staging),
        "repository_private": repository_private,
    }
    digest = runtime_digest(**identity)
    (staging / "manifest.json").write_bytes(runtime_manifest_bytes(digest=digest, **identity))
    target = runtime.parent / digest
    staging.rename(target)
    return target


def materialize_runtime_case(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    *,
    package_identity: BuildIdentity | None = None,
    legacy: bool = False,
) -> tuple[Path, Path]:
    """Materialize one deterministic immutable runtime without host package mutation."""
    for name, owner in (
        ("runtime_digest", runtime_digest),
        ("runtime_manifest_bytes", runtime_manifest_bytes),
    ):
        monkeypatch.setattr(
            runtime_materialization, name, partial(owner, repository_private=not legacy)
        )
    repo = tmp_path / "repo"
    repo.mkdir()
    assert git_process(repo, "init", "--quiet", "--initial-branch=dev").returncode == 0
    wheel = tmp_path / "ethos-test.whl"
    wheel.write_bytes(b"wheel")
    source_python = Path(sys.executable)
    python_facts = runtime_materialization.observe_python_facts(source_python)

    def resolve_fixture_python(project: Path) -> Path:
        assert project == REPOSITORY_ROOT
        return source_python

    def require_python_image_source(interpreter: Path) -> dict[str, str]:
        assert interpreter.samefile(source_python)
        return python_facts

    identity = package_identity or runtime_build_identity(REPOSITORY_ROOT)
    monkeypatch.setattr(identity_transition, "wheel_build_identity", lambda *_args: identity)
    locked_requirements = tmp_path / "locked-requirements.txt"
    locked_requirements.write_text("fixture==1\n", encoding="utf-8")

    def prepare_requirements(project: Path, *_args: object, **_kwargs: object) -> Path:
        assert project == REPOSITORY_ROOT
        return locked_requirements

    def materialize_python(
        target: Path,
        _source: Path,
        _interpreter: Path,
        _wheel: Path,
        *,
        dependency_python: Path | None = None,
        python_facts: dict[str, str] | None = None,
        locked_requirements: Path | None,
    ) -> None:
        assert python_facts is not None
        assert locked_requirements == tmp_path / "locked-requirements.txt"
        assert dependency_python is not None
        assert dependency_python.samefile(source_python)
        create_fixture_python(target)
        package = target / "lib/python3.14/site-packages/ethos/module.py"
        package.parent.mkdir(parents=True, exist_ok=True)
        package.write_text("original\n", encoding="utf-8")

    def require_runtime_execution(text: str, *, smoke: bool) -> None:
        """Model the lightweight fixture interpreter, not structural validation."""
        assert type(text) is str, type(text)
        runtime = Path(text)
        python = runtime_executable(runtime / "python", "python")
        facts = runtime_materialization.observe_python_facts(python)
        assert same_python_path(facts["executable"], python), facts
        assert same_python_path(facts["prefix"], runtime / "python"), facts
        assert same_python_identity(facts, python_facts), facts
        if smoke:
            completed = subprocess.run(
                (str(python), *PYTHON_FLAGS, "-m", "ethos.cli", "--version"),
                capture_output=True,
                text=True,
                check=False,
                timeout=10,
            )
            if completed.returncode or not completed.stdout.strip():
                message = f"fixture_runtime_module_smoke_failed:{completed.stderr.strip()}"
                raise ValueError(message)

    for name, implementation in {
        "resolve_locked_environment_python": resolve_fixture_python,
        "require_python_image_source": require_python_image_source,
        "resolve_runtime_wheel": lambda *_a, **_k: wheel,
        "resolve_runtime_project": lambda _source: REPOSITORY_ROOT,
        "prepare_locked_requirements": prepare_requirements,
        "materialize_python_image": materialize_python,
        "require_runtime_execution": require_runtime_execution,
    }.items():
        monkeypatch.setattr(runtime_materialization, name, implementation)
    return repo, runtime_materialization.materialize_runtime(
        repo, source_python, expected_build=identity, build_source=REPOSITORY_ROOT
    )


def materialized_activation_case(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> tuple[Path, Path, Path]:
    """Provide a validated tiny runtime without rebuilding it during activation."""
    repo, runtime = materialize_runtime_case(tmp_path, monkeypatch)
    monkeypatch.setattr(runtime_materialization, "materialize_runtime", lambda *_a, **_k: runtime)
    return repo, runtime, Path(git_common_dir(repo))


def linked_runtime_case(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> tuple[Path, Path, Path, Path]:
    """Construct two linked worktrees sharing one materialized runtime."""
    repo, runtime = materialize_runtime_case(tmp_path, monkeypatch)
    monkeypatch.setattr(
        runtime_materialization, "materialize_runtime", lambda *_args, **_kwargs: runtime
    )
    (repo / "tracked.txt").write_text("base\n", encoding="utf-8")
    assert git_process(repo, "add", "tracked.txt").returncode == 0
    overrides = ("core.hooksPath=/dev/null", "user.name=test", "user.email=test@example.com")
    options = tuple(argument for value in overrides for argument in ("-c", value))
    assert git_process(repo, *options, "commit", "-m", "base").returncode == 0
    linked = tmp_path / "linked"
    assert git_process(repo, "worktree", "add", "-q", "-b", "work/linked", linked).returncode == 0
    common = Path(git_common_dir(repo))
    return repo, linked, runtime, common / "ethos" / "hooks"


def candidate_runtime(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, *, status: str) -> Path:
    """Bind one candidate-worktree observation for reference-transition scenarios."""
    candidate = tmp_path / "candidate"
    candidate.mkdir()
    policy = type(
        "Policy",
        (),
        {
            "candidate_branch": "candidate/dev",
            "accepted_branch": "dev",
            "release_branch": "main",
            "release_mirror": "independent",
            "role_for_branch": lambda _self, _branch: "accepted",
        },
    )()
    for name, implementation in {
        "ethos.adapters.admission.ref_move_policy.resolve_ref_move_policy": lambda *_args: policy,
        "ethos.adapters.repo.status.workspace.worktree_records": lambda *_args, **_kwargs: [
            {"branch": "candidate/dev", "path": candidate, "head": "b" * 40}
        ],
        "ethos.adapters.repo.hook.admission.run_git": lambda *_args, **_kwargs: (
            subprocess.CompletedProcess([], 0, status, "")
        ),
    }.items():
        monkeypatch.setattr(name, implementation)
    return candidate


def empty_node_package_supply(root: Path) -> Path:
    supply = root / "node_modules"
    supply.mkdir(parents=True)
    (root / "package-lock.json").write_text(
        '{"lockfileVersion":3,"packages":{"":{}}}\n', encoding="utf-8"
    )
    (supply / ".package-lock.json").write_text(
        '{"lockfileVersion":3,"packages":{}}\n', encoding="utf-8"
    )
    return supply


def unreadable_declaration(monkeypatch: pytest.MonkeyPatch, root: Path) -> list[Path]:
    """Fail each read of a ``binding.toml`` under ``root``; return the paths it was asked for."""
    reader = Path.read_text
    paths: list[Path] = []

    def unreadable(path, *args, **kwargs):
        if path.name == "binding.toml" and path.is_relative_to(root):
            paths.append(path)
            message = "selected_declaration_unreadable"
            raise PermissionError(message)
        return reader(path, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", unreadable)
    return paths


def answer_which(monkeypatch: pytest.MonkeyPatch, **found: str | None) -> None:
    """Answer `shutil.which` for each named tool and leave every other name to the host."""
    host = shutil.which
    monkeypatch.setattr(
        shutil,
        "which",
        lambda name, *args, **kwargs: found[name] if name in found else host(name, *args, **kwargs),
    )
