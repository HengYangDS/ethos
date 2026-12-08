"""Read bounded regular content through one stable no-follow descriptor chain."""

import os
import stat
from collections import defaultdict
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from ethos.adapters.repo.git import GitExecutionError
from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.git_object import read_objects
from ethos.repository.paradigm.parameters import seconds
from ethos.repository.registry.docs.registry import DocumentOrigins
from ethos.repository.registry.docs.registry import docs_root
from ethos.repository.registry.docs.registry import retained_document_origins

if TYPE_CHECKING:
    from collections.abc import Generator
    from pathlib import Path

    from ethos.repository.registry.docs.registry import RetainedDocument


@dataclass(frozen=True, slots=True)
class _ReadSnapshot:
    root: Path
    directories: tuple[int, ...]
    components: tuple[str, ...]
    before: os.stat_result
    after: os.stat_result
    content_length: int


def read_regular_bytes(
    root: Path,
    relative: str,
    *,
    unsafe_gap: str,
    unstable_gap: str,
    size_gap: str,
    max_bytes: int = 64 * 1024 * 1024,
    executable: bool | None = None,
) -> bytes:
    """Observe one stable regular input, refusing unsupported native guarantees.

    The caller cap and first descriptor size are checked before allocation.
    Growth never expands that bound. This observes content
    and directory identity, not authorization or a persistent filesystem snapshot.
    Native aliases above the selected root resolve once; its canonical descriptor
    chain and repository-relative components are opened without following links.
    Given `executable`, the mode must grant no group or other write, carry no setuid,
    setgid or sticky bit, and carry an execute bit exactly when `executable` is true.
    """
    file_descriptor: int | None = None
    try:
        with _parent_descriptors(root, relative, unsafe_gap) as (
            canonical,
            components,
            directories,
        ):
            file_descriptor = os.open(
                components[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directories[-1]
            )
            before = os.fstat(file_descriptor)
            if not stat.S_ISREG(before.st_mode) or (
                executable is not None and not _mode_admits(before.st_mode, executable=executable)
            ):
                raise ValueError(unsafe_gap)
            limit = min(before.st_size, max_bytes)
            if before.st_size > max_bytes:
                raise ValueError(size_gap)
            with os.fdopen(file_descriptor, "rb", closefd=True) as source:
                file_descriptor = None
                content = source.read(limit + 1)
                after = os.fstat(source.fileno())
            if len(content) > limit:
                raise ValueError(size_gap)
            _validate_snapshot(
                _ReadSnapshot(root, tuple(directories), components, before, after, len(content)),
                unstable_gap,
                canonical,
            )
    except (OSError, NotImplementedError) as error:
        raise ValueError(unsafe_gap) from error
    else:
        return content
    finally:
        if file_descriptor is not None:
            os.close(file_descriptor)


def _mode_admits(mode: int, *, executable: bool) -> bool:
    """No group or other write, no special bit, and execute bits exactly when Git records them."""
    return not stat.S_IMODE(mode) & 0o7022 and bool(mode & 0o111) is executable


def read_link_target(root: Path, relative: str, *, unsafe_gap: str, unstable_gap: str) -> str:
    """Read a stable alias through the same no-follow parent chain as regular input."""
    try:
        with _parent_descriptors(root, relative, unsafe_gap) as (
            canonical,
            components,
            directories,
        ):
            before = os.stat(components[-1], dir_fd=directories[-1], follow_symlinks=False)
            if not stat.S_ISLNK(before.st_mode):
                raise ValueError(unsafe_gap)
            target = os.readlink(components[-1], dir_fd=directories[-1])
            after = os.stat(components[-1], dir_fd=directories[-1], follow_symlinks=False)
            _validate_snapshot(
                _ReadSnapshot(
                    root, tuple(directories), components, before, after, len(os.fsencode(target))
                ),
                unstable_gap,
                canonical,
            )
            return target
    except (OSError, NotImplementedError) as error:
        raise ValueError(unsafe_gap) from error


@contextmanager
def _parent_descriptors(
    root: Path, relative: str, gap: str
) -> Generator[tuple[Path, tuple[str, ...], list[int]]]:
    path = PurePosixPath(relative)
    nofollow, directory = os.O_NOFOLLOW, os.O_DIRECTORY
    if _member_path_invalid(root, relative):
        raise ValueError(gap)
    directories: list[int] = []
    try:
        canonical = root.resolve(strict=True)
        components = (*canonical.parts[1:], *path.parts)
        directories.append(os.open(canonical.anchor, os.O_RDONLY | directory | nofollow))
        for component in components[:-1]:
            directories.append(
                os.open(component, os.O_RDONLY | directory | nofollow, dir_fd=directories[-1])
            )
        yield canonical, components, directories
    finally:
        for descriptor in reversed(directories):
            os.close(descriptor)


def _member_path_invalid(root: Path, relative: str) -> bool:
    """Accept only a relative member below a root that is not itself an alias."""
    path = PurePosixPath(relative)
    return (
        path.is_absolute()
        or not path.parts
        or ".." in path.parts
        or "\0" in relative
        or root.is_symlink()
    )


def _validate_snapshot(snapshot: _ReadSnapshot, gap: str, canonical: Path) -> None:
    before, after = snapshot.before, snapshot.after
    if (
        _identity(before) != _identity(after)
        or before.st_mode != after.st_mode
        or snapshot.content_length != after.st_size
    ):
        raise ValueError(gap)
    try:
        for parent, component, child in zip(
            snapshot.directories, snapshot.components, snapshot.directories[1:], strict=False
        ):
            current = os.stat(component, dir_fd=parent, follow_symlinks=False)
            if (
                not stat.S_ISDIR(current.st_mode)
                or _identity(current)[:2] != _identity(os.fstat(child))[:2]
            ):
                raise ValueError(gap)
        current = os.stat(
            snapshot.components[-1], dir_fd=snapshot.directories[-1], follow_symlinks=False
        )
        root_current = snapshot.root.stat(follow_symlinks=False)
        root_descriptor = snapshot.directories[len(canonical.parts) - 1]
        if (
            stat.S_IFMT(current.st_mode) != stat.S_IFMT(after.st_mode)
            or _identity(current) != _identity(after)
            or not stat.S_ISDIR(root_current.st_mode)
            or _identity(root_current)[:2] != _identity(os.fstat(root_descriptor))[:2]
        ):
            raise ValueError(gap)
    except (OSError, NotImplementedError) as error:
        raise ValueError(gap) from error


def _identity(value: os.stat_result) -> tuple[int, int, int, int, int]:
    return value.st_dev, value.st_ino, value.st_size, value.st_mtime_ns, value.st_ctime_ns


def observed_document_origins(root: Path) -> DocumentOrigins:
    """Return native original verification or bounded refusal as composition data."""
    try:
        return DocumentOrigins(_verified_document_origins(root))
    except GitExecutionError:
        raise
    except ValueError as error:
        return DocumentOrigins({}, (str(error),))


def _verified_document_origins(root: Path) -> dict[str, RetainedDocument]:
    """Verify declared immutable originals through native Git and safe live reads."""
    origins = retained_document_origins(root)
    if not origins:
        return {}
    declaration = (docs_root(root) / "_meta/taxonomy.toml").relative_to(root).as_posix()
    gap = f"docs_metadata_invalid:{declaration}:retained_origin"
    revisions: dict[str, list[str]] = defaultdict(list)
    for path, entry in origins.items():
        revisions[entry.origin.partition(":")[0]].append(path)
    read_objects(root, tuple(revisions), kind="commit", gap=gap)
    members = _retained_tree_members(root, revisions, gap)
    originals = read_objects(root, tuple(oid for _path, _mode, oid in members), gap=gap)
    for (path, mode, _oid), original in zip(members, originals, strict=True):
        actual = read_regular_bytes(
            root,
            path,
            unsafe_gap=gap,
            unstable_gap=gap,
            size_gap=gap,
            max_bytes=max(len(original), 1),
            executable=mode == "100755",
        )
        if actual != original:
            raise ValueError(gap)
    return origins


def _retained_tree_members(
    root: Path, revisions: dict[str, list[str]], gap: str
) -> list[tuple[str, str, str]]:
    """Observe exact regular blobs through the existing native Git adapter."""
    members = []
    for revision, paths in revisions.items():
        observed = run_git(
            root,
            "ls-tree",
            "-z",
            revision,
            "--",
            *paths,
            text=False,
            check=False,
            timeout=seconds("git"),
            observation=True,
        )
        records = {}
        if observed.returncode:
            raise ValueError(gap)
        for raw in observed.stdout.split(b"\0"):
            if raw:
                header, member = raw.split(b"\t", 1)
                records[member.decode()] = header.decode().split()
        if set(records) != set(paths):
            raise ValueError(gap)
        for path in paths:
            mode, kind, oid = records[path]
            if kind != "blob" or mode not in {"100644", "100755"}:
                raise ValueError(gap)
            members.append((path, mode, oid))
    return members
