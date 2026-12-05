"""Validate the common release-note contract over parsed Markdown and SemVer."""

import re
from dataclasses import dataclass
from datetime import date
from typing import TYPE_CHECKING

from markdown_it import MarkdownIt
from semver import Version

from ethos.contracts.outcome import refuse
from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.paradigm.gap import document_opening
from ethos.repository.paradigm.gap import words

if TYPE_CHECKING:
    from markdown_it.token import Token

_CATEGORIES = frozenset({"Added", "Changed", "Deprecated", "Removed", "Fixed", "Security"})


def semver_from_text(text: str) -> str:
    """Read an exact version carrier without imposing ETHOS's wheel profile."""
    value = text.strip()
    if text != value + "\n":
        message = "release_version_source_not_canonical"
        raise ValueError(message)
    return str(Version.parse(value))


@dataclass(frozen=True, slots=True)
class _Section:
    title: str
    body: tuple[Token, ...]


@dataclass(frozen=True, slots=True)
class _Release:
    version: Version
    released_on: date


@dataclass(frozen=True, slots=True)
class _Entry:
    """One `##` section; `Unreleased` alone has no release."""

    label: str
    release: _Release | None
    body: tuple[Token, ...]


def _sections(tokens: tuple[Token, ...], tag: str) -> tuple[_Section, ...]:
    """Select real document-level headings, never fenced or nested examples."""
    boundaries = [
        index
        for index, token in enumerate(tokens)
        if token.type == "heading_open" and token.tag <= tag and token.level == 0
    ]
    stops = [*boundaries[1:], len(tokens)] if boundaries else []
    return tuple(
        _Section(_heading_label(tokens[start + 1]), tokens[start + 3 : stop])
        for start, stop in zip(boundaries, stops, strict=True)
        if tokens[start].tag == tag
    )


def _heading_label(inline: Token) -> str:
    """Retain version brackets when Markdown resolves their history links."""
    return "".join(
        {"link_open": "[", "link_close": "]"}.get(child.type, child.content)
        for child in inline.children or ()
    )


def _entry(section: _Section, heading: re.Pattern[str]) -> _Entry:
    matched = heading.fullmatch("## " + section.title)
    if matched is None:
        message = f"release_changelog_heading_invalid:{section.title}"
        raise ValueError(message)
    label, day = matched.group("version", "date")
    if label == "Unreleased":
        if day is not None:
            message = "release_changelog_unreleased_date"
            raise ValueError(message)
        return _Entry(label, None, section.body)
    try:
        version = Version.parse(label)
    except ValueError as error:
        message = f"release_changelog_version_invalid:{label}"
        raise ValueError(message) from error
    try:
        released_on = date.fromisoformat(day or "")
    except ValueError as error:
        message = f"release_changelog_date_invalid:{label}"
        raise ValueError(message) from error
    return _Entry(label, _Release(version, released_on), section.body)


def _meaningful(tokens: tuple[Token, ...]) -> bool:
    """Require note text, not an empty list, comment or another heading."""
    return any(
        token.type == "inline"
        and (index == 0 or tokens[index - 1].type != "heading_open")
        and any(
            child.type in {"text", "code_inline"} and child.content.strip()
            for child in token.children or ()
        )
        for index, token in enumerate(tokens)
    )


def _category_errors(entry: _Entry) -> tuple[str, ...]:
    sections = _sections(entry.body, "h3")
    if not sections and entry.release is not None:
        return (f"release_changelog_categories_missing:{entry.label}",)
    seen: set[str] = set()
    errors = []
    prefix_end = next(
        (
            index
            for index, token in enumerate(entry.body)
            if token.type == "heading_open" and token.tag == "h3" and token.level == 0
        ),
        len(entry.body),
    )
    if any(
        token.type == "inline" and _meaningful((token,)) and not _history_index(token)
        for token in entry.body[:prefix_end]
    ):
        errors.append(f"release_changelog_content_uncategorized:{entry.label}")
    for section in sections:
        for failed, reason in (
            (section.title not in _CATEGORIES, "category_invalid"),
            (section.title in seen, "category_duplicate"),
            (not _meaningful(section.body), "category_empty"),
        ):
            if failed:
                errors.append(f"release_changelog_{reason}:{entry.label}:{section.title}")
        seen.add(section.title)
    return tuple(errors)


