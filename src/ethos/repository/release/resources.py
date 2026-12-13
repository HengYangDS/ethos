"""Resolve read-only product inputs without adopting caller-owned lookalikes."""

import base64
import hashlib
import os
import stat
import tomllib
from importlib.metadata import PackageNotFoundError
from importlib.metadata import distribution
from importlib.resources import files
from pathlib import Path
from pathlib import PurePosixPath

WHEEL_RESOURCE_ROOT = PurePosixPath("ethos/resources")
SDIST_RESOURCE_ROOT = PurePosixPath("src") / WHEEL_RESOURCE_ROOT
GUIDANCE_RESOURCE = PurePosixPath("skills/ethos-repository-work/SKILL.md")
BUILD_IDENTITY_RESOURCE = PurePosixPath("build/identity.json")
# The wheel table of the Python manifest that names the repository files a package carries.
CARRIED_TABLE = "force-include"


def wheel_carried(manifest: str) -> dict[str, str]:
    """Return each repository file or directory that the manifest's wheel carries, with its place.

    A manifest without that table, or with another value in its place, carries nothing; one
    that cannot be parsed raises its error.
    """
    return _carried(_wheel_table(manifest))


def wheel_sources(manifest: str) -> tuple[str, ...]:
    """Return the repository paths that the manifest's wheel is built from.

    These are its packages, then the files and directories its carried table names; a manifest
    without a wheel table names none, and one that cannot be parsed raises its error.
    """
    wheel = _wheel_table(manifest)
    return (*_packages(wheel), *_carried(wheel))


def shipped_sources(manifest: str) -> dict[PurePosixPath, PurePosixPath]:
    """Map each place below the wheel's resource root to the repository path that fills it.

    A package ships its own files under its name, and the carried table places repository files
    and directories; what lands outside the resource root is not mapped. A package that holds the
    root maps the empty path to its own resource directory. One source is kept per place, the
    carried table's over a package's. A manifest that cannot be parsed raises its error.
    """
    wheel = _wheel_table(manifest)
    placed = [(PurePosixPath(PurePosixPath(package).name), package) for package in _packages(wheel)]
    placed += [(PurePosixPath(target), source) for source, target in _carried(wheel).items()]
    shipped: dict[PurePosixPath, PurePosixPath] = {}
    for target, source in placed:
        if target.is_relative_to(WHEEL_RESOURCE_ROOT):
            shipped[target.relative_to(WHEEL_RESOURCE_ROOT)] = PurePosixPath(source)
        elif WHEEL_RESOURCE_ROOT.is_relative_to(target):
            below = WHEEL_RESOURCE_ROOT.relative_to(target)
            shipped[PurePosixPath()] = PurePosixPath(source) / below
    return shipped


def _wheel_table(manifest: str) -> dict[str, object]:
    """Return the manifest's wheel target table, or an empty one where it declares none."""
    try:
        wheel = tomllib.loads(manifest)["tool"]["hatch"]["build"]["targets"]["wheel"]
    except KeyError, TypeError:
        return {}
    return wheel if isinstance(wheel, dict) else {}


def _packages(wheel: dict[str, object]) -> tuple[str, ...]:
    """Return the wheel table's package directories, or none where it lists none."""
    packages = wheel.get("packages")
    if not isinstance(packages, list):
        return ()
    return tuple(package for package in packages if isinstance(package, str))


def _carried(wheel: dict[str, object]) -> dict[str, str]:
    """Return the wheel table's carried files with their places, or none where it has no table."""
    table = wheel.get(CARRIED_TABLE)
    if not isinstance(table, dict):
        return {}
    return {str(source): str(target) for source, target in table.items()}


def _relative_name(relative: str | PurePosixPath) -> PurePosixPath:
    name = PurePosixPath(relative)
    if name.is_absolute() or ".." in name.parts:
        message = "product_resource_path_invalid"
        raise ValueError(message)
    return name


def packaged_resource(relative: str | PurePosixPath = "", *, package: Path | None = None) -> Path:
    """Locate shipped inputs within the loaded or explicitly selected package.

    Missing inputs remain missing; callers own their required-input diagnostics.
    The explicit anchor is for observing another installed package, not authority.
    """
    name = _relative_name(relative)
    package_root = (package if package is not None else Path(str(files("ethos")))).resolve()
    root = (package_root / WHEEL_RESOURCE_ROOT.name).resolve()
    path = (root / name).resolve()
    if not root.is_relative_to(package_root) or not path.is_relative_to(root):
        message = "product_resource_path_invalid"
        raise ValueError(message)
    return path


def require_packaged_resource(relative: str | PurePosixPath) -> Path:
    """Verify shipped bytes against the loaded distribution's original native RECORD."""
    name = _relative_name(relative)
    package = Path(str(files("ethos"))).resolve()
    path = package / WHEEL_RESOURCE_ROOT.name / name
    message = f"product_resource_integrity_invalid:{name}"
    try:
        for component in (path, *path.parents):
            if component == package:
                break
            if component.is_symlink():
                raise ValueError(message)
        metadata = distribution("ethos")
        entries = [
            entry
            for entry in metadata.files or ()
            if str(entry) == (WHEEL_RESOURCE_ROOT / name).as_posix()
        ]
        if len(entries) != 1:
            raise ValueError(message)
        entry = entries[0]
        if (
            Path(str(metadata.locate_file(entry))).absolute() != path
            or entry.hash is None
            or entry.hash.mode != "sha256"
            or not path.is_file()
        ):
            raise ValueError(message)
        with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW), "rb") as stream:
            observed = os.fstat(stream.fileno())
            digest = base64.urlsafe_b64encode(hashlib.file_digest(stream, "sha256").digest())
            if (
                not stat.S_ISREG(observed.st_mode)
                or observed.st_size != entry.size
                or digest.rstrip(b"=").decode("ascii") != entry.hash.value
            ):
                raise ValueError(message)
    except (OSError, PackageNotFoundError) as error:
        raise ValueError(message) from error
    return path


def canonical_resource(relative: str | PurePosixPath = "") -> Path:
    """Read source-owned input beside the loaded source package, else shipped input.

    A source runner never falls back to an installed or caller-owned substitute.
    Source-relative names are unchanged by the native wheel projection.
    """
    name = _relative_name(relative)
    package = Path(str(files("ethos"))).resolve()
    source = package.parent.parent
    if package == source / "src/ethos":
        path = (source / name).resolve()
        if not path.is_relative_to(source):
            message = "product_resource_path_invalid"
            raise ValueError(message)
        return path
    return packaged_resource(name, package=package)


def shipped_resource(relative: str | PurePosixPath) -> Path:
    """Select a mandatory shipped input: the source's own, else verified packaged bytes."""
    path = canonical_resource(relative)
    return require_packaged_resource(relative) if path == packaged_resource(relative) else path
