"""Product, distribution, source, and package build identity."""

import json
import tomllib
import zipfile
from collections.abc import Mapping
from typing import TYPE_CHECKING
from typing import NamedTuple
from typing import cast

from packaging.utils import canonicalize_name
from packaging.version import InvalidVersion
from packaging.version import Version

import ethos
from ethos.contracts.outcome import refusal
from ethos.contracts.outcome import refuse

if TYPE_CHECKING:
    from pathlib import Path

from ethos.contracts.digest import is_object_id
from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.release.resources import BUILD_IDENTITY_RESOURCE
from ethos.repository.release.resources import WHEEL_RESOURCE_ROOT
from ethos.repository.release.resources import packaged_resource

_BUILD_SOURCE_INVALID = "build_source_identity_invalid"
_PACKAGE_BUILD_INVALID = "package_build_identity_invalid"
_PACKAGE_BUILD_MISSING = "package_build_identity_missing"


class BuildIdentity(NamedTuple):
    """One immutable package build identity without artifact-self hashes."""

    product_version: str
    distribution_version: str
    source_commit: str
    source_tree: str

    def projection(self) -> dict[str, str | int]:
        return {"schema_version": 2, **self._asdict()}


def product_version(root: Path) -> str:
    """Read and validate the sole tracked SemVer product-version authority."""
    source = load_repository_paradigm().release.version_file
    try:
        raw = (root / source).read_text(encoding="ascii")
    except (OSError, UnicodeError) as error:
        refuse(f"product_version_missing:{source}", cause=error)
    return product_version_from_text(raw)


def product_version_from_text(raw: str) -> str:
    """Validate exact text read from the tracked SemVer version authority."""
    value = raw.strip()
    if raw != f"{value}\n" or value != _canonical_semver(value):
        refuse(f"product_version_invalid:{load_repository_paradigm().release.version_file}")
    return value


def declares_running_product(manifest: bytes | None) -> bool:
    """A package manifest that names the running distribution belongs to a tree that builds it."""
    try:
        project = tomllib.loads((manifest or b"").decode())
        return canonicalize_name(project["project"]["name"]) == canonicalize_name(ethos.__name__)
    except KeyError, TypeError, UnicodeError, tomllib.TOMLDecodeError:
        return False


def build_identity(
    *,
    product: str,
    source_commit: str,
    source_tree: str,
    release: bool = False,
) -> BuildIdentity:
    """Compile exact source into a development or explicit release identity."""
    if not is_object_id(source_commit) or not is_object_id(source_tree):
        raise ValueError(_BUILD_SOURCE_INVALID)
    if not isinstance(release, bool):
        refuse("release_build_flag_invalid")
    if product != _canonical_semver(product):
        refuse("product_version_invalid")
    base = str(Version(product))
    distribution = base if release else f"{base}.dev0+g{source_commit}.t{source_tree}"
    return BuildIdentity(
        product,
        str(Version(distribution)),
        source_commit,
        source_tree,
    )


def build_identity_bytes(identity: BuildIdentity) -> bytes:
    """Serialize one build identity as canonical UTF-8 JSON bytes."""
    return _canonical(identity.projection())


def load_build_identity_bytes(raw: bytes) -> BuildIdentity:
    """Load one canonical package build identity."""
    try:
        identity = build_identity_from_projection(json.loads(raw.decode()))
    except (TypeError, UnicodeError, ValueError) as error:
        raise ValueError(_PACKAGE_BUILD_INVALID) from error
    if raw != _canonical(identity.projection()):
        raise ValueError(_PACKAGE_BUILD_INVALID)
    return identity


def build_identity_from_projection(payload: object) -> BuildIdentity:
    """Reconstruct one canonical build identity projection."""
    if not isinstance(payload, Mapping) or payload.get("schema_version") != 2:
        raise ValueError(_PACKAGE_BUILD_INVALID)
    try:
        identity = build_identity(
            product=str(payload["product_version"]),
            source_commit=str(payload["source_commit"]),
            source_tree=str(payload["source_tree"]),
            release=Version(str(payload["distribution_version"])).dev is None,
        )
    except (KeyError, TypeError, ValueError) as error:
        raise ValueError(_PACKAGE_BUILD_INVALID) from error
    if dict(payload) != identity.projection():
        raise ValueError(_PACKAGE_BUILD_INVALID)
    return identity


def is_release_build(identity: BuildIdentity) -> bool:
    """Return whether an identity denotes the exact explicit release version."""
    return Version(identity.distribution_version).dev is None


def packaged_build_identity() -> BuildIdentity:
    """Read the immutable identity carried by an installed wheel."""
    try:
        raw = packaged_resource(BUILD_IDENTITY_RESOURCE).read_bytes()
    except (FileNotFoundError, OSError) as error:
        raise ValueError(_PACKAGE_BUILD_MISSING) from error
    return load_build_identity_bytes(raw)


def wheel_build_identity(wheel: Path) -> BuildIdentity:
    """Read the complete immutable build identity carried by one wheel."""
    try:
        with zipfile.ZipFile(wheel) as archive:
            return load_build_identity_bytes(
                archive.read((WHEEL_RESOURCE_ROOT / BUILD_IDENTITY_RESOURCE).as_posix())
            )
    except (KeyError, OSError, ValueError, zipfile.BadZipFile) as error:
        refuse("hook_runtime_wheel_build_identity_invalid", cause=error)


def node_manifests_without_version(root: Path) -> None:
    """Refuse a product version in the root Node manifests, which `VERSION` alone owns."""
    root_package = _json_object(root / "package.json", "root")
    lock = _json_object(root / "package-lock.json", "root")
    raw_packages = lock.get("packages")
    packages = cast("dict[str, object]", raw_packages) if isinstance(raw_packages, dict) else {}
    root_locked = packages.get("")
    if "version" in root_package:
        refuse("package_version_parallel_owner:package.json")
    # A workspace would put a version into the lock that hosted supply hashes.
    if "version" in lock or not isinstance(root_locked, dict) or "version" in root_locked:
        refuse("package_version_parallel_owner:package-lock.json")


def _canonical_semver(raw: str) -> str:
    try:
        version = Version(raw)
    except InvalidVersion:
        return ""
    if version.epoch or version.post is not None or version.dev is not None or version.local:
        return ""
    value = ".".join(map(str, version.release)) if len(version.release) == 3 else ""
    if not value or version.pre is None:
        return value
    label = {"a": "alpha", "b": "beta", "rc": "rc"}.get(version.pre[0])
    return f"{value}-{label}.{version.pre[1]}" if label else ""


def _json_object(path: Path, label: str) -> dict[str, object]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(value, dict):
            return value
    except OSError, TypeError, UnicodeError, ValueError:
        pass
    gap = f"package_version_projection_invalid:{label}"
    raise refusal(gap)


def _canonical(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()
