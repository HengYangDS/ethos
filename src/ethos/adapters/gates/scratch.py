"""The scratch directory that the declared commands of one run of gates share.

A command names it with `{scratch}` in an argument. The first command that does makes one
directory under the temporary root for its runner, marked with its owner once the run holds a
host ticket, and every later command of that runner receives the same one. The directory ends
with the runner, or with the process at the latest. A command that does not name it is launched
as it is declared, and nothing is made.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from tempfile import TemporaryDirectory
from tempfile import mkdtemp
from threading import Lock
from weakref import WeakKeyDictionary
from weakref import finalize

from ethos.adapters.gates.host_work import mark_ticket_scratch
from ethos.adapters.gates.host_work import work_owner
from ethos.adapters.repo.runtime.filesystem import remove_owned_path

ScratchRoot = Callable[[], Path]
PLACEHOLDER = "{scratch}"
_ROOTS: WeakKeyDictionary[object, Path] = WeakKeyDictionary()
_LOCK = Lock()


def attempt_root(attempt: object) -> Path:
    """Return the scratch root of one attempt, made and marked when it is first asked for."""
    with _LOCK:
        root = _ROOTS.get(attempt)
        if root is None:
            root = Path(mkdtemp(prefix="ethos-proof-scratch-"))
            finalize(attempt, remove_owned_path, root)
            (root / "commands").mkdir()
            # Cached last: a make that fails part way is retried, not served half made.
            _ROOTS[attempt] = root
        if not work_owner(root):
            # A scratch first named before the run held its ticket is marked once it does.
            mark_ticket_scratch(root, operation="proof.scratch")
    return root


def root_of(attempt_root: Callable[[], Path] | None) -> Path | None:
    """Return the attempt's root only when a maker is about to open its directory."""
    return attempt_root() if attempt_root is not None else None


def temporary(attempt_root: Callable[[], Path] | None, prefix: str) -> TemporaryDirectory[str]:
    """Open a maker's own directory under the attempt's root, when the maker runs."""
    return TemporaryDirectory(prefix=prefix, dir=root_of(attempt_root))


def bind_scratch(attempt: object, command: tuple[str, ...]) -> tuple[tuple[str, ...], str]:
    """Return a command with the attempt's scratch in the placeholder's place, and that scratch.

    A command without the placeholder comes back as it is, with no scratch.
    """
    if not any(PLACEHOLDER in part for part in command):
        return command, ""
    directory = str(attempt_root(attempt) / "commands")
    return with_scratch(command, directory), directory


def with_scratch(command: tuple[str, ...], directory: str) -> tuple[str, ...]:
    """Return a command's words with a known scratch directory in the placeholder's place."""
    return tuple(part.replace(PLACEHOLDER, directory) for part in command)
