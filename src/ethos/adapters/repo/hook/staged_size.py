"""The per-file code ceiling that `pre-commit` admits on staged index blobs.

The measure and the resolved ceiling are the paradigm report's, so a commit is refused for the
bytes that readiness would refuse later.
"""

import subprocess
from typing import TYPE_CHECKING

from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.git_attributes import received_paths
from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.paradigm.parameters import parameter
from ethos.repository.paradigm.parameters import seconds
from ethos.repository.paradigm.size import effective_lines

if TYPE_CHECKING:
    from collections.abc import Mapping
    from collections.abc import Sequence
    from pathlib import Path

# A symlink or gitlink entry holds no source of its own.
_REGULAR_FILE_MODES = frozenset({b"100644", b"100755"})
# The index read is the hook's own step: a Git that cannot answer it is refused as itself, not
# as the admission's prose or as a defect traceback.
_INDEX_UNREADABLE = "pre_commit_index_unreadable"


def check_staged_sizes(root: Path, *, index_env: Mapping[str, str] | None = None) -> None:
    """Refuse a staged authored file whose index blob exceeds the per-file code ceiling."""
    paradigm = load_repository_paradigm()
    entries = dict(staged_regular_entries(root, index_env))
    languages = {
        path: language for path in entries if (language := paradigm.language_of(path)) is not None
    }
    ceiling = parameter("size", "code_effective_lines")
    authored = sorted(set(languages) - received_paths(root, tuple(languages)))
    blobs = index_blob_contents(root, [entries[path] for path in authored], index_env)
    for path, blob in zip(authored, blobs, strict=True):
        message = f"pre_commit_code_size_unmeasurable:{path}"
        if blob is None:
            raise RuntimeError(message)
        try:
            lines = effective_lines(languages[path], blob.decode("utf-8"))
        except (UnicodeError, SyntaxError, ValueError) as error:
            raise RuntimeError(message) from error
        if lines > ceiling:
            message = f"pre_commit_code_size_exceeded:{path}:{lines}>{ceiling}"
            raise RuntimeError(message)


def staged_regular_entries(
    root: Path, index_env: Mapping[str, str] | None
) -> tuple[tuple[str, str], ...]:
    """Return each regular file the index stages, with the blob its index entry holds."""
    try:
        completed = run_git(
            root,
            "diff",
            "--cached",
            "--raw",
            "--no-abbrev",
            "--no-renames",
            "--diff-filter=ACMRT",
            "-z",
            text=False,
            timeout=seconds("git"),
            env=index_env,
        )
    except (OSError, subprocess.SubprocessError) as error:
        raise RuntimeError(_INDEX_UNREADABLE) from error
    # Each record is `:<old mode> <new mode> <old id> <new id> <status>` and then its path.
    fields = completed.stdout.split(b"\0")[:-1]
    return tuple(
        (
            path.decode("utf-8", errors="surrogateescape"),
            record.split()[3].decode("ascii"),
        )
        for record, path in zip(fields[::2], fields[1::2], strict=True)
        if record.split()[1] in _REGULAR_FILE_MODES
    )


def index_blob_contents(
    root: Path, blobs: Sequence[str], index_env: Mapping[str, str] | None
) -> tuple[bytes | None, ...]:
    """Read every named index blob in one `git cat-file --batch` run; None where unreadable."""
    # shortcut: holds every judged blob at once (about twice their total); stream the batch if a
    # governed repository stages hundreds of MB of text in one commit.
    if not blobs:
        return ()
    try:
        completed = run_git(
            root,
            "cat-file",
            "--batch",
            text=False,
            stdin="".join(f"{blob}\n" for blob in blobs).encode("ascii"),
            timeout=seconds("git"),
            env=index_env,
        )
    except (OSError, subprocess.SubprocessError) as error:
        raise RuntimeError(_INDEX_UNREADABLE) from error
    return _framed_blobs(completed.stdout, blobs)


def _framed_blobs(payload: bytes, blobs: Sequence[str]) -> tuple[bytes | None, ...]:
    """Frame one batch reply: every type carries its bytes, so each payload is skipped by size.

    A reply that is not the requested blob, or one the stream cannot frame any further, reads as
    None for that path and the paths after it, which the checks name as unmeasurable.
    """
    contents: list[bytes | None] = []
    offset = 0
    try:
        for blob in blobs:
            end = payload.index(b"\n", offset)
            header = payload[offset:end].split()
            offset = end + 1
            if len(header) != 3:
                # A `missing` or `ambiguous` reply carries no payload, and frames nothing after.
                break
            object_id, kind, raw_size = header
            size = int(raw_size)
            body = payload[offset : offset + size]
            framed = len(body) == size and payload[offset + size : offset + size + 1] == b"\n"
            offset += size + 1
            if not framed:
                break
            if kind == b"blob" and object_id == blob.encode("ascii"):
                contents.append(body)
            else:
                contents.append(None)
    except ValueError:
        pass
    return tuple(contents + [None] * (len(blobs) - len(contents)))
