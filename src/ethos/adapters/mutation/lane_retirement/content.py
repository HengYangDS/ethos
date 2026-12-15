"""Observe the complete destructive preimage of one reviewed linked worktree."""

import hashlib
import os
import stat
from collections import Counter
from contextlib import ExitStack
from pathlib import Path
from pathlib import PurePosixPath
from typing import TYPE_CHECKING
from typing import cast

from ethos.adapters.repo.git import run_git
from ethos.contracts.artifacts.topology import artifact_origin
from ethos.contracts.artifacts.topology import load_generated_artifact_topology_declaration
from ethos.contracts.digest import text_sha256
from ethos.contracts.outcome import refuse

if TYPE_CHECKING:
    from collections.abc import Callable


def unreviewed_content(root: Path) -> dict[str, str]:
    """Observe nontracked footprints; lifecycle labels never authorize disposal."""
    observed = run_git(
        root, "ls-files", "--others", "--directory", "--no-empty-directory", "-z", check=False
    )
    if observed.returncode:
        refuse("retirement_content_observation_unavailable")
    if not observed.stdout:
        return {}
    declaration = load_generated_artifact_topology_declaration()
    return {
        path: artifact_origin(path.rstrip("/"), declaration)
        for path in observed.stdout.split("\0")
        if path
    }


def _identity(value: os.stat_result) -> list[str]:
    # Native coordinates are opaque identities, not bounded JSON arithmetic.
    return list(
        map(
            str,
            (
                value.st_dev,
                value.st_ino,
                value.st_mode,
                value.st_uid,
                value.st_size,
                value.st_mtime_ns,
                value.st_ctime_ns,
                value.st_nlink,
            ),
        )
    )


def _directory(
    path: Path, stack: ExitStack, expected: dict[Path, dict[str, object]] | None = None
) -> int:
    descriptor = os.open(path.anchor, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    stack.callback(os.close, descriptor)
    current = Path(path.anchor)
    for part in path.parts[1:]:
        descriptor = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=descriptor)
        stack.callback(os.close, descriptor)
        current /= part
        if expected is not None and current in expected:
            _require_node(
                {"kind": "directory", "identity": _identity(os.fstat(descriptor))},
                expected[current],
            )
    return descriptor


def _entry(name: str, directory: int, *, digest: bool = True) -> dict[str, object]:
    before = os.stat(name, dir_fd=directory, follow_symlinks=False)
    if before.st_uid != os.getuid():
        refuse("retirement_content_owner_mismatch")
    if before.st_dev != os.fstat(directory).st_dev:
        refuse("retirement_content_filesystem_mismatch")
    record: dict[str, object] = {"identity": _identity(before)}
    if stat.S_ISDIR(before.st_mode):
        record["kind"] = "directory"
    elif stat.S_ISLNK(before.st_mode):
        record.update(kind="symlink", target=os.readlink(name, dir_fd=directory))
    elif stat.S_ISREG(before.st_mode):
        record["kind"] = "file"
        if digest:
            descriptor = os.open(
                name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory
            )
            with os.fdopen(descriptor, "rb") as stream:
                if _identity(os.fstat(stream.fileno())) != _identity(before):
                    refuse("retirement_content_drift")
                digest_value = hashlib.file_digest(stream, "sha256").hexdigest()
                if _identity(os.fstat(stream.fileno())) != _identity(before):
                    refuse("retirement_content_drift")
            record["sha256"] = digest_value
    else:
        refuse("retirement_content_unsafe")
    if _identity(os.stat(name, dir_fd=directory, follow_symlinks=False)) != _identity(before):
        refuse("retirement_content_drift")
    return record


