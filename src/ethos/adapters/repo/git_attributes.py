"""Native Git attribute and text observations of a repository's paths."""

import itertools
import os
import subprocess
from pathlib import Path
from pathlib import PurePosixPath
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ethos.adapters.repo.git import current_tracked_head
from ethos.adapters.repo.git import git_files
from ethos.adapters.repo.git import repository_root
from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.worktree_postimage import observe_worktree_postimage

if TYPE_CHECKING:
    from collections.abc import Mapping

_RECEIVED_ATTRIBUTES = (b"linguist-vendored", b"linguist-generated")
_ATTRIBUTE_FILES = (":(glob)**/.gitattributes",)
_SHA256_HEX = 64
_CHECKOUT_ATTRIBUTES = (b"text", b"eol")
_BINARY_WORKTREE = b"w/-text"


def received_paths(root: Path, paths: tuple[str, ...]) -> frozenset[str]:
    """Return the paths whose native Git attributes mark them vendored or generated.

    Their names are received from upstream or a generator, not authored here. An
    unavailable or malformed observation receives nothing, so every name stays judged.
    """
    return _marked(_native_attributes(root, paths, _RECEIVED_ATTRIBUTES))


def worktree_received_paths(root: Path, paths: tuple[str, ...]) -> frozenset[str]:
    """Return the paths that the worktree's bound `.gitattributes` files mark vendored or generated.

    The authored selection reads its marks here. Bound is what a proof's source binding sees:
    the head's tree with the worktree's `.gitattributes` files as Git would add them. Git
    resolves the marks against that tree, by exact case, through an empty Git directory of the
    reading's own. So the repository's `info/attributes`, a configured attributes file, a
    `.gitattributes` file that an exclude rule hides and the host's case rule mark nothing, and
    no attributes file is read from disk here. A name outside the tree's naming, absolute or
    carrying `..`, receives nothing; its own caller names it invalid. A name inside the tree but
    absent from it still takes the tree's glob rules (measured 2026-12-14: `tools/zzz-not-there.py`
    takes `ethos-role=tooling` from `tools/**`). Without a head there is no tree, and nothing is
    received. Git's refusal keeps its own error. Every other reader keeps `received_paths`; their
    use of local state is the subject of the draft Change `local-git-state-binding`.
    """
    inside = tuple(
        name
        for name in paths
        if not PurePosixPath(name).is_absolute() and ".." not in PurePosixPath(name).parts
    )
    head = current_tracked_head(root) if inside else ""
    if not head:
        return frozenset()
    with (
        observe_worktree_postimage(
            root, previous=head, include_paths=False, only=_ATTRIBUTE_FILES
        ) as bound,
        TemporaryDirectory(prefix="ethos-attributes-") as empty,
    ):
        hashing = f"--object-format={'sha256' if len(head) == _SHA256_HEX else 'sha1'}"
        run_git(root, "init", "--quiet", "--bare", "--template=", hashing, empty, observation=True)
        isolated = (
            "--git-dir",
            empty,
            "-c",
            f"core.attributesFile={os.devnull}",
            "-c",
            "core.ignoreCase=false",
        )
        objects = {key: value for key, value in bound.environment.items() if "OBJECT" in key}
        observed = _native_attributes(
            root, inside, _RECEIVED_ATTRIBUTES, *isolated, source=bound.tree, objects=objects
        )
        return _marked(observed)


def is_repository_top(root: Path) -> bool:
    """Return whether `root` is itself the Git worktree's top level.

    Below it the bound read is wrong in both directions. `git ls-files ':(glob)**/.gitattributes'`
    lists only the attribute files inside the subdirectory, so an uncommitted `.gitattributes`
    above it marks nothing; and the names the read gives `check-attr --source <tree>` resolve from
    the head's tree top, so a committed rule above can mark a different path than the caller names
    (measured 2026-12-14: `docs/page.md linguist-generated` at the top marks `docs/page.md` when
    the same name is read from `sub/`). The status report and the docs-registry gate both read
    marks under this one condition, so one rule serves both. Any non-zero `rev-parse
    --show-toplevel` exit is that answer `False`: a plain directory, a bare repository, and Git's
    other refusals (dubious ownership, a corrupt repository) alike. The cost is marks not read, so
    the length ceiling stays applied and the docs-registry gate reads pages from disk. Only a Git
    that answered is an answer: one that never started, or ran past its deadline, raises its own
    `GitExecutionError` (`git_executable_unavailable`, `git_process_signaled`,
    `git_process_spawn_failed`, `git_process_timed_out`) instead of answering `False`.
    """
    try:
        return repository_root(root) == root.resolve()
    except subprocess.CalledProcessError:
        return False


def bound_documents(root: Path) -> tuple[tuple[str, ...] | None, frozenset[str]]:
    """Return this worktree's tracked Markdown pages and their bound marks, asked as one read.

    A reader that needs both answers asks here instead of listing the pages itself and reading
    the marks beside that list. The page set is `None` when Git refuses the listing -- a plain
    directory, dubious ownership, a corrupt repository -- and that is the answer for "no tracked
    list", which sends the docs report to the files it reads on disk. Inside a worktree it is
    what native Git lists under `root`, at the top or below it. A listing that succeeds with no
    page reads as `()`, which is also the answer for a bare repository: Git names no worktree
    there, and `ls-files` lists nothing.

    The marks come from `bound_received_paths`, which reads them only at the top: below it the
    bound read is wrong in both directions, as `is_repository_top` states, so no mark exempts a
    page there. Only a Git that never started, ended by a signal or ran past its deadline raises:
    a Git that cannot answer is not read as one that answered "not the top", because then "not
    the top" and "could not tell" would give one answer. The mark read falls back as `_marks`
    says.
    """
    try:
        documents = tuple(git_files(root, "*.md", check=True))
    except subprocess.CalledProcessError:
        return None, frozenset()
    return documents, bound_received_paths(root, documents)


