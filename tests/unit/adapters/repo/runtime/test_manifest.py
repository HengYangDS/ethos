"""Tests for the concrete semantic owner named by this module path."""

import json
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

import pytest

import ethos
import ethos.adapters.repo.runtime.filesystem as runtime_filesystem
import ethos.adapters.repo.runtime.manifest as runtime_manifest
import ethos.adapters.repo.runtime.materialization.effect as runtime_materialization
import tests.support.runtime_scenarios as runtime_scenarios
from ethos.adapters.repo.runtime.authority import expected_runtime_build
from ethos.adapters.repo.runtime.filesystem import runtime_executable
from ethos.adapters.repo.runtime.manifest import load_runtime_manifest_bytes
from ethos.adapters.repo.runtime.manifest import require_runtime_payload
from ethos.adapters.repo.runtime.manifest import runtime_digest
from ethos.adapters.repo.runtime.manifest import runtime_environment
from ethos.adapters.repo.runtime.manifest import runtime_file_inventory
from ethos.adapters.repo.runtime.manifest import runtime_manifest_bytes
from tests.support.runtime_scenarios import create_fixture_python
from tests.support.runtime_scenarios import materialize_runtime_case
from tests.support.runtime_scenarios import runtime_build


@pytest.mark.parametrize("source", ["current", "alternate", "package"])
def test_fixture_python_is_bounded_and_executes_selected_source(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, source: str
) -> None:
    runtime = tmp_path / "python"
    module = Path(ethos.__file__).resolve()
    if source != "current":
        module = tmp_path / source / ("src" if source == "alternate" else "site-packages")
        module /= "ethos/__init__.py"
        module.parent.mkdir(parents=True)
        module.write_text('"""Selected fixture source, not the parent environment."""\n')
        monkeypatch.setattr(ethos, "__file__", str(module))

    create_fixture_python(runtime)

    payload = tuple(path for path in runtime.rglob("*") if path.is_file())
    assert len(payload) <= 6
    completed = subprocess.run(
        (
            runtime_executable(runtime, "python").as_posix(),
            "-B",
            "-I",
            "-c",
            (
                "import ethos,json,nox,sys; "
                "print(json.dumps({'prefix':sys.prefix,'source':ethos.__file__,'nox':nox.__file__}))"
            ),
        ),
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode == 0, completed.stderr
    observed = json.loads(completed.stdout)
    assert Path(observed["prefix"]).resolve() == runtime.resolve()
    assert Path(observed["source"]).resolve() == module
    assert not Path(observed["nox"]).resolve().is_relative_to(runtime.resolve())


def test_governance_fixture_reuses_owned_binary_but_not_environment(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Repeated governance fixtures avoid new executable inodes without sharing state."""
    shared = tmp_path / "supply-python"
    shutil.copy2(sys.executable, shared)
    shared.chmod(0o555)
    original = shared.read_bytes()
    monkeypatch.setattr(runtime_scenarios, "_GOVERNANCE_PYTHON", shared, raising=False)
    bindings = []
    for name in ("first", "second"):
        repo = tmp_path / name
        repo.mkdir()
        subprocess.run(["git", "init", "--quiet", "--initial-branch=dev"], cwd=repo, check=True)
        bindings.append(runtime_scenarios.install_fixture_hook_runtime(repo))
    first, second = (Path(item["python"]) for item in bindings)

    assert first.samefile(shared)
    assert second.samefile(shared)
    assert first.parent.parent != second.parent.parent
    for executable in (first, second):
        prefix = subprocess.check_output(
            [str(executable), "-B", "-I", "-c", "import sys; print(sys.prefix)"], text=True
        ).strip()
        assert Path(prefix).resolve() == executable.parent.parent.resolve()

    first.unlink()
    assert second.read_bytes() == original
    assert shared.stat().st_mode & 0o222 == 0
    runtime_filesystem.remove_owned_path(second.parent.parent)
    assert shared.read_bytes() == original
    assert shared.stat().st_mode & 0o222 == 0
    assert shared.stat().st_nlink == 1


def test_runtime_inventory_hashes_actual_bytes_without_location_aliases(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Construct child names once while preserving bytes and internal link identities."""
    relative_to, observed, inventories = Path.relative_to, [], []

    def observe(path, *args, **kwargs):
        observed.append(path)
        return relative_to(path, *args, **kwargs)

    monkeypatch.setattr(Path, "relative_to", observe)
    for runtime in (tmp_path / "first", tmp_path / "second"):
        script = runtime / "python/bin/ethos"
        script.parent.mkdir(parents=True)
        script.write_text(f"#!{runtime}/python/bin/python\n", encoding="utf-8")
        (runtime / "link").symlink_to(Path("python/bin/ethos"))
        inventories.append(runtime_file_inventory(runtime))
        assert inventories[-1].keys() == {"link", "python/bin/ethos"}
        assert observed.count(script) == 1  # Only the link's resolved-target containment check.
    assert inventories[0] != inventories[1]


def test_runtime_identity_binds_write_permission(tmp_path: Path) -> None:
    """A file's permission bits are part of its identity: a sealed file is not an open one."""
    payload = tmp_path / "python"
    payload.write_bytes(b"payload")
    digest = vars(runtime_manifest)["_inventory_entry_digest"]
    sealed, extracted = (
        digest(payload, root=tmp_path, mode=stat.S_IFREG | permissions)
        for permissions in (0o444, 0o666)
    )
    assert sealed != extracted


def test_runtime_identity_distinguishes_canonical_architectures() -> None:
    common = {
        "python_abi": "cpython-314",
        "python_version": "3.14.7",
        "python_implementation": "cpython",
        "dependency_lock_sha256": "d" * 64,
        "platform_name": "linux",
    }
    arm = runtime_environment(**common, architecture_name="aarch64")
    x86 = runtime_environment(**common, architecture_name="AMD64")
    inputs = {
        "wheel_sha256": "e" * 64,
        "build": runtime_build("a" * 40, "b" * 40),
        "runtime_files": {"python": "f" * 64},
    }

    assert (arm.architecture, x86.architecture) == ("arm64", "x86_64")
    assert runtime_digest(**inputs, environment=arm) != runtime_digest(**inputs, environment=x86)
    assert runtime_digest(**inputs, environment=arm, repository_private=True) != runtime_digest(
        **inputs, environment=arm, repository_private=False
    )


@pytest.mark.parametrize(
    ("machine", "architecture"),
    [("aarch64", "arm64"), ("arm64", "arm64"), ("x86_64", "x86_64")],
)
def test_runtime_identity_names_the_machine_its_interpreter_executes(
    monkeypatch: pytest.MonkeyPatch, machine: str, architecture: str
) -> None:
    """A runtime's environment names the machine that its own process reports."""
    monkeypatch.setattr(runtime_manifest.platform, "machine", lambda: machine)
    environment = runtime_environment(
        python_abi="cpython-314",
        python_version="3.14.7",
        python_implementation="cpython",
        dependency_lock_sha256="d" * 64,
    )

    assert environment.architecture == architecture


@pytest.mark.parametrize("manifest_kind", ["legacy", "private"])
def test_runtime_manifest_rejects_fractional_schema_version(manifest_kind: str) -> None:
    """Canonical JSON spelling cannot turn a fractional version into an integer."""
    repository_private = manifest_kind == "private"
    identity = {
        "wheel_sha256": "e" * 64,
        "build": runtime_build("a" * 40, "b" * 40),
        "environment": runtime_environment(
            python_abi="cpython-314",
            python_version="3.14.7",
            python_implementation="cpython",
            dependency_lock_sha256="d" * 64,
            platform_name="linux",
            architecture_name="aarch64",
        ),
        "runtime_files": {"python": "f" * 64},
        "repository_private": repository_private,
    }
    raw = runtime_manifest_bytes(digest=runtime_digest(**identity), **identity)
    version = 7 if repository_private else 6
    malformed = raw.replace(
        f'"schema_version":{version}'.encode(), f'"schema_version":{version}.0'.encode()
    )
    assert malformed != raw

    with pytest.raises(ValueError, match="hook_runtime_manifest_invalid"):
        load_runtime_manifest_bytes(malformed)


@pytest.mark.parametrize(
    "drift",
    [
        "manifest",
        "schema",
        "digest",
        "wheel",
        "abi",
        "python_version",
        "dependency_lock",
        "platform",
        "architecture",
        "source_commit",
        "source_tree",
        "files",
        "python",
        "hash",
    ],
)
def test_hook_runtime_manifest_rejects_every_binding_drift(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, drift: str
) -> None:
    repo, venv = materialize_runtime_case(tmp_path, monkeypatch)
    runtime = venv.parent
    manifest = runtime / "manifest.json"
    python = runtime_executable(venv, "python")
    if drift == "manifest":
        manifest.chmod(0o644)
        manifest.write_text("not-json", encoding="utf-8")
    elif drift == "schema":
        payload = json.loads(manifest.read_text(encoding="utf-8"))
        payload["schema_version"] = 1
        manifest.chmod(0o644)
        manifest.write_text(json.dumps(payload), encoding="utf-8")
    elif drift == "python":
        python.parent.chmod(0o755)
        python.unlink()
    elif drift == "hash":
        python.chmod(0o755)
        python.write_text("drift\n", encoding="utf-8")
    else:
        payload = json.loads(manifest.read_text(encoding="utf-8"))
        key = {
            "digest": "runtime_digest",
            "wheel": "wheel_sha256",
            "abi": "python_abi",
            "python_version": "python_version",
            "dependency_lock": "dependency_lock_sha256",
            "platform": "platform",
            "architecture": "architecture",
            "source_commit": "source_commit",
            "source_tree": "source_tree",
            "files": "runtime_files",
        }[drift]
        payload[key] = {} if drift == "files" else "drift"
        manifest.chmod(0o644)
        manifest.write_text(json.dumps(payload), encoding="utf-8")
    payload_drift = drift in {"python", "hash"}
    reason = "hook_runtime_payload_mismatch" if payload_drift else "hook_runtime_manifest_invalid"

    with pytest.raises(ValueError, match=reason):
        runtime_materialization.materialize_runtime(
            repo, Path(sys.executable), expected_build=expected_runtime_build(repo).identity
        )


@pytest.mark.parametrize("kind", ["absolute", "outside", "dangling", "cyclic"])
def test_runtime_inventory_rejects_non_closed_symlinks(tmp_path: Path, kind: str) -> None:
    runtime = tmp_path / "runtime"
    runtime.mkdir()
    target = runtime / "target"
    target.write_text("owned\n", encoding="utf-8")
    link = runtime / "link"
    if kind == "absolute":
        link.symlink_to(target)
    elif kind == "outside":
        external = tmp_path / "external"
        external.write_text("external\n", encoding="utf-8")
        link.symlink_to(Path("../external"))
    elif kind == "dangling":
        link.symlink_to(Path("missing"))
    else:
        link.symlink_to(Path("cycle"))
        (runtime / "cycle").symlink_to(Path("link"))

    with pytest.raises(ValueError, match="hook_runtime_payload_mismatch"):
        runtime_file_inventory(runtime)


@pytest.mark.parametrize("kind", ["cache", "bytecode", "unreadable"])
def test_runtime_inventory_rejects_unverifiable_subtrees_without_changing_content(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kind: str
) -> None:
    runtime = tmp_path / "run time"
    subtree = runtime / ("__pycache__" if kind == "cache" else "subtree")
    subtree.mkdir(parents=True)
    sentinel = subtree / ("payload.pyc" if kind == "bytecode" else "payload")
    sentinel.write_bytes(b"retained content")
    scandir = os.scandir

    def readable(path):
        if kind == "unreadable" and Path(path) == subtree:
            raise PermissionError
        return scandir(path)

    with monkeypatch.context() as patch:
        patch.setattr(os, "scandir", readable)
        with pytest.raises(ValueError, match="hook_runtime_payload_mismatch") as plain:
            runtime_file_inventory(runtime)
        with pytest.raises(ValueError, match="hook_runtime_payload_mismatch") as named:
            require_runtime_payload(runtime, {})
    assert sentinel.read_bytes() == b"retained content"
    assert not hasattr(plain.value, "observation")
    listed = {"cache": ["__pycache__"], "bytecode": ["subtree/payload.pyc"]}.get(kind)
    observation = getattr(named.value, "observation", {})
    assert (observation.get("unexpected"), observation.get("runtime")) == (
        (listed, runtime.as_posix()) if listed else (None, None)
    )
    if listed:
        assert named.value.outcome.next_action == (
            "delete every __pycache__ directory and .pyc file below "
            f"'{runtime.as_posix()}', then rerun"
        )


def test_payload_mismatch_lists_twenty_paths_of_each_kind_and_names_no_repair_beside_files(
    tmp_path: Path,
) -> None:
    names = [f"{index:02}" for index in range(21)]
    declared: dict[str, str] = {}
    for name in names:
        (tmp_path / f"package{name}/__pycache__").mkdir(parents=True)
        (tmp_path / f"package{name}/module.py").write_text("present\n", encoding="utf-8")
        declared |= {f"package{name}/module.py": "0" * 64, f"removed{name}.py": "0" * 64}
    (tmp_path / "added.py").write_text("undeclared\n", encoding="utf-8")
    with pytest.raises(ValueError, match="hook_runtime_payload_mismatch") as refused:
        require_runtime_payload(tmp_path, declared)
    observation = refused.value.observation
    bytecode = [f"package{name}/__pycache__" for name in names]
    assert observation["unexpected"] == ["added.py", *bytecode[:19]]
    assert observation["missing"] == [f"removed{name}.py" for name in names[:20]]
    assert observation["changed"] == [f"package{name}/module.py" for name in names[:20]]
    assert observation["counts"] == {"unexpected": 22, "missing": 21, "changed": 21}
    assert refused.value.outcome.next_action == ""