def _ignored_directories(root: Path) -> frozenset[str] | None:
    """Return the directories one ignored view covers; None when this root's own view is unreadable.

    A `.git` beneath an ignored path is deleted with its directory as one ignored unit and never
    enters history. When Git cannot answer for this root — its own `.git` is missing, or an
    interrupted retirement already removed it — the answer is None, and the walk keeps the refusal
    every `.git` below the root used to meet.
    """
    top = run_git(root, "rev-parse", "--show-toplevel", check=False)
    observed = run_git(
        root,
        "ls-files",
        "--others",
        "--ignored",
        "--exclude-standard",
        "--directory",
        "-z",
        check=False,
    )
    if top.returncode or observed.returncode:
        return None
    try:
        discovered = Path(top.stdout.strip()).resolve()
    except OSError:
        return None
    if discovered != root.resolve():
        return None
    return frozenset(path.rstrip("/") for path in observed.stdout.split("\0") if path)


def _under_ignored_directory(parent: str, ignored: frozenset[str]) -> bool:
    """Whether one directory's nearest ignored ancestor carries it."""
    path = PurePosixPath(parent)
    while path.as_posix() != ".":
        if path.as_posix() in ignored:
            return True
        path = path.parent
    return False


def _this_repository_gitfile(root: Path, gitfile: Path) -> bool:
    """Whether one nested `.git` file names a worktree of this same repository.

    A linked worktree keeps its administration under this repository's common Git directory, so
    retiring the directory that holds it would delete a live checkout and leave its branch in
    place. A foreign gitfile — a nested clone or a separate-git-dir checkout of another
    repository — is deleted with its ignored directory like any other ignored unit.
    """
    try:
        text = gitfile.read_text(encoding="utf-8", errors="replace").strip()
    except OSError:
        return True
    if not text.startswith("gitdir:"):
        return True
    common = run_git(root, "rev-parse", "--git-common-dir", check=False)
    if common.returncode:
        return True
    base = Path(common.stdout.strip())
    base = (base if base.is_absolute() else root / base).resolve()
    return (gitfile.parent / text.removeprefix("gitdir:").strip()).resolve().is_relative_to(base)


def _refuse_nested_repository(
    root: Path, parent: str, name: str, record: dict[str, object], ignored: frozenset[str] | None
) -> None:
    """Refuse a `.git` whose deletion would take an unnoticed repository with it.

    The root's own `.git` is a directory, and every nested one refuses unless it sits below an
    ignored directory and, when it is a file, names another repository's worktree.
    """
    if parent == ".":
        if record["kind"] != "file":
            refuse("retirement_nested_repository")
        return
    below_ignored = ignored is not None and _under_ignored_directory(parent, ignored)
    foreign = record["kind"] == "file" and _this_repository_gitfile(root, root / parent / name)
    if not below_ignored or foreign:
        refuse("retirement_nested_repository")


def _snapshot(root: Path) -> dict[str, object]:
    with ExitStack() as stack:
        root_parent = _directory(root.parent, stack)
        root_record = _entry(root.name, root_parent)
        root_fd = _directory(root, stack)
        if _identity(os.fstat(root_fd)) != root_record["identity"]:
            refuse("retirement_content_drift")
        entries: dict[str, dict[str, object]] = {}
        ignored = _ignored_directories(root)
        for parent, directories, files, descriptor in os.fwalk(
            ".", dir_fd=root_fd, follow_symlinks=False, onerror=_walk_error
        ):
            expected = root_record if parent == "." else entries[Path(parent).as_posix()]
            if _identity(os.fstat(descriptor)) != expected["identity"]:
                refuse("retirement_content_drift")
            for name in sorted((*directories, *files)):
                record = _entry(name, descriptor)
                if name == ".git":
                    # `parent` is relative to the walked root, not to the process working
                    # directory, so the gitfile is anchored at `root`.
                    _refuse_nested_repository(root, parent, name, record, ignored)
                entries[(Path(parent) / name).as_posix()] = record
        if _entry(root.name, root_parent) != root_record:
            refuse("retirement_content_drift")
    return {"root": root_record, "entries": entries}


def _walk_error(error: OSError) -> None:
    raise error


