"""Canonical identity model for one immutable Python runtime carrier."""

import hashlib
import json
import os
import platform
import shlex
import stat
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING
from typing import NamedTuple
from typing import NoReturn

from ethos.adapters.repo.runtime.inventory_memo import open_inventory_memo
from ethos.contracts.digest import is_sha256_hex
from ethos.contracts.outcome import Outcome
from ethos.contracts.outcome import OutcomeError
from ethos.repository.release.identity import build_identity_from_projection

if TYPE_CHECKING:
    from collections.abc import Iterable
    from collections.abc import Mapping

    from ethos.adapters.repo.runtime.inventory_memo import InventoryMemo
    from ethos.repository.release.identity import BuildIdentity

_SCHEMA_VERSION = 7
_LEGACY_SCHEMA_VERSION = 6
_ENVIRONMENT_INVALID = "hook_runtime_environment_invalid"
_MANIFEST_INVALID = "hook_runtime_manifest_invalid"
_PAYLOAD_MISMATCH = "hook_runtime_payload_mismatch"
# A payload refusal lists this many paths of each kind and counts them all: an image with
# thousands of bytecode files must not make one refusal thousands of lines long.
_LISTED_PATHS = 20


class RuntimeEnvironment(NamedTuple):
    """Interpreter and dependency closure bound by a runtime identity."""

    python_abi: str
    python_version: str
    python_implementation: str
    dependency_lock_sha256: str
    platform: str
    architecture: str


class RuntimeManifest(NamedTuple):
    """One canonical runtime identity and its exact executable bytes."""

    digest: str
    wheel_sha256: str
    build: BuildIdentity
    environment: RuntimeEnvironment
    runtime_files: dict[str, str]
    repository_private: bool

    def projection(self) -> dict[str, object]:
        version = _SCHEMA_VERSION if self.repository_private else _LEGACY_SCHEMA_VERSION
        payload: dict[str, object] = {
            "schema_version": version,
            "runtime_digest": self.digest,
            "wheel_sha256": self.wheel_sha256,
            **self.environment._asdict(),
            **{
                key: value
                for key, value in self.build.projection().items()
                if key != "schema_version"
            },
            "runtime_files": self.runtime_files,
        }
        if self.repository_private:
            payload["repository_private"] = True
        return payload


def runtime_environment(
    *,
    python_abi: str,
    python_version: str,
    python_implementation: str,
    dependency_lock_sha256: str,
    platform_name: str | None = None,
    architecture_name: str | None = None,
) -> RuntimeEnvironment:
    """Construct and validate one platform-qualified runtime environment."""
    environment = RuntimeEnvironment(
        python_abi,
        python_version,
        python_implementation,
        dependency_lock_sha256,
        platform_name or platform.system().lower(),
        canonical_architecture(architecture_name or platform.machine()),
    )
    if not all(environment) or not is_sha256_hex(environment.dependency_lock_sha256):
        raise ValueError(_ENVIRONMENT_INVALID)
    return environment


def runtime_digest(
    *,
    wheel_sha256: str,
    build: BuildIdentity,
    environment: RuntimeEnvironment,
    runtime_files: dict[str, str],
    repository_private: bool = True,
) -> str:
    """Return the content address for one complete executable runtime closure."""
    payload = {
        "schema_version": _SCHEMA_VERSION if repository_private else _LEGACY_SCHEMA_VERSION,
        "wheel_sha256": wheel_sha256,
        **{key: value for key, value in build.projection().items() if key != "schema_version"},
        **environment._asdict(),
        "runtime_files": runtime_files,
    }
    if repository_private:
        payload["repository_private"] = True
    return hashlib.sha256(_canonical(payload)).hexdigest()


def runtime_file_inventory(runtime: Path) -> dict[str, str]:
    """Hash every runtime file and symlink without following authority outside its root.

    A payload that cannot be inventoried exactly, such as one holding bytecode or an
    unreadable entry, is a payload mismatch: no manifest can declare it.
    """
    records, bytecode = runtime_payload_inventory(runtime)
    if bytecode:
        raise ValueError(_PAYLOAD_MISMATCH)
    return records


