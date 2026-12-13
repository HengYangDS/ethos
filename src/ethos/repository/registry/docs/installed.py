"""Installed navigation: the links a shipped page keeps once only the package is there."""

import posixpath
import tomllib
from itertools import takewhile
from pathlib import Path
from pathlib import PurePosixPath
from typing import TYPE_CHECKING
from typing import NamedTuple
from urllib.parse import unquote

from ethos.repository.policy.references.markdown import markdown_tokens
from ethos.repository.release.resources import WHEEL_RESOURCE_ROOT
from ethos.repository.release.resources import shipped_sources

if TYPE_CHECKING:
    from collections.abc import Iterator

    from markdown_it.token import Token

_MANIFEST = "pyproject.toml"
_SOURCE_ONLY = "source-only"


class _Link(NamedTuple):
    """One inline link: its target, its title and its whole text."""

    href: str
    title: str
    text: str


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
    pages = sorted(_pages(root, shipped, tracked_documents).items())
    return [gap for page, source in pages for gap in _page_gaps(root, shipped, page, source)]


def _pages(
    root: Path,
    shipped: dict[PurePosixPath, PurePosixPath],
    tracked_documents: tuple[str, ...] | None,
) -> dict[PurePosixPath, PurePosixPath]:
    """Map each shipped Markdown page that exists in the repository to its source file."""
    pages: dict[PurePosixPath, PurePosixPath] = {}
    for place, source in shipped.items():
        if (root / source).is_file():
            if source.suffix == ".md":
                pages[place] = source
            continue
        for member in _directory_pages(root, source, tracked_documents):
            pages[place / member.relative_to(source)] = member
    return pages


def _directory_pages(
    root: Path, source: PurePosixPath, tracked_documents: tuple[str, ...] | None
) -> list[PurePosixPath]:
    """List the Markdown pages below one shipped directory that lies inside the repository."""
    base = root / source
    if not base.is_dir() or not base.resolve().is_relative_to(root.resolve()):
        return []
    members = (
        [PurePosixPath(path) for path in tracked_documents if path.startswith(f"{source}/")]
        if tracked_documents is not None
        else [PurePosixPath(path.relative_to(root).as_posix()) for path in base.rglob("*.md")]
    )
    return [member for member in members if member.suffix == ".md" and (root / member).is_file()]


def _page_gaps(
    root: Path,
    shipped: dict[PurePosixPath, PurePosixPath],
    page: PurePosixPath,
    source: PurePosixPath,
) -> list[str]:
    """Report each link of one shipped page that an installed reader cannot follow."""
    try:
        tokens = markdown_tokens((root / source).read_text(encoding="utf-8"))
    except OSError, UnicodeError:
        tokens = None
    if tokens is None:
        return [f"installed_navigation_unknown:{page}"]
    return [
        f"{gap}:{page} -> {link.href}"
        for link in _links(tokens)
        if (gap := _link_gap(root, shipped, page, link))
    ]


def _link_gap(
    root: Path, shipped: dict[PurePosixPath, PurePosixPath], page: PurePosixPath, link: _Link
) -> str:
    """Name the gap of one link, or return an empty string when an installed reader follows it."""
    if link.title == _SOURCE_ONLY:
        return "" if "source" in link.text.casefold() else "installed_navigation_unlabelled"
    target = link.href.partition("#")[0].partition("?")[0]
    if not target or ":" in target or _resolves(root, shipped, page, unquote(target)):
        return ""
    return "installed_navigation_unresolved"


def _links(tokens: tuple[Token, ...]) -> Iterator[_Link]:
    """Yield the href, title and whole text of each inline link."""
    for block in tokens:
        children = list(block.children or ())
        for index, token in enumerate(children):
            if token.type != "link_open":
                continue
            inside = takewhile(lambda child: child.type != "link_close", children[index + 1 :])
            text = "".join(child.content for child in inside)
            yield _Link(str(token.attrGet("href") or ""), str(token.attrGet("title") or ""), text)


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