def _require_node(current: object, expected: object, removed_links: int = 0) -> None:
    current, expected = cast("dict[str, object]", current), cast("dict[str, object]", expected)
    observed = cast("list[str]", current.get("identity", []))
    original = cast("list[str]", expected.get("identity", []))
    if current.get("kind") == expected.get("kind") == "directory":
        if (
            observed[:2] == original[:2]
            and observed[3] == original[3]
            and int(observed[2]) in {int(original[2]), int(original[2]) | stat.S_IRWXU}
        ):
            return
    elif current == expected or (
        removed_links > 0
        and current == {**expected, "identity": observed}
        and observed[:6] == original[:6]
        and int(observed[6]) >= int(original[6])
        and int(observed[7]) == int(original[7]) - removed_links
    ):
        return
    refuse("retirement_content_drift")


def _staged_rows(index: Path) -> str:
    """Return the entries one index file stages, read without its worktree.

    The index lives in the worktree's administrative directory, so reading from that directory
    reaches it even after the worktree itself is gone, as receipt recovery needs. A read that
    fails is the index no longer staging what it staged before.
    """
    observed = run_git(index.parent, "ls-files", "--stage", "-z", observation=True, check=False)
    if observed.returncode:
        refuse("retirement_content_drift")
    return observed.stdout


def _index_record(index: Path) -> None:
    """Require the reviewed index to be this user's regular file on its directory's filesystem."""
    with ExitStack() as stack:
        record = _entry(index.name, _directory(index.parent, stack), digest=False)
    if record["kind"] != "file":
        refuse("retirement_index_unsafe")


def _index_guard(expected: dict[str, object]) -> Callable[[], None]:
    """Return the check that a receipt's index still stages what the receipt bound.

    A receipt written before staged binding names the index file's stat identity and byte digest
    and is compared exactly. A receipt written now names only the staged listing: the file's own
    identity, size and times change whenever Git refreshes its stat cache, so the entries decide.
    Between removals the file is re-admitted with one `lstat`, and its entries are read again only
    when the file itself moved.
    """
    index = Path(str(expected["index_path"]))
    node = cast("dict[str, object]", expected["index"])
    if "staged_sha256" not in node:
        original = node

        def require_exact() -> None:
            with ExitStack() as stack:
                if _entry(index.name, _directory(index.parent, stack)) != original:
                    refuse("retirement_content_drift")

        return require_exact
    staged = str(node["staged_sha256"])
    observed: list[str] = []
    _index_record(index)

    def observe() -> list[str]:
        try:
            info = os.lstat(index)
        except OSError as error:
            refuse("retirement_content_drift", cause=error)
        if not stat.S_ISREG(info.st_mode):
            refuse("retirement_index_unsafe")
        if info.st_uid != os.getuid():
            refuse("retirement_content_owner_mismatch")
        return [str(info.st_dev), str(info.st_ino), str(info.st_size), str(info.st_mtime_ns)]

    def require_staged() -> None:
        current = observe()
        if current == observed:
            return
        if text_sha256(_staged_rows(index)) != staged:
            refuse("retirement_content_drift")
        observed[:] = current

    observed[:] = observe()
    if text_sha256(_staged_rows(index)) != staged:
        refuse("retirement_content_drift")
    return require_staged


def _live_identity(path: Path) -> tuple[int, int]:
    """Return the identity a process would hold open, refusing when the path no longer exists."""
    try:
        info = os.lstat(path)
    except OSError as error:
        refuse("retirement_content_drift", cause=error)
    return (info.st_dev, info.st_ino)


