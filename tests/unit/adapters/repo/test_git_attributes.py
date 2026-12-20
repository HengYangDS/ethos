"""Native Git attribute observations of tracked paths."""

import subprocess
from typing import TYPE_CHECKING

import pytest

import ethos.adapters.process as process_adapter
import ethos.adapters.repo.git_attributes as git_attributes
from ethos.adapters.repo.git import GIT_EXECUTABLE_UNAVAILABLE
from ethos.adapters.repo.git import GIT_PROCESS_SIGNALED
from ethos.adapters.repo.git import GitExecutionError
from ethos.adapters.repo.git_attributes import binary_content_paths
from ethos.adapters.repo.git_attributes import bound_documents
from ethos.adapters.repo.git_attributes import bound_received_paths
from ethos.adapters.repo.git_attributes import checkout_line_endings
from ethos.adapters.repo.git_attributes import is_repository_top
from ethos.adapters.repo.git_attributes import received_paths
from ethos.adapters.repo.git_attributes import worktree_received_paths
from tests.support.governed_repository import commit_fixture_file
from tests.support.governed_repository import git
from tests.support.governed_repository import init_git_repo
from tests.support.governed_repository import write_file

if TYPE_CHECKING:
    from pathlib import Path


def test_received_paths_follow_native_linguist_attributes(tmp_path: Path) -> None:
    """Vendored and generated paths are received; an unset attribute keeps a path authored."""
    repo = init_git_repo(tmp_path / "repo")
    (repo / ".gitattributes").write_text(
        "* text=auto eol=lf\n"
        "assets/fonts/** linguist-vendored\n"
        "dist/** linguist-generated=true\n"
        "assets/fonts/Authored.md -linguist-vendored\n",
        encoding="utf-8",
    )
    paths = (
        "assets/fonts/OFL.txt",
        "dist/index_bg.wasm",
        "assets/fonts/Authored.md",
        'docs/über "quoted".md',
    )
    assert received_paths(repo, paths) == {"assets/fonts/OFL.txt", "dist/index_bg.wasm"}
    assert received_paths(repo, ()) == frozenset()


def test_checkout_line_endings_follow_later_and_nested_patterns(tmp_path: Path) -> None:
    """Each path's text and eol are what native Git resolves, overrides and nesting included."""
    repo = init_git_repo(tmp_path / "repo")
    (repo / ".gitattributes").write_text(
        "* text=auto eol=lf\nrun.cmd eol=crlf\nlogo.png -text\n", encoding="utf-8"
    )
    (repo / "docs").mkdir()
    (repo / "docs/.gitattributes").write_text("*.md !eol\n", encoding="utf-8")
    paths = ("README.md", "run.cmd", "logo.png", "docs/guide.md", 'docs/über "quoted".txt')
    assert checkout_line_endings(repo, paths) == {
        "README.md": ("auto", "lf"),
        "run.cmd": ("auto", "crlf"),
        "logo.png": ("unset", "lf"),
        "docs/guide.md": ("auto", "unspecified"),
        'docs/über "quoted".txt': ("auto", "lf"),
    }
    assert checkout_line_endings(repo, ()) == {}


def test_binary_content_follows_git_content_classification_not_conversion_attributes(
    tmp_path: Path,
) -> None:
    """Git classifies the worktree bytes a gate reads; an unset text attribute changes nothing."""
    repo = init_git_repo(tmp_path / "repo")
    (repo / ".gitattributes").write_text("* text=auto eol=lf\nbyte-exact*.md -text\n")
    sources = {
        "plain.md": b"# Plain\n",
        "nul.md": b"# Nul\0\n",
        "byte-exact.md": b"# Byte exact\n",
        "byte-exact-nul.md": b"# Byte exact\0\n",
        "crlf.md": b"# Worktree CRLF\r\n",
        "empty.md": b"",
        "[literal]*.md": b"# Literal\n",
        "repaired.md": b"# Staged\0\n",
        "corrupted.md": b"# Staged\n",
    }
    for relative, content in sources.items():
        (repo / relative).write_bytes(content)
    tracked = ("plain.md", "nul.md", "byte-exact.md", "byte-exact-nul.md", "crlf.md")
    git(repo, "add", "--", ".gitattributes", *tracked, "repaired.md", "corrupted.md")
    (repo / "repaired.md").write_bytes(b"# Repaired\n")
    (repo / "corrupted.md").write_bytes(b"# Corrupted\0\n")
    (repo / "untracked-nul.md").write_bytes(b"# Untracked\0\n")
    paths = (*sources, "untracked-nul.md")

    binary = {"nul.md", "byte-exact-nul.md", "corrupted.md", "untracked-nul.md"}
    assert binary_content_paths(repo, paths) == binary
    assert binary_content_paths(repo, ()) == frozenset()
    assert binary_content_paths(repo, ("absent.md",)) is None


