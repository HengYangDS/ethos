"""The per-file code ceiling that `pre-commit` admits on staged index blobs."""

import subprocess
from io import StringIO
from typing import TYPE_CHECKING

import pytest

import ethos.adapters.repo.hook.staged_size as staged_size
from ethos.adapters.repo.hook.protocol import execute_hook
from ethos.contracts.paradigm.declaration import load_repository_paradigm
from tests.support.paradigm import python_lines
from tests.support.runtime_scenarios import git_process

if TYPE_CHECKING:
    from pathlib import Path

_CEILING = load_repository_paradigm().parameter_defaults("size")["code_effective_lines"]
_LOWERED = "[paradigm.size]\ncode_effective_lines = 400\n"


def _javascript(count: int) -> str:
    return "".join(f"const value_{index} = {index};\n" for index in range(count))


@pytest.mark.parametrize(
    ("staged", "unstaged", "gap"),
    [
        ({"module.py": python_lines(_CEILING + 1)}, {}, f"module.py:{_CEILING + 1}>{_CEILING}"),
        ({"module.js": _javascript(_CEILING + 1)}, {}, f"module.js:{_CEILING + 1}>{_CEILING}"),
        ({"module.py": python_lines(_CEILING)}, {"module.py": python_lines(_CEILING + 1)}, ""),
        ({"module.py": python_lines(401)}, {".ethos/rules.toml": _LOWERED}, "module.py:401>400"),
        (
            {
                ".gitattributes": "module.py linguist-generated\n",
                "module.py": python_lines(_CEILING + 1),
            },
            {},
            "",
        ),
    ],
    ids=["over", "lexed", "worktree-only", "bound-ceiling", "received"],
)
def test_pre_commit_admits_the_code_ceiling_on_staged_blobs(
    repo: Path,
    capsys: pytest.CaptureFixture[str],
    staged: dict[str, str],
    unstaged: dict[str, str],
    gap: str,
) -> None:
    """The staged bytes decide, under the paradigm report's measure and resolved ceiling."""
    for name, text in staged.items():
        (repo / name).write_text(text, encoding="utf-8")
    assert git_process(repo, "add", *staged).returncode == 0
    for name, text in unstaged.items():
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text(text, encoding="utf-8")
    assert execute_hook(repo, "pre-commit", (), stdin=StringIO()) == int(bool(gap))
    error = capsys.readouterr().err
    assert (f"pre_commit_code_size_exceeded:{gap}" in error) if gap else not error


@pytest.mark.parametrize("mode", ["120000", "160000"], ids=["symlink", "submodule"])
def test_pre_commit_measures_only_regular_files(
    repo: Path, capsys: pytest.CaptureFixture[str], mode: str
) -> None:
    """A staged symlink or gitlink holds no source of its own, so its object is never measured."""
    stored = git_process(repo, "hash-object", "-w", "--stdin", stdin=_javascript(_CEILING + 1))
    entry = f"{mode},{stored.stdout.strip()},vendored.js"
    assert git_process(repo, "update-index", "--add", "--cacheinfo", entry).returncode == 0
    assert execute_hook(repo, "pre-commit", (), stdin=StringIO()) == 0
    assert not capsys.readouterr().err