def verify_reviewed_content(
    root: Path,
    expected: dict[str, object],
    *,
    open_identities: frozenset[tuple[int, int]] = frozenset(),
) -> Counter[tuple[str, ...]]:
    """Verify survivors and the index's staged entries; count only absent reviewed inode aliases."""
    require_index = _index_guard(expected)
    require_index()
    index = Path(str(expected["index_path"]))
    index_identity = _live_identity(index)
    removed: Counter[tuple[str, ...]] = Counter()
    nodes: list[dict[str, object]] = []
    if os.path.lexists(root):
        current = _snapshot(root)
        _require_node(current["root"], expected["root"])
        entries = cast("dict[str, dict[str, object]]", expected["entries"])
        survivors = cast("dict[str, dict[str, object]]", current["entries"])
        # An empty directory holds no content, so a process holding it open loses nothing.
        parents = {PurePosixPath(name).parent.as_posix() for name in survivors}
        nodes.append(cast("dict[str, object]", current["root"]))
        nodes.extend(
            node
            for name, node in survivors.items()
            if node["kind"] != "directory" or name in parents
        )
        removed.update(
            tuple(cast("list[str]", node["identity"])[:2])
            for name, node in entries.items()
            if name not in survivors and node["kind"] != "directory"
        )
        for name, node in survivors.items():
            _require_node(
                node,
                entries.get(name, {}),
                removed[tuple(cast("list[str]", node["identity"])[:2])],
            )
        require_index()
    if index_identity in open_identities or any(
        tuple(map(int, cast("list[str]", node["identity"])[:2])) in open_identities
        for node in nodes
    ):
        refuse("retirement_content_in_use")
    return removed


def remove_reviewed_content(root: Path, expected: dict[str, object]) -> None:
    """Unlink only reviewed survivors, retaining Git recovery data until the end."""
    removed = verify_reviewed_content(root, expected)
    require_index = _index_guard(expected)
    entries = cast("dict[str, dict[str, object]]", expected["entries"])
    nodes = {root / name: node for name, node in entries.items()}
    nodes[root] = cast("dict[str, object]", expected["root"])
    for path in sorted(nodes, key=lambda p: (p == root, p == root / ".git", -len(p.parts), str(p))):
        require_index()
        with ExitStack() as stack:
            try:
                parent = _directory(path.parent, stack, nodes)
                current = _entry(path.name, parent)
            except FileNotFoundError:
                continue
            identity = tuple(cast("list[str]", current["identity"])[:2])
            _require_node(current, nodes[path], removed[identity])
            parent_stat = os.fstat(parent)
            if parent_stat.st_uid != os.getuid():
                refuse("retirement_content_owner_mismatch")
            if path != root and parent_stat.st_mode & stat.S_IRWXU != stat.S_IRWXU:
                os.fchmod(parent, parent_stat.st_mode | stat.S_IRWXU)
            if current["kind"] == "directory":
                os.rmdir(path.name, dir_fd=parent)
            else:
                os.unlink(path.name, dir_fd=parent)
                removed[identity] += 1
    require_index()


def reviewed_content(root: Path) -> dict[str, object]:
    """Bind all literal nodes and the index's staged entries; ignored files receive no exemption."""
    if not all(hasattr(os, name) for name in ("fwalk", "O_NOFOLLOW", "O_DIRECTORY")):
        refuse("retirement_content_observation_unavailable")
    if root.is_symlink() or not root.is_dir():
        refuse("retirement_content_unsafe")
    index = Path(
        run_git(
            root, "rev-parse", "--path-format=absolute", "--git-path", "index", observation=True
        ).stdout.strip()
    )
    if index.is_symlink() or not index.is_file():
        refuse("retirement_index_unsafe")
    _index_record(index)
    rows = _staged_rows(index)
    if any(
        row.partition("\t")[0].rsplit(" ", 1)[-1] != "0" or row.startswith("160000 ")
        for row in rows.split("\0")
        if row
    ):
        refuse("retirement_index_unmerged_or_submodule")
    first = _snapshot(root)
    if cast("dict[str, dict[str, object]]", first["entries"]).get(".git", {}).get("kind") != "file":
        refuse("retirement_content_unsafe")
    if first != _snapshot(root) or rows != _staged_rows(index):
        refuse("retirement_content_drift")
    return {
        "root": first["root"],
        "index_path": index.as_posix(),
        "index": {"kind": "file", "staged_sha256": text_sha256(rows)},
        "entries": first["entries"],
    }
