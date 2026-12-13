"""Installed navigation: the links a shipped page keeps once only the package is there."""

import posixpath
import tomllib
from itertools import takewhile
from pathlib import Path
from pathlib import PurePosixPath
from typing import TYPE_CHECKING
from urllib.parse import unquote

from ethos.repository.policy.references.markdown import markdown_tokens
from ethos.repository.release.resources import WHEEL_RESOURCE_ROOT
from ethos.repository.release.resources import shipped_sources

if TYPE_CHECKING:
    from collections.abc import Iterator

    from markdown_it.token import Token

_MANIFEST = "pyproject.toml"
_SOURCE_ONLY = "source-only"


def installed_navigation_gaps(root: Path, tracked_documents: tuple[str, ...] | None) -> list[str]:
    """Report each link in a shipped page that an installed reader cannot follow.

    The shipped set is what the Python manifest's wheel places below the resource root; a
    repository that places nothing there has no shipped page and no gap. A relative link is
    followed inside the installed package and resolves when it lands on something shipped, or on a
    directory that holds something shipped; a link with a scheme is not relative. A link titled
    `source-only` is optional and names its source in its text. A manifest or a page that cannot be
    read or parsed is unknown, never a pass. Without a tracked list, pages are read from the disk.
    """
    manifest = root / _MANIFEST
    if not manifest.is_file():
        return []
    try:
        shipped = shipped_sources(manifest.read_text(encoding="utf-8"))
    except OSError, UnicodeError, tomllib.TOMLDecodeError:
        return [f"installed_navigation_unknown:{_MANIFEST}"]
    gaps: list[str] = []
    for page, source in sorted(_pages(root, shipped, tracked_documents).items()):
        try:
            tokens = markdown_tokens((root / source).read_text(encoding="utf-8"))
        except OSError, UnicodeError:
            tokens = None
        if tokens is None:
            gaps.append(f"installed_navigation_unknown:{page}")
            continue
        for href, title, text in _links(tokens):
            if title == _SOURCE_ONLY:
                if "source" not in text.casefold():
                    gaps.append(f"installed_navigation_unlabelled:{page} -> {href}")
                continue
            target = href.partition("#")[0].partition("?")[0]
            if target and ":" not in target and not _resolves(root, shipped, page, unquote(target)):
                gaps.append(f"installed_navigation_unresolved:{page} -> {href}")
    return gaps


def _pages(
    root: Path,
    shipped: dict[PurePosixPath, PurePosixPath],
    tracked_documents: tuple[str, ...] | None,
) -> dict[PurePosixPath, PurePosixPath]:
    """Map each shipped Markdown page that exists in the repository to its source file."""
    pages: dict[PurePosixPath, PurePosixPath] = {}
    for place, source in shipped.items():
        base = root / source
        if base.is_file():
            if source.suffix == ".md":
                pages[place] = source
            continue
        if not base.is_dir() or not base.resolve().is_relative_to(root.resolve()):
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
    """Yield the href, title and whole text of each inline link."""
    for block in tokens:
        children = list(block.children or ())
        for index, token in enumerate(children):
            if token.type != "link_open":
                continue
            inside = takewhile(lambda child: child.type != "link_close", children[index + 1 :])
            text = "".join(child.content for child in inside)
            yield str(token.attrGet("href") or ""), str(token.attrGet("title") or ""), text


def _resolves(
    root: Path, shipped: dict[PurePosixPath, PurePosixPath], page: PurePosixPath, target: str
) -> bool:
    """Say whether a relative target, followed from a shipped page, lands on something shipped.

    The target is followed inside the installed package, so it may leave the resource root and
    enter it again; one that ends outside the root is not shipped.
    """
    base = (WHEEL_RESOURCE_ROOT / page).parent.as_posix()
    landing = PurePosixPath(posixpath.normpath(posixpath.join(base, target)))
    if not landing.is_relative_to(WHEEL_RESOURCE_ROOT):
        return False
    place = landing.relative_to(WHEEL_RESOURCE_ROOT)
    return any(
        (place.is_relative_to(entry) and (root / source / place.relative_to(entry)).exists())
        or (entry != place and entry.is_relative_to(place))
        for entry, source in shipped.items()
    )
