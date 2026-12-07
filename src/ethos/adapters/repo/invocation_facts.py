"""Observe facts that cannot change within one application invocation only once.

An object named by its full object ID never changes, so within one invocation a repeated read
returns the first successful result instead of starting Git again. Declared repository reads
(HEAD, a verified ref, the current branch, worktree listing, attestation refs, source attributes,
the common dir) are shared the same way only until a command that may change the repository runs:
every undeclared Git command ends the sharing first. Working-tree and index reads are not
declared, because nothing ETHOS runs would end their sharing. Failures are
never reused, because an object that is missing now may arrive later in the same invocation,
except a peer's advertisement, read once per process even when it cannot be read, so one
push of many refs never waits on an unreachable peer more than once.
The build of the running product is likewise fixed once its code is executing.
"""

import hashlib
import os
import re
import subprocess
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from dataclasses import field
from threading import Lock
from typing import TYPE_CHECKING
from typing import Any
from typing import cast

if TYPE_CHECKING:
    from collections.abc import Callable
    from collections.abc import Generator
    from collections.abc import Mapping
    from pathlib import Path

IMMUTABLE_READ_BYTES = 64 << 20
_OBJECT = r"(?:[0-9a-f]{40}|[0-9a-f]{64})(?:\^\{(?:tree|commit|blob|tag)?\}|[~^][0-9]*)*"
_NAME = re.compile(_OBJECT + r"(?::.*)?", re.DOTALL)
_ENTRY = re.compile(_OBJECT + r":.*", re.DOTALL)
# Each plumbing read with the options whose output depends only on the named objects.
_OPTIONS = {
    "cat-file": frozenset({"-e", "-t", "-s", "-p"}),
    "ls-tree": frozenset({"-r", "-t", "-d", "-z", "--name-only", "--full-tree"}),
    "merge-base": frozenset({"--is-ancestor", "--all"}),
    "rev-parse": frozenset({"--verify", "--quiet", "-q"}),
    "show": frozenset(),
}


@dataclass
class _Invocation:
    lock: Lock = field(default_factory=Lock)
    reads: dict[tuple[object, ...], subprocess.CompletedProcess[Any]] = field(default_factory=dict)
    retained: int = 0
    facts: dict[tuple[object, ...], object] = field(default_factory=dict)
    generation: int = 0


_SCOPE: ContextVar[_Invocation | None] = ContextVar("invocation_facts", default=None)


@contextmanager
def invocation_scope() -> Generator[None]:
    """Keep invocation facts until the outermost scope of this invocation ends."""
    if _SCOPE.get() is not None:
        yield
        return
    token = _SCOPE.set(_Invocation())
    try:
        yield
    finally:
        _SCOPE.reset(token)


def invocation_fact[T](key: tuple[object, ...], observe: Callable[[], T]) -> T:
    """Observe one invocation constant once per invocation; outside one, always observe."""
    scope = _SCOPE.get()
    if scope is None:
        return observe()
    with scope.lock:
        if key in scope.facts:
            return cast("T", scope.facts[key])
    value = observe()
    with scope.lock:
        return cast("T", scope.facts.setdefault(key, value))


def reuse_key(
    root: Path,
    args: tuple[str, ...],
    *,
    text: bool,
    observation: bool,
    config: Mapping[str, str],
) -> tuple[object, ...] | None:
    """Name a reusable read, or None when its output can change within the invocation."""
    if _SCOPE.get() is None or not args or (allowed := _OPTIONS.get(args[0])) is None:
        return None
    operands = [argument for argument in args[1:] if argument not in allowed]
    pattern = _ENTRY if args[0] == "show" else _NAME
    if not operands or not all(pattern.fullmatch(operand) for operand in operands):
        return None
    return (str(root.resolve()), args, text, observation, tuple(sorted(config.items())))


def reused(key: tuple[object, ...] | None) -> subprocess.CompletedProcess[Any] | None:
    """Return a private copy of an earlier successful read."""
    scope = _SCOPE.get()
    if scope is None or key is None:
        return None
    with scope.lock:
        result = scope.reads.get(key)
    return None if result is None else _copy(result)


def retain(key: tuple[object, ...] | None, result: subprocess.CompletedProcess[Any]) -> None:
    """Keep a successful read for this invocation while it fits the retained-output budget."""
    scope = _SCOPE.get()
    if scope is None or key is None or result.returncode != 0:
        return
    size = len(result.stdout or "") + len(result.stderr or "")
    with scope.lock:
        if key not in scope.reads and scope.retained + size <= IMMUTABLE_READ_BYTES:
            scope.reads[key] = _copy(result)
            scope.retained += size