def test_attribute_observations_conclude_nothing_when_git_refuses(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An unavailable observation receives no name and leaves every checkout unobserved."""
    refused = subprocess.CompletedProcess(("git",), 128, b"", b"fatal: not a git repository")
    truncated = subprocess.CompletedProcess(("git",), 0, b"assets/fonts/OFL.txt\0", b"")
    for completed in (refused, truncated):
        monkeypatch.setattr(git_attributes, "run_git", lambda *_args, _c=completed, **_o: _c)
        assert received_paths(tmp_path, ("assets/fonts/OFL.txt",)) == frozenset()
        assert checkout_line_endings(tmp_path, ("assets/fonts/OFL.txt",)) is None
    # Git's own refusal keeps its result; a successful short listing stays unobserved.
    assert binary_content_paths(tmp_path, ("assets/fonts/OFL.txt",)) is None
    monkeypatch.setattr(git_attributes, "run_git", lambda *_args, **_options: refused)
    with pytest.raises(subprocess.CalledProcessError) as refusal:
        binary_content_paths(tmp_path, ("assets/fonts/OFL.txt",))
    assert (refusal.value.returncode, refusal.value.stderr) == (128, b"fatal: not a git repository")


@pytest.mark.parametrize(
    "error",
    [
        subprocess.CalledProcessError(128, ("git",)),
        GitExecutionError(GIT_EXECUTABLE_UNAVAILABLE, reason="not_found_on_effective_path"),
        ValueError("git cannot start"),
        OSError("git cannot be read"),
    ],
    ids=["refused", "read-raises-git-execution-error", "cannot-start", "unreadable"],
)
def test_bound_received_paths_receive_nothing_when_the_observation_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, error: BaseException
) -> None:
    """A failed mark read at a known top leaves the ceiling applied; the authored read keeps it.

    The top-level check goes through the git module's own `run_git`, so it answers for real here
    and only the read raises. A Git that cannot answer the top-level question stays raised, as
    `test_bound_received_paths_keeps_an_unanswerable_git_raised` asserts.
    """
    repo = init_git_repo(tmp_path / "repo")
    (repo / ".gitattributes").write_text("docs/guide.md linguist-generated\n", encoding="utf-8")
    git(repo, "add", "--", ".gitattributes")

    def refuse(*_args, **_options):
        raise error

    monkeypatch.setattr(git_attributes, "run_git", refuse)
    assert bound_received_paths(repo, ("docs/guide.md",)) == frozenset()
    with pytest.raises(type(error)):
        worktree_received_paths(repo, ("docs/guide.md",))


@pytest.mark.parametrize(
    "error",
    [
        subprocess.CalledProcessError(128, ("git",)),
        GitExecutionError(GIT_EXECUTABLE_UNAVAILABLE, reason="not_found_on_effective_path"),
        ValueError("git cannot start"),
        OSError("git cannot be read"),
    ],
    ids=["refused", "read-raises-git-execution-error", "cannot-start", "unreadable"],
)
def test_bound_documents_receive_nothing_when_the_observation_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, error: BaseException
) -> None:
    """A failed mark read at a known top leaves the ceiling applied, and the page set intact.

    The fault is injected at the mark read itself, so the listing stays the real one and only
    `_marks` guard answers empty; the mark is visible before the read refuses, so an empty result
    below is the fallback's, not an unmarked page's.
    """
    repo = init_git_repo(tmp_path / "repo")
    commit_fixture_file(repo, ".gitattributes", "docs/guide.md linguist-generated\n", "rule")
    commit_fixture_file(repo, "docs/guide.md", "# Guide\n", "page")
    assert worktree_received_paths(repo, ("docs/guide.md",)) == {"docs/guide.md"}

    def refuse(*_args, **_options):
        raise error

    monkeypatch.setattr(git_attributes, "run_git", refuse)
    with pytest.raises(type(error)):
        worktree_received_paths(repo, ("docs/guide.md",))
    documents, marks = bound_documents(repo)
    assert documents is not None
    assert "docs/guide.md" in documents
    assert marks == frozenset()


def test_bound_received_paths_read_nothing_below_the_repository_top(tmp_path: Path) -> None:
    """A mark earned at the top does not reach a subdirectory's names, and the raw read shows it.

    The bound read resolves names from the head's tree top, so read from `docs/` the top-level
    rule marks a page outside that root (measured 2026-12-14). The reader applies the top-level
    condition itself, so the caller gets no mark and the ceiling stays applied.
    """
    repo = init_git_repo(tmp_path / "repo")
    commit_fixture_file(repo, ".gitattributes", "docs/page.md linguist-generated\n", "rule")
    nested = repo / "docs"
    nested.mkdir()

    assert worktree_received_paths(nested, ("docs/page.md",)) == {"docs/page.md"}
    assert bound_received_paths(nested, ("docs/page.md",)) == frozenset()
    assert bound_received_paths(repo, ("docs/page.md",)) == {"docs/page.md"}


def test_bound_documents_give_no_mark_below_the_repository_top(tmp_path: Path) -> None:
    """A mark earned at the top does not reach a subdirectory's names, and the raw read shows it.

    The bound read resolves names from the head's tree top, so read from `docs/` the top-level
    rule marks a page outside that root (measured 2026-12-14). The read applies the top-level
    condition itself, so the caller gets no mark and the ceiling stays applied, while the page
    set stays the tracked pages of the root named.
    """
    repo = init_git_repo(tmp_path / "repo")
    commit_fixture_file(repo, ".gitattributes", "docs/page.md linguist-generated\n", "rule")
    commit_fixture_file(repo, "docs/page.md", "# Page\n", "page")
    nested = repo / "docs"

    assert worktree_received_paths(nested, ("docs/page.md",)) == {"docs/page.md"}
    assert bound_documents(nested) == (("page.md",), frozenset())
    assert bound_documents(repo)[1] == {"docs/page.md"}


def test_bound_received_paths_judge_every_name_outside_a_repository(tmp_path: Path) -> None:
    """Outside a worktree there is no tree to bind, and the pre-change result is kept."""
    assert bound_received_paths(tmp_path, ("docs/guide.md",)) == frozenset()
    assert worktree_received_paths(tmp_path, ("docs/guide.md",)) == frozenset()


def test_bound_documents_give_no_mark_to_an_untracked_page(tmp_path: Path) -> None:
    """The bound read judges only tracked Markdown pages; an untracked marked name earns none.

    The raw read marks both, so the absence is the judged set's doing, and the untracked page is
    left out of the page set as well as out of the marks.
    """
    repo = init_git_repo(tmp_path / "repo")
    commit_fixture_file(repo, ".gitattributes", "docs/*.md linguist-generated\n", "rule")
    commit_fixture_file(repo, "docs/page.md", "# Page\n", "page")
    write_file(repo / "docs/untracked.md", "# Untracked\n")

    assert worktree_received_paths(repo, ("docs/untracked.md", "docs/page.md")) == {
        "docs/untracked.md",
        "docs/page.md",
    }
    documents, marks = bound_documents(repo)
    assert "docs/untracked.md" not in documents
    assert marks == {"docs/page.md"}


def test_an_unbound_read_outside_a_repository_keeps_its_pre_change_answer(tmp_path: Path) -> None:
    """Outside a worktree there is no tree to bind, and the raw read answers as it always did."""
    assert worktree_received_paths(tmp_path, ("docs/guide.md",)) == frozenset()
    assert bound_documents(tmp_path) == (None, frozenset())


def test_bound_documents_answer_a_refused_listing_with_no_page_set(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A listing Git refuses is the "no tracked list" answer, not an empty one.

    `git_files` answers a non-zero `ls-files` with no name by default; asked to raise, the refusal
    reaches the guard that answers a refused listing, so the docs report falls back to the pages
    it reads on disk instead of judging none. The fake refuses only a caller that asked it to
    raise, so dropping `check=True` leaves the listing empty and fails here.
    """
    repo = init_git_repo(tmp_path / "repo")
    commit_fixture_file(repo, "docs/page.md", "# Page\n", "page")

    def refuse(*_args, **_options):
        assert _options.get("check") is True
        raise subprocess.CalledProcessError(128, ("git", "ls-files"))

    monkeypatch.setattr(git_attributes, "git_files", refuse)

    assert bound_documents(repo) == (None, frozenset())


def test_bound_documents_answers_the_page_set_and_its_marks_in_one_read(tmp_path: Path) -> None:
    """The pair holds the tracked Markdown pages and the marks of exactly those pages.

    A marked tracked file that is not Markdown and a marked page that is not tracked can only be
    absent because the set judged is the tracked Markdown pages: a wider set would return either.
    """
    repo = init_git_repo(tmp_path / "repo")
    commit_fixture_file(
        repo,
        ".gitattributes",
        "docs/page.md linguist-generated\n*.bin linguist-generated\n"
        "docs/untracked.md linguist-generated\n",
        "rule",
    )
    commit_fixture_file(repo, "docs/page.md", "# Page\n", "page")
    commit_fixture_file(repo, "tools.bin", "binary\n", "a marked tracked file that is not Markdown")
    write_file(repo / "docs/untracked.md", "# Untracked\n")
    # The controls are marked, read directly: an absence below is the judged set's, not a rule's.
    controls = ("docs/page.md", "docs/untracked.md", "tools.bin")
    assert worktree_received_paths(repo, controls) == set(controls)

    documents, marks = bound_documents(repo)

    assert documents is not None
    assert "docs/page.md" in documents
    assert "docs/untracked.md" not in documents
    assert marks == {"docs/page.md"}


def test_is_repository_top_names_only_the_worktree_root(tmp_path: Path) -> None:
    """The worktree top is a top level; a subdirectory and a plain directory are not."""
    repo = init_git_repo(tmp_path / "repo")
    assert is_repository_top(repo)
    nested = repo / "docs"
    nested.mkdir()
    assert not is_repository_top(nested)
    outside = tmp_path / "plain"
    outside.mkdir()
    assert not is_repository_top(outside)


def test_is_repository_top_reads_a_bare_repository_as_no_top(tmp_path: Path) -> None:
    """Git names no worktree in a bare repository, so its directory is no top level."""
    bare = tmp_path / "bare.git"
    git(tmp_path, "init", "--quiet", "--bare", str(bare))
    assert not is_repository_top(bare)


def test_is_repository_top_surfaces_a_git_that_cannot_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A Git that cannot run is no answer about the root, and surfaces as its own failure."""
    empty = tmp_path / "empty"
    empty.mkdir()
    monkeypatch.setenv("PATH", str(empty))
    with pytest.raises(GitExecutionError) as failure:
        is_repository_top(tmp_path)
    assert failure.value.code == GIT_EXECUTABLE_UNAVAILABLE


def test_bound_received_paths_keeps_an_unanswerable_git_raised(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A Git that cannot answer the top-level question keeps it raised, not answered `False`."""
    empty = tmp_path / "empty"
    empty.mkdir()
    monkeypatch.setenv("PATH", str(empty))
    with pytest.raises(GitExecutionError) as failure:
        bound_received_paths(tmp_path, ("docs/page.md",))
    assert failure.value.code == GIT_EXECUTABLE_UNAVAILABLE


def test_bound_documents_keeps_an_unanswerable_git_raised(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A Git that cannot answer the top-level question keeps it raised, not answered `False`.

    The fallback covers reading the marks, whose failure leaves every name judged. It does not
    cover deciding whether the root is the top, because then "not the top" and "could not tell"
    would give one answer.
    """
    empty = tmp_path / "empty"
    empty.mkdir()
    monkeypatch.setenv("PATH", str(empty))
    with pytest.raises(GitExecutionError) as failure:
        bound_documents(tmp_path)
    assert failure.value.code == GIT_EXECUTABLE_UNAVAILABLE


def test_a_signalled_git_keeps_the_signal_raised_for_the_top_and_documents(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A Git ended by a signal is no answer about the top level or the tracked documents."""
    monkeypatch.setattr(
        process_adapter,
        "run_command",
        lambda _root, command, **_kwargs: subprocess.CompletedProcess(
            command, -6, "", "Assertion failed"
        ),
    )
    for asked in (is_repository_top, bound_documents):
        with pytest.raises(GitExecutionError) as failure:
            asked(tmp_path)
        assert failure.value.code == GIT_PROCESS_SIGNALED