def require_runtime_payload(runtime: Path, declared: Mapping[str, str]) -> None:
    """Refuse a runtime whose files differ from those its manifest declares, naming each path.

    Bytecode is unexpected, each `__pycache__` directory as one path. Only a difference made of
    bytecode alone names a repair: deleting all of it below the runtime loses no declared file.
    """
    present, bytecode = runtime_payload_inventory(runtime)
    extra = present.keys() - declared.keys()
    missing = declared.keys() - present.keys()
    shared = present.keys() & declared.keys()
    changed = [path for path in shared if present[path] != declared[path]]
    if not (bytecode or extra or missing or changed):
        return
    only_bytecode = not (extra or missing or changed)
    below = shlex.quote(runtime.as_posix())
    repair = f"delete every __pycache__ directory and .pyc file below {below}, then rerun"
    raise OutcomeError(
        Outcome.of("block", _PAYLOAD_MISMATCH, next_action=repair if only_bytecode else ""),
        observation=_differences(runtime, [*extra, *bytecode], missing, changed),
    )


def _differences(
    runtime: Path, unexpected: Iterable[str], missing: Iterable[str], changed: Iterable[str]
) -> dict[str, object]:
    """Name the runtime and its differing paths of each kind: the first ones sorted, all counted."""
    found = {
        "unexpected": sorted(unexpected),
        "missing": sorted(missing),
        "changed": sorted(changed),
    }
    return {
        "runtime": runtime.as_posix(),
        **{kind: listed[:_LISTED_PATHS] for kind, listed in found.items()},
        "counts": {kind: len(listed) for kind, listed in found.items()},
    }


def runtime_payload_inventory(runtime: Path) -> tuple[dict[str, str], list[str]]:
    """Hash the runtime's files and list its bytecode, each `__pycache__` directory as one path.

    An entry that cannot be inventoried exactly, such as an unreadable one, is a payload mismatch
    with no path: its cause is not a list of files. The memo keeps the digests either way.
    """
    if runtime.is_symlink() or not runtime.is_dir():
        raise ValueError(_PAYLOAD_MISMATCH)
    root = runtime.resolve()
    memo = open_inventory_memo(root)
    records: dict[str, str] = {}
    bytecode: list[str] = []
    pending = [(runtime, "")]
    try:
        while pending:
            parent, prefix = pending.pop()
            with os.scandir(parent) as entries:
                for entry in entries:
                    path = Path(entry.path)
                    relative = prefix + entry.name
                    if entry.name == "__pycache__" or path.suffix == ".pyc":
                        bytecode.append(relative)
                        continue
                    if relative == "manifest.json":
                        continue
                    state = entry.stat(follow_symlinks=False)
                    if stat.S_ISDIR(state.st_mode):
                        pending.append((path, relative + "/"))
                    else:
                        records[relative] = _entry_record(memo, path, relative, state, root=root)
    except (OSError, RuntimeError, UnicodeError, ValueError) as error:
        raise ValueError(_PAYLOAD_MISMATCH) from error
    if memo is not None:
        memo.save()
    return dict(sorted(records.items())), bytecode


def _entry_record(
    memo: InventoryMemo | None, path: Path, relative: str, state: os.stat_result, *, root: Path
) -> str:
    mode = state.st_mode
    if memo is None or not stat.S_ISREG(mode):
        return _inventory_entry_digest(path, root=root, mode=mode)
    return memo.digest(
        relative, state, partial(_inventory_entry_digest, path, root=root, mode=mode)
    )