def sharing_enabled() -> bool:
    """Sharing is on unless the diagnostic switch turns it off."""
    return os.environ.get("ETHOS_GIT_SHARE_READS", "") != "0"


_EXACT_READ_SHAPES = {
    ("rev-parse", "HEAD"): "head",
    ("rev-parse", "--git-common-dir"): "common-dir",
    ("branch", "--show-current"): "branch",
    ("worktree", "list", "--porcelain", "-z"): "worktrees",
}


def declared_read_shape(args: tuple[str, ...]) -> str | None:
    """Name a repository read one invocation may share, or None for a command that may effect."""
    exact = _EXACT_READ_SHAPES.get(args)
    if exact is not None:
        return exact
    if args[0:2] == ("rev-parse", "--verify") and len(args) >= 3:
        return "ref"
    if args[0:1] == ("for-each-ref",):
        return "refs"
    if args[0:1] == ("check-attr",) and "--source" in args:
        return "attributes"
    return None


_PLAIN_READ_VERBS = frozenset(
    {
        "cat-file",
        "check-attr",
        "count-objects",
        "describe",
        "diff",
        "for-each-ref",
        "grep",
        "log",
        "ls-files",
        "ls-tree",
        "merge-base",
        "merge-tree",
        "name-rev",
        "rev-list",
        "rev-parse",
        "show",
        "show-ref",
        "status",
    }
)


def _reads_symbolic_ref(options: tuple[str, ...]) -> bool:
    """A query names exactly one ref and asks for nothing else; a target or a delete writes."""
    operands = [option for option in options if not option.startswith("-")]
    return len(operands) == 1 and not any(o in ("-m", "--delete", "-d") for o in options)


def read_kind(args: tuple[str, ...]) -> str | None:
    """Classify one command as an observation; anything unclassified may change the repository.

    A read that is not shareable still is an observation: asking it must not end the sharing of
    unrelated declared reads. A command the classifier does not list is treated as an effect, so
    a verb that is missing here costs one sharing opportunity and never a stale answer.
    """
    shape = declared_read_shape(args)
    if shape is not None or not args or args[0].startswith("-"):
        return shape
    verb = args[0]
    options = args[1:]
    plain = bool(
        verb in _PLAIN_READ_VERBS
        or (verb == "worktree" and options[:1] == ("list",))
        or (verb == "branch" and (not options or options[0] in ("--list", "-l")))
        or (verb == "config" and options[:1] and options[0].startswith(("--get", "--list")))
        or (verb == "symbolic-ref" and _reads_symbolic_ref(options))
        or (verb == "tag" and options[:1] and options[0] in ("--list", "-l"))
        or (verb == "remote" and not options)
        or (verb == "notes" and options[:1] and options[0] in ("list", "show"))
        or (verb == "hash-object" and "-w" not in options)
    )
    return "read" if plain else None


def bump_generation() -> None:
    """End every shared mutable read before a command that may change the repository runs."""
    scope = _SCOPE.get()
    if scope is None:
        return
    with scope.lock:
        scope.generation += 1


def sharing_key(
    root: Path,
    args: tuple[str, ...],
    *,
    text: bool,
    observation: bool,
    config: Mapping[str, str],
    stdin: bytes | None,
    env: Mapping[str, str] | None,
    spool_stdout: bool,
) -> tuple[object, ...] | None:
    """Name the key this query shares under, or None; a command that may effect ends the sharing.

    A command's own environment or a spooled output only rules out sharing its result; an effect
    still ends the sharing, because the transaction that updates a ref carries its own environment.
    """
    key = None
    if env is None and not spool_stdout:
        if stdin is None:
            key = reuse_key(root, args, text=text, observation=observation, config=config)
        if key is None:
            key = mutable_read_key(
                root, args, text=text, observation=observation, config=config, stdin=stdin
            )
    if key is None and read_kind(args) is None:
        bump_generation()
    return key


def mutable_read_key(
    root: Path,
    args: tuple[str, ...],
    *,
    text: bool,
    observation: bool,
    config: Mapping[str, str],
    stdin: bytes | None,
) -> tuple[object, ...] | None:
    """Name a declared repository read bound to the current generation, or None."""
    scope = _SCOPE.get()
    if scope is None or not sharing_enabled() or declared_read_shape(args) is None:
        return None
    with scope.lock:
        generation = scope.generation
    digest = hashlib.sha256(stdin).hexdigest() if stdin is not None else ""
    return (
        "mutable",
        generation,
        str(root.resolve()),
        args,
        text,
        observation,
        tuple(sorted(config.items())),
        digest,
    )


def _copy(result: subprocess.CompletedProcess[Any]) -> subprocess.CompletedProcess[Any]:
    return subprocess.CompletedProcess(result.args, result.returncode, result.stdout, result.stderr)
