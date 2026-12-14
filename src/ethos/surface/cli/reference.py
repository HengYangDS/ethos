"""Render the command reference page from the whole command tree, through Cyclopts' own generator.

`python -m ethos.surface.cli.reference` writes the page; the architecture test compares the
committed page with `render()`, so a catalog change without a regenerated page fails there.
"""

import sys
from pathlib import Path

from ethos.application.console import resolve_root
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

Purpose: list every ETHOS command with its arguments and options, the hidden `hook`, `lane` and
`release` groups included.
`{WRITER}` writes this page from the command catalog.
Change the catalog, not the page.
The [Command Plane](command-plane.md) explains what the commands mean.

"""


def render() -> str:
    """Return the page: its front matter, title and purpose, then Cyclopts' rendering of the tree.

    Cyclopts 5.7 starts a command's usage line with the running program's name and replaces only
    its first word with the command's path, so under `python -m` the rest of that name would enter
    every usage line. The program is named by one word while the tree renders, so the page is the
    same whatever started the process.
    """
    register()
    launcher, sys.argv[0] = sys.argv[0], "ethos"
    try:
        body = app.generate_docs(output_format="markdown", include_hidden=True, heading_level=2)
    finally:
        sys.argv[0] = launcher
    return _HEAD + body.strip() + "\n"


def main(root: Path) -> None:
    """Write the page under one repository root."""
    (root / PAGE).write_text(render(), encoding="utf-8")


if __name__ == "__main__":
    main(resolve_root(Path(sys.argv[1]) if len(sys.argv) > 1 else None))