def _inventory_entry_digest(path: Path, *, root: Path, mode: int) -> str:
    permissions = stat.S_IMODE(mode)
    if stat.S_ISLNK(mode):
        target = path.readlink()
        if target.is_absolute():
            _raise_payload_mismatch()
        path.resolve(strict=True).relative_to(root)
        payload = b"symlink\0" + f"{permissions:o}\0".encode() + target.as_posix().encode()
        return hashlib.sha256(payload).hexdigest()
    if not stat.S_ISREG(mode):
        _raise_payload_mismatch()
    hasher = hashlib.sha256(b"file\0" + f"{permissions:o}\0".encode())
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def runtime_manifest_bytes(
    *,
    digest: str,
    wheel_sha256: str,
    build: BuildIdentity,
    environment: RuntimeEnvironment,
    runtime_files: dict[str, str],
    repository_private: bool = True,
) -> bytes:
    """Serialize one validated runtime manifest as canonical UTF-8 JSON."""
    manifest = RuntimeManifest(
        digest, wheel_sha256, build, environment, runtime_files, repository_private
    )
    _validate(manifest)
    return _canonical(manifest.projection()) + b"\n"


def load_runtime_manifest_bytes(raw: bytes) -> RuntimeManifest:
    """Load one canonical runtime manifest without observing its filesystem."""
    try:
        payload = json.loads(raw.decode("utf-8"))
        if not isinstance(payload, dict):
            _raise_manifest_invalid()
        version = payload.get("schema_version")
        private = payload.get("repository_private", False)
        if (
            type(version) is not int
            or version not in {_LEGACY_SCHEMA_VERSION, _SCHEMA_VERSION}
            or private is not (version == _SCHEMA_VERSION)
        ):
            _raise_manifest_invalid()
        build = build_identity_from_projection(
            {
                "schema_version": 2,
                **{
                    key: payload[key]
                    for key in (
                        "product_version",
                        "distribution_version",
                        "source_commit",
                        "source_tree",
                    )
                },
            }
        )
        environment = runtime_environment(
            python_abi=str(payload["python_abi"]),
            python_version=str(payload["python_version"]),
            python_implementation=str(payload["python_implementation"]),
            dependency_lock_sha256=str(payload["dependency_lock_sha256"]),
            platform_name=str(payload["platform"]),
            architecture_name=str(payload["architecture"]),
        )
    except (KeyError, TypeError, UnicodeError, ValueError) as error:
        raise ValueError(_MANIFEST_INVALID) from error
    files = payload.get("runtime_files")
    if not isinstance(files, dict):
        raise TypeError(_MANIFEST_INVALID)
    manifest = RuntimeManifest(
        str(payload["runtime_digest"]),
        str(payload["wheel_sha256"]),
        build,
        environment,
        {str(path): str(digest) for path, digest in files.items()},
        private,
    )
    _validate(manifest)
    if payload != manifest.projection() or raw != _canonical(payload) + b"\n":
        raise ValueError(_MANIFEST_INVALID)
    return manifest


def _validate(manifest: RuntimeManifest) -> None:
    if (
        not all(map(is_sha256_hex, (manifest.digest, manifest.wheel_sha256)))
        or not manifest.runtime_files
        or any(
            not _valid_inventory_path(path) or not is_sha256_hex(digest)
            for path, digest in manifest.runtime_files.items()
        )
        or type(manifest.repository_private) is not bool
        or runtime_digest(
            wheel_sha256=manifest.wheel_sha256,
            build=manifest.build,
            environment=manifest.environment,
            runtime_files=manifest.runtime_files,
            repository_private=manifest.repository_private,
        )
        != manifest.digest
    ):
        raise ValueError(_MANIFEST_INVALID)


def _canonical(payload: object) -> bytes:
    return json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()


def canonical_architecture(value: str) -> str:
    """Normalize common architecture aliases for runtime identity comparison."""
    normalized = value.strip().lower().replace("-", "_")
    return {
        "aarch64": "arm64",
        "amd64": "x86_64",
        "x64": "x86_64",
    }.get(normalized, normalized)


def _valid_inventory_path(value: str) -> bool:
    path = Path(value)
    return (
        bool(value)
        and not path.is_absolute()
        and ".." not in path.parts
        and path.name != "manifest.json"
    )


def _raise_manifest_invalid() -> NoReturn:
    raise ValueError(_MANIFEST_INVALID)


def _raise_payload_mismatch() -> NoReturn:
    raise ValueError(_PAYLOAD_MISMATCH)