def _history_index(inline: Token) -> bool:
    """Permit a history-link index without treating its URLs as verified facts."""
    links, linked = 0, False
    outside = []
    for child in inline.children or ():
        if child.type == "link_open":
            links += 1
            linked = True
        elif child.type == "link_close":
            linked = False
        elif not linked:
            outside.append(child.content)
    return bool(links) and not "".join(outside).strip().removeprefix("History:").strip(" ·|,;")


def _history_errors(entries: tuple[_Entry, ...]) -> tuple[str, ...]:
    errors = []
    labels = [entry.label for entry in entries]
    if labels.count("Unreleased") != 1:
        errors.append("release_changelog_unreleased_count")
    elif labels[0] != "Unreleased":
        errors.append("release_changelog_unreleased_order")
    seen: set[str] = set()
    previous: _Release | None = None
    for entry in entries:
        if entry.label in seen:
            errors.append(f"release_changelog_version_duplicate:{entry.label}")
        seen.add(entry.label)
        errors.extend(_category_errors(entry))
        if entry.release is None:
            continue
        if previous is not None:
            if entry.release.version.compare(previous.version) > 0:
                errors.append(f"release_changelog_version_order:{entry.label}")
            if entry.release.released_on > previous.released_on:
                errors.append(f"release_changelog_date_order:{entry.label}")
        previous = entry.release
    return tuple(errors)


def released_versions(text: str) -> tuple[str, ...]:
    """Name every released entry in the changelog's own order, which is newest first.

    A reader takes the previous release from that order, so a history that does not hold it,
    or that names a release twice, refuses with every error of the history.
    """
    heading = re.compile(load_repository_paradigm().release.changelog_heading)
    sections = _sections(tuple(MarkdownIt("commonmark").parse(text)), "h2")
    entries = tuple(_entry(section, heading) for section in sections)
    if errors := _history_errors(entries):
        refuse(*errors)
    return tuple(entry.label for entry in entries if entry.release is not None)


def changelog_errors(text: str | None, *, target: str = "") -> tuple[str, ...]:
    """Validate source history and, only at release preparation, its exact target."""
    if text is None:
        return ("release_changelog_source_missing",)
    sections = _sections(tuple(MarkdownIt("commonmark").parse(text)), "h2")
    heading = re.compile(load_repository_paradigm().release.changelog_heading)
    entries = []
    errors = []
    for section in sections:
        try:
            entries.append(_entry(section, heading))
        except ValueError as error:
            errors.append(str(error))
    errors.extend(_history_errors(tuple(entries)))
    if target and not any(entry.label == target for entry in entries):
        errors.append(f"release_changelog_target_missing:{target}")
    return tuple(dict.fromkeys(errors))


_VERSIONED_CONVENTION = re.compile(
    r"keepachangelog\.com/(?:en/)?\d+\.\d+\.\d+|semver\.org/spec/v\d+(?:\.\d+)*", re.IGNORECASE
)


def new_changelog() -> str:
    """Return the blueprint a new changelog starts from: title, declared sentence, Unreleased."""
    release = load_repository_paradigm().release
    return f"# Changelog\n\n{release.changelog_preamble}\n\n## [Unreleased]\n"


def preamble_errors(text: str | None) -> tuple[str, ...]:
    """Judge only the preamble: the declared sentence, and no format version.

    Released entries stay as written, so the rule stops at the first entry heading: the preamble is
    the text before it. An absent changelog is the file gap's, not this rule's.
    """
    if text is None:
        return ()
    preamble = document_opening(text)
    if _VERSIONED_CONVENTION.search(preamble):
        return ("release_changelog_preamble_names_version",)
    declared = words(load_repository_paradigm().release.changelog_preamble)
    if declared not in words(preamble):
        return ("release_changelog_preamble_sentence_missing",)
    return ()
