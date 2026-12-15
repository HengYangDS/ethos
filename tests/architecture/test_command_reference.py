"""The committed command reference is Cyclopts' rendering of the current command tree."""

import subprocess
import sys
from pathlib import Path

from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.runtime.interpreter import PYTHON_FLAGS
from ethos.surface.cli.reference import PAGE
from ethos.surface.cli.reference import WRITER

ROOT = Path(__file__).resolve().parents[2]
# A fresh process, as the writer is: Cyclopts lists commands in the order they were declared, and a
# test that ran one word earlier in this process declared that word's commands first. The child is
# isolated, so it is given this checkout's `src` by hand rather than an editable install's `.pth`,
# which may name another tree.
_RENDER = (
    f"import sys; sys.path.insert(0, {str(ROOT / 'src')!r}); "
    "from ethos.surface.cli.reference import render; sys.stdout.write(render())"
)


def test_command_reference_is_the_rendering_of_the_command_tree() -> None:
    """A page regenerated but not written, or not committed, fails here; the page lives in Git."""
    rendered = subprocess.run(
        [sys.executable, *PYTHON_FLAGS, "-c", _RENDER],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
        timeout=60,
    )
    # The child's own traceback says why a render failed; `CalledProcessError` would report only
    # the argv and the exit status.
    assert rendered.returncode == 0, rendered.stderr
    stale = f"{PAGE} is stale in the worktree; run `{WRITER}`"
    assert (ROOT / PAGE).read_text(encoding="utf-8") == rendered.stdout, stale
    # A page the index does not hold yet makes `git show HEAD:<path>` fail instead of answering,
    # so the read is captured: an untracked page and a stale commit both report one message.
    uncommitted = f"{PAGE} is the current tree but is not committed; commit the page"
    committed = run_git(ROOT, "show", f"HEAD:{PAGE}", check=False)
    assert committed.returncode == 0, uncommitted
    assert committed.stdout == rendered.stdout, uncommitted
