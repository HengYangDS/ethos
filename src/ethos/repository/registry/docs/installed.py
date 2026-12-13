"""Installed navigation: the links a shipped page keeps once only the package is there."""

import posixpath
import tomllib
from itertools import takewhile
from pathlib import Path
from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from ethos.repository.policy.references.markdown import markdown_tokens
from ethos.repository.release.resources import shipped_sources

if TYPE_CHECKING:
    from collections.abc import Iterator

    from markdown_it.token import Token

_MANIFEST = "pyproject.toml"
_SOURCE_ONLY = "source-only"
_EXTERNAL = ("#", "https:", "http:", "mailto:")


def installed_navigation_gaps(root: Path, tracked_documents: tuple[str, ...] | None) -> list[str]:
    """Report each link in a shipped page that an installed reader cannot follow.

    The shipped set is what the Python manifest's wheel places below the resource root; a
    repository that places nothing there has no shipped page and no gap. A relative link resolves
    when its target is shipped, or is a directory that holds something shipped. A link titled
    `source-only` is optional and names its source in its text. A manifest or a page that does not
    parse is unknown, never a pass. Without a tracked list, the pages are read from the disk.
    """
    manifest = root / _MANIFEST
    if not manifest.is_file():
        return []
    try:
        shipped = shipped_sources(manifest.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError:
        return [f"installed_navigation_unknown:{_MANIFEST}"]
    gaps: list[str] = []
    for page, source in sorted(_pages(root, shipped, tracked_documents).items()):
        tokens = markdown_tokens((root / source).read_text(encoding="utf-8"))
        if tokens is None:
            gaps.append(f"installed_navigation_unknown:{page}")
            continue
        for href, title, text in _links(tokens):
            if title == _SOURCE_ONLY:
                if "source" not in text.casefold():
                    gaps.append(f"installed_navigation_unlabelled:{page} -> {href}")
            elif href and not href.startswith(_EXTERNAL):
                if not _resolves(root, shipped, page, href):
                    gaps.append(f"installed_navigation_unresolved:{page} -> {href}")
    return gaps


def _pages(
    root: Path,
    shipped: dict[PurePosixPath, PurePosixPath],
    tracked_documents: tuple[str, ...] | None,
) -> dict[PurePosixPath, PurePosixPath]:
    """Map each shipped Markdown page that exists to the source file it is built from."""
    pages: dict[PurePosixPath, PurePosixPath] = {}
    for place, source in shipped.items():
        base = root / source
        if base.is_file():
            if source.suffix == ".md":
                pages[place] = source
            continue
        if not base.is_dir():
            continue
        members = (
            [PurePosixPath(path) for path in tracked_documents if path.startswith(f"{source}/")]
            if tracked_documents is not None
            else [PurePosixPath(path.relative_to(root).as_posix()) for path in base.rglob("*.md")]
        )
        for member in members:
            if member.suffix == ".md" and (root / member).is_file():
                pages[place / member.relative_to(source)] = member
    return pages


def _links(tokens: tuple[Token, ...]) -> Iterator[tuple[str, str, str]]:
    """Yield the href, title and text of each inline link."""
    for block in tokens:
        children = list(block.children or ())
        for index, token in enumerate(children):
            if token.type != "link_open":
                continue
            inside = takewhile(lambda child: child.type != "link_close", children[index + 1 :])
            text = "".join(child.content for child in inside)
            yield str(token.attrGet("href") or ""), str(token.attrGet("title") or ""), text


def _resolves(
    root: Path, shipped: dict[PurePosixPath, PurePosixPath], page: PurePosixPath, href: str
) -> bool:
    """Say whether a relative link from a shipped page lands on something shipped."""
    target = posixpath.normpath(posixpath.join(page.parent.as_posix(), href.split("#", 1)[0]))
    if target.startswith(("/", "../")) or target == "..":
        return False
    place = PurePosixPath(target)
    return any(
        (place.is_relative_to(entry) and (root / source / place.relative_to(entry)).exists())
        or entry.is_relative_to(place)
        for entry, source in shipped.items()
    )