def test_pre_commit_refuses_a_staged_source_it_cannot_measure(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Undecodable staged source is refused, as the paradigm report refuses it in the worktree."""
    (repo / "module.js").write_bytes(b"const value = '\xff';\n")
    assert git_process(repo, "add", "module.js").returncode == 0
    assert execute_hook(repo, "pre-commit", (), stdin=StringIO()) == 1
    assert "pre_commit_code_size_unmeasurable:module.js" in capsys.readouterr().err


def test_the_size_check_reads_every_staged_blob_in_one_git_process(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """One `cat-file --batch` replaces a `git show` per staged file."""
    for name in ("a.py", "b.py"):
        (repo / name).write_text(python_lines(2), encoding="utf-8")
    assert git_process(repo, "add", "a.py", "b.py").returncode == 0
    calls: list[tuple[str, ...]] = []
    run = staged_size.run_git

    def record(root: Path, *args: str, **kwargs: object) -> object:
        calls.append(args)
        return run(root, *args, **kwargs)

    monkeypatch.setattr(staged_size, "run_git", record)
    staged_size.check_staged_sizes(repo)
    assert [args for args in calls if args[0] == "cat-file"] == [("cat-file", "--batch")]
    assert not [args for args in calls if args[0] == "show"]


def test_pre_commit_names_the_one_staged_file_over_the_ceiling(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """In one batch, the path named is the one whose own bytes exceed the ceiling."""
    (repo / "small.py").write_text(python_lines(2), encoding="utf-8")
    (repo / "large.py").write_text(python_lines(_CEILING + 1), encoding="utf-8")
    assert git_process(repo, "add", "small.py", "large.py").returncode == 0
    assert execute_hook(repo, "pre-commit", (), stdin=StringIO()) == 1
    error = capsys.readouterr().err
    assert f"pre_commit_code_size_exceeded:large.py:{_CEILING + 1}>{_CEILING}" in error
    assert "small.py" not in error


def test_the_size_check_names_a_staged_entry_whose_blob_is_missing(repo: Path) -> None:
    """An index entry whose object is absent is named by its path, not measured as empty."""
    (repo / "gone.py").write_text(python_lines(2), encoding="utf-8")
    assert git_process(repo, "add", "gone.py").returncode == 0
    object_id = git_process(repo, "rev-parse", ":gone.py").stdout.strip()
    (repo / ".git" / "objects" / object_id[:2] / object_id[2:]).unlink()
    with pytest.raises(RuntimeError, match=r"^pre_commit_code_size_unmeasurable:gone\.py$"):
        staged_size.check_staged_sizes(repo)


@pytest.mark.parametrize("failing", ["diff", "cat-file"], ids=["index-list", "blob-batch"])
def test_an_index_git_cannot_read_is_refused_as_the_hooks_own_step(
    repo: Path, monkeypatch: pytest.MonkeyPatch, failing: str
) -> None:
    """A Git that cannot answer the index read is refused by the hook's code, not as a traceback."""
    (repo / "module.py").write_text(python_lines(2), encoding="utf-8")
    assert git_process(repo, "add", "module.py").returncode == 0
    run = staged_size.run_git

    def refuse(root: Path, *args: str, **kwargs: object) -> object:
        if args[0] == failing:
            raise subprocess.TimeoutExpired(args, 1)
        return run(root, *args, **kwargs)

    monkeypatch.setattr(staged_size, "run_git", refuse)
    with pytest.raises(RuntimeError, match=r"^pre_commit_index_unreadable$"):
        staged_size.check_staged_sizes(repo)


@pytest.mark.parametrize(
    ("payload", "framed"),
    [
        (b"%(a)s blob 3\nabc\n%(b)s blob 2\nxy\n", (b"abc", b"xy")),
        (b"%(a)s blob 5\nabc", (None, None)),
        (b"%(a)s tree 3\nabc\n%(b)s blob 2\nxy\n", (None, b"xy")),
        (b"%(a)s blob x\nabc\n", (None, None)),
    ],
    ids=["both", "truncated", "not-a-blob", "unsized"],
)
def test_a_batch_reply_frames_only_the_blobs_it_carries_whole(
    repo: Path, monkeypatch: pytest.MonkeyPatch, payload: bytes, framed: tuple[bytes | None, ...]
) -> None:
    """A reply cut short, of another type, or without a size reads None from that path on."""
    blobs = ("a" * 40, "b" * 40)
    reply = payload % {b"a": blobs[0].encode("ascii"), b"b": blobs[1].encode("ascii")}
    monkeypatch.setattr(
        staged_size,
        "run_git",
        lambda *_args, **_kwargs: subprocess.CompletedProcess((), 0, stdout=reply),
    )
    assert staged_size.index_blob_contents(repo, blobs, None) == framed
