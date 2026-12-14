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

    The application names itself `ethos` (`App(name="ethos")` in `application.py`), so every usage
    line carries that word whatever process started the render; `sys.argv[0]` plays no part.
    Measured 2026-12-14: a rendering under `sys.argv[0]='/a/b/weird-name'` was byte-identical, with
    no `weird` in the output.
    """
    register()
    return (
        _HEAD
        + app.generate_docs(output_format="markdown", include_hidden=True, heading_level=2).strip()
        + "\n"
    )


def main(root: Path) -> None:
    """Write the page under one existing root, creating its directory and keeping LF endings.

    A root the filesystem does not have is refused, as the writer never invents a tree: a mistyped
    root would otherwise gain `docs/reference/commands.md` and look like a page it wrote.
    """
    if not root.is_dir():
        message = f"the root is not an existing directory: {root}"
        raise NotADirectoryError(message)
    page = root / PAGE
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(render(), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(resolve_root(Path(sys.argv[1]) if len(sys.argv) > 1 else None))