def bound_received_paths(root: Path, paths: tuple[str, ...]) -> frozenset[str]:
    """Return the worktree-bound marks of `paths`, or nothing below the top or when Git refuses.

    The marks are read only under the condition `is_repository_top` states, and the check lives
    here because this is where the list of names a mark can reach is judged: below the repository
    top no mark is returned, so no caller has to remember the condition and a mark earned at the
    top never exempts a page in a subdirectory. The condition is a question with two honest
    answers, so a Git that cannot answer keeps it raised, as `is_repository_top` documents: "not
    the top" and "could not tell" must not become one answer. A reader that also needs the page
    set asks `bound_documents` instead.
    """
    if not is_repository_top(root):
        return frozenset()
    return _marks(root, paths)


def _marks(root: Path, paths: tuple[str, ...]) -> frozenset[str]:
    """Read the worktree-bound marks of `paths` at a known top, falling back to none.

    Reading the marks is the observation that may fall back, because a failed read leaves every
    name judged, the result before the marks were read, so a report that gains the marks gains no
    new refusal (DR-0035): Git's refusal and a Git that never answered (`GitExecutionError`) arrive
    as `ValueError`, a process that failed as `SubprocessError`, and a filesystem failure as
    `OSError`, and those three bases are the effective set, so the clause names them rather than
    the subclasses they cover. The read is one composition — a staging tree and four Git calls — so
    the guard spans it: a failure anywhere inside leaves no mark. `worktree_received_paths` keeps
    Git's own error for the authored selection, which means to surface it.
    """
    try:
        return worktree_received_paths(root, paths)
    except OSError, ValueError, subprocess.SubprocessError:
        return frozenset()


def checkout_line_endings(root: Path, paths: tuple[str, ...]) -> dict[str, tuple[str, str]] | None:
    """Return each path's effective `text` and `eol` attributes as native Git resolves them.

    Later and nested patterns are included. None means Git did not report every path, so
    no checkout is concluded.
    """
    observed = _native_attributes(root, paths, _CHECKOUT_ATTRIBUTES)
    if observed is None or set(observed) != set(paths):
        return None
    return {
        path: (_text(values[b"text"]), _text(values[b"eol"])) for path, values in observed.items()
    }


def binary_content_paths(root: Path, paths: tuple[str, ...]) -> frozenset[str] | None:
    """Return the paths whose worktree content Git itself classifies as binary.

    Gates read worktree bytes, so the staged copy does not decide. `git ls-files --eol`
    reports this classification apart from the `text` and `eol` attributes, which govern
    line-ending conversion: content such as a NUL byte reads `-text`, while a valid document
    that an attribute marks `-text` keeps its own reading. Git's own refusal raises its
    `CalledProcessError` with both streams; None means a successful Git classified fewer paths.
    """
    if not paths:
        return frozenset()
    completed = run_git(
        root,
        "ls-files",
        "--eol",
        "-z",
        "--cached",
        "--others",
        "--exclude-standard",
        check=False,
        text=False,
        observation=True,
    )
    completed.check_returncode()
    classified: dict[str, bool] = {}
    for record in completed.stdout.split(b"\0")[:-1]:
        info, separator, path = record.partition(b"\t")
        if not separator:
            return None
        classified[_text(path)] = _BINARY_WORKTREE in info.split()
    if not set(paths) <= set(classified):
        return None
    return frozenset(path for path in paths if classified[path])


def _marked(observed: dict[str, dict[bytes, bytes]] | None) -> frozenset[str]:
    """Name the observed paths that either attribute marks; no observation marks none."""
    return frozenset(
        path
        for path, values in (observed or {}).items()
        if any(values[name] in {b"set", b"true"} for name in _RECEIVED_ATTRIBUTES)
    )


def _native_attributes(
    root: Path,
    paths: tuple[str, ...],
    names: tuple[bytes, ...],
    *options: str,
    source: str = "",
    objects: Mapping[str, str] | None = None,
) -> dict[str, dict[bytes, bytes]] | None:
    """Return each path's named attribute values, or None unless Git reports all of them.

    Options for Git itself precede the command. A read against a source tree finds its
    objects where `objects` says, and raises Git's own refusal.
    """
    if not paths:
        return {}
    command = (*options, "check-attr", *(("--source", source) if source else ()), "-z", "--stdin")
    stdin = b"".join(path.encode("utf-8", errors="surrogateescape") + b"\0" for path in paths)
    attributes = tuple(name.decode() for name in names)
    completed = (
        run_git(root, *command, *attributes, stdin=stdin, text=False, env=objects)
        if source
        else run_git(
            root, *command, *attributes, stdin=stdin, check=False, text=False, observation=True
        )
    )
    fields = completed.stdout.split(b"\0")
    if completed.returncode or fields.pop() != b"" or len(fields) != 3 * len(names) * len(paths):
        return None
    observed: dict[str, dict[bytes, bytes]] = {}
    for path_field, name_field, value_field in itertools.batched(fields, 3, strict=False):
        observed.setdefault(_text(path_field), {})[name_field] = value_field
    if any(set(values) != set(names) for values in observed.values()):
        return None
    return observed


def _text(value: bytes) -> str:
    return value.decode("utf-8", errors="surrogateescape")
