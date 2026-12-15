"""Render the command reference page from the whole command tree, through Cyclopts' own generator.

`python -m ethos.surface.cli.reference` writes the page; the architecture test compares the
committed page with `render()`, so a catalog change without a regenerated page fails there.
"""

import sys
from pathlib import Path

from ethos.application.console import resolve_root
from ethos.contracts.operations.declaration import EXIT_CODES
from ethos.contracts.outcome import OutcomeError
from ethos.contracts.outcome import refused_gaps
from ethos.surface.cli.application import app
from ethos.surface.cli.catalog import register

PAGE = "docs/reference/commands.md"
WRITER = "python -m ethos.surface.cli.reference"
_HEAD = f"""---
subject: ethos:commands
role: reference
state: canonical
relations: {{}}
---

# Command Reference

Purpose: list every ETHOS command with its arguments and options, the groups a help listing
hides included.
`{WRITER}` writes this page from the command catalog.
Change the catalog, not the page.
The [Command Plane](command-plane.md) explains what the commands mean.

"""


def render() -> str:
    """Return the page: its front matter, title and purpose, then Cyclopts' rendering of the tree.

    Cyclopts names the program from the interpreter invocation. Measured 2026-12-15: with
    `__main__.__spec__` naming this module and `sys.argv[0]` its origin — what `python -m
    ethos.surface.cli.reference` sets — every usage line carried `-m
    ethos.surface.cli.reference`, so the documented writer produced a page unlike the same
    render in-process; `usage_name` does not reach that token. The spec is cleared for the render
    and put back, and the application's own name (`App(name="ethos")`) then speaks for the page.
    """
    register()
    main_module = sys.modules.get("__main__")
    spec = getattr(main_module, "__spec__", None)
    if main_module is not None:
        main_module.__spec__ = None
    try:
        return (
            _HEAD
            + app.generate_docs(
                output_format="markdown", include_hidden=True, heading_level=2
            ).strip()
            + "\n"
        )
    finally:
        if main_module is not None:
            main_module.__spec__ = spec


def _write_page(root: Path) -> None:
    """Write the page under one resolved root, creating the page's directory and keeping LF.

    Only the module entry calls this, and only with a root `resolve_root` returned: it runs its
    git probe inside the candidate, so a mistyped path refuses there with `git_process_spawn_failed`
    before this runs, and `main` reports that refusal. The writer therefore extends a tree that
    exists rather than inventing one.
    """
    page = root / PAGE
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(render(), encoding="utf-8", newline="\n")


def main(argv: list[str]) -> None:
    """Write the page under the root the argument names, or the containing worktree's top.

    A root `resolve_root` refuses (a mistyped path, where its git probe cannot start) is reported
    as one line on stderr with the refusal's gaps and the exit table's `blocked` status, as the
    product's other module entries report theirs, rather than as a traceback.
    """
    try:
        root = resolve_root(Path(argv[1]) if len(argv) > 1 else None)
    except OutcomeError as refused:
        sys.stderr.write(f"{WRITER}: refused: {', '.join(refused_gaps(refused))}\n")
        raise SystemExit(EXIT_CODES["blocked"].status) from refused
    _write_page(root)


if __name__ == "__main__":
    main(sys.argv)
