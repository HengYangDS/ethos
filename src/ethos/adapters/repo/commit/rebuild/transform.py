"""Plan which originals a history rebuild rewrites, what each text becomes and in which order.

A message or a text file first loses its declared items and keeps every other byte. That content
needs no signature, so readiness computes all of it. Its quotes of rewritten commits and tags and
its digests of rewritten files change only once those objects have new names, so one order runs over
trees, parents, targets, quotes and digests, and the apply writes each object after all it names.

An object can quote only what existed before it: a token that prefixes the ID of an object which
depends on the quoting one is an accident of digits, and stays. So does a token of decimal digits
alone, which is a number far more often than an ID. The record states the old history and is never
rewritten. A binary file's bytes are never read as quotes, and an item in one refuses.
"""

import re
from bisect import bisect_left
from collections import Counter
from dataclasses import dataclass
from graphlib import CycleError
from graphlib import TopologicalSorter
from typing import TYPE_CHECKING
from typing import NamedTuple

from ethos.adapters.repo.commit.rebuild.originals import reached_objects
from ethos.contracts.digest import text_sha256
from ethos.contracts.outcome import OutcomeError
from ethos.contracts.outcome import refuse
from ethos.repository.paradigm.peer_identity import numbering
from ethos.repository.paradigm.peer_identity import redact_text
from ethos.repository.paradigm.peer_identity import scanned_lines

if TYPE_CHECKING:
    from collections.abc import Collection
    from collections.abc import Iterable
    from collections.abc import Iterator
    from collections.abc import Mapping

    from ethos.adapters.repo.commit.rebuild.originals import History
    from ethos.repository.paradigm.peer_identity import Feed
    from ethos.repository.paradigm.peer_identity import Sighting

# A quoted ID or digest: at least 7 hex characters in either case, bounded by non-hex ones or by a
# percent-encoded byte before them.
_QUOTE = re.compile(r"(?:(?<![0-9A-Fa-f%])|(?<=%[0-9A-Fa-f]{2}))[0-9A-Fa-f]{7,64}(?![0-9A-Fa-f])")


class Quote(NamedTuple):
    """One token of a text that names another original: by the start of its ID, or by its digest."""

    start: int
    end: int
    target: str


@dataclass(frozen=True, slots=True)
class Rewrite:
    """What a rebuild rewrites, computed without a signature.

    `order` lists every object that the rewritten refs reach after all that it depends on;
    `changed` holds those that get a new name; `contents` maps each text that loses an item to
    what is left of it; `quotes` holds the tokens of each text that names a changed object;
    `accidental` holds each text whose quote names an object made from it, and `decimal` each text
    with a number that begins like the ID of a changed object. Both stay as they are.
    """

    order: tuple[str, ...]
    changed: frozenset[str]
    contents: Mapping[str, str]
    quotes: Mapping[str, tuple[Quote, ...]]
    accidental: frozenset[str]
    decimal: frozenset[str]
    gaps: tuple[str, ...]

    def text(self, sighting: Sighting, named: Mapping[str, str]) -> str:
        """Return a text's final content; `named` gives a commit's or tag's new ID, a file's digest.

        A quote keeps its length.
        """
        text = self.contents.get(sighting.oid, sighting.text)
        for start, end, target in reversed(self.quotes.get(sighting.oid, ())):
            name = named[target][: end - start]
            text = (
                f"{text[:start]}{name.upper() if text[start:end].isupper() else name}{text[end:]}"
            )
        return text


def transformed(
    sighting: Sighting, feed: Feed, key: bytes, numbers: Mapping[tuple[str, int], int]
) -> str | None:
    """Return a text without its declared items, or None when the scan cannot classify it."""
    try:
        return redact_text("".join(scanned_lines(sighting, feed)), feed, key, numbers)
    except OutcomeError:
        return None


def plan_rewrite(
    history: History,
    feed: Feed,
    key: bytes,
    *,
    starts: Iterable[str],
    held: Collection[str],
    record_path: str,
) -> Rewrite:
    """Plan the rewrite of all that `starts` reach; `held` names the texts with a declared item."""
    reached = reached_objects(history.links, starts)
    texts = {
        item.oid: item
        for item in history.sightings
        if item.oid in reached and item.path != record_path
    }
    contents, gaps = _contents(history, texts, feed, key, held)
    found, ambiguous = _quotes(history, texts, contents, reached)
    hard = {oid: history.links.get(oid, ()) for oid in sorted(reached)}
    soft = {oid: {quote.target for quote in quotes} for oid, quotes in found.items()}
    graph, accidental = _acyclic(hard, soft)
    order = tuple(TopologicalSorter(graph).static_order())
    changed = _changed(order, graph, contents)
    if any(not changed.isdisjoint(hits) for hits in ambiguous):
        gaps.append("rebuild_quote_ambiguous")
    renamed = {oid: targets & changed for oid, targets in soft.items() if targets & changed}
    quotes = {
        oid: tuple(quote for quote in found[oid] if quote.target in targets)
        for oid, targets in renamed.items()
    }
    decimal = _decimal(texts.values(), sorted(changed & history.headers.keys()))
    return Rewrite(
        order,
        frozenset(changed),
        contents,
        quotes,
        frozenset(accidental),
        decimal,
        tuple(gaps),
    )


def _decimal(texts: Iterable[Sighting], named: list[str]) -> frozenset[str]:
    """Return each text with a number that begins like the ID of a rewritten commit or tag."""
    return frozenset(
        item.oid
        for item in texts
        if not _binary(item)
        and any(token.isdigit() and any(_prefixed(named, token)) for token in _found(item.text))
    )


def _contents(
    history: History,
    texts: Mapping[str, Sighting],
    feed: Feed,
    key: bytes,
    held: Collection[str],
) -> tuple[dict[str, str], list[str]]:
    """Take the declared items out of each text that holds one.

    A number's replacement stands in no original, so all of them are read for it. A text that the
    scan cannot classify refuses by the scan's own gap and is left as it stands.
    """
    numbered = feed.ids or feed.ports
    domain = "\n".join(item.text for item in history.sightings) if numbered else ""
    numbers = numbering(key, feed, domain)
    items = [texts[oid] for oid in held if oid in texts]
    results = {
        item.oid: transformed(item, feed, key, numbers) for item in items if not _binary(item)
    }
    contents = {
        oid: text for oid, text in results.items() if text is not None and text != texts[oid].text
    }
    return contents, ["rebuild_binary_item"] if len(results) < len(items) else []


def _changed(
    order: Iterable[str], graph: Mapping[str, tuple[str, ...]], contents: Collection[str]
) -> set[str]:
    """Return each object that loses an item, or that depends on one that changes."""
    changed: set[str] = set()
    for oid in order:
        if oid in contents or not changed.isdisjoint(graph[oid]):
            changed.add(oid)
    return changed


def _binary(sighting: Sighting) -> bool:
    return bool(sighting.path) and "\0" in sighting.text


def _quotes(
    history: History,
    texts: Mapping[str, Sighting],
    contents: Mapping[str, str],
    reached: Collection[str],
) -> tuple[dict[str, list[Quote]], list[tuple[str, ...]]]:
    """Find every token that names one reached commit, tag or file, and those that name two.

    A retired or kept object counts as the second one, though no quote of it alone is mapped.
    """
    names = sorted(history.headers)
    files = {text_sha256(item.text): oid for oid, item in texts.items() if item.path}
    found: dict[str, list[Quote]] = {}
    ambiguous: list[tuple[str, ...]] = []
    for oid, sighting in texts.items():
        text = "" if _binary(sighting) else contents.get(oid, sighting.text)
        for match, hits in _tokens(text, names, files):
            if len(hits) == 1 and hits[0] in reached:
                found.setdefault(oid, []).append(Quote(match.start(), match.end(), hits[0]))
            elif len(hits) > 1:
                ambiguous.append(hits)
    return found, ambiguous


def _tokens(
    text: str, names: list[str], files: Mapping[str, str]
) -> Iterator[tuple[re.Match[str], tuple[str, ...]]]:
    """Yield each hex token with the file that it digests, or the objects that it prefixes."""
    for match in _QUOTE.finditer(text):
        token = match.group().lower()
        if not token.isdigit():
            yield match, (files[token],) if token in files else tuple(_prefixed(names, token))


def _found(text: str) -> Iterator[str]:
    return (match.group().lower() for match in _QUOTE.finditer(text))


def _prefixed(ordered: list[str], token: str) -> Iterator[str]:
    """Yield the IDs that start with the token."""
    at = bisect_left(ordered, token)
    while at < len(ordered) and ordered[at].startswith(token):
        yield ordered[at]
        at += 1


def names_original(text: str, ordered: list[str]) -> bool:
    """Whether a text quotes one of these sorted IDs, a number aside."""
    return any(any(_prefixed(ordered, token)) for token in _found(text) if not token.isdigit())


def quoting(texts: Iterable[Sighting], named: Collection[str]) -> set[str]:
    """Return each text that quotes one of the named commits and tags."""
    names = sorted(named)
    return {item.oid for item in texts if not _binary(item) and names_original(item.text, names)}


def _acyclic(
    hard: Mapping[str, tuple[str, ...]], soft: Mapping[str, set[str]]
) -> tuple[dict[str, tuple[str, ...]], set[str]]:
    """Return what each object depends on, and the texts whose accidental quote is dropped.

    Git's own links settle most accidents: what was made from a text cannot be quoted by it. Of two
    quotes that still close a cycle, which one is the accident cannot be told.
    """
    place = {oid: at for at, oid in enumerate(TopologicalSorter(hard).static_order())}
    accidental: set[str] = set()
    for oid, targets in soft.items():
        later = {target for target in targets if place[target] > place[oid]}
        made = {target for target in later if oid in reached_objects(hard, (target,))}
        if made:
            soft[oid].difference_update(made)
            accidental.add(oid)
    graph = {oid: (*links, *sorted(soft.get(oid, ()))) for oid, links in hard.items()}
    try:
        TopologicalSorter(graph).prepare()
    except CycleError as error:
        refuse("rebuild_quote_cycle", cause=error)
    return graph, accidental


def quote_counts(history: History, rewrite: Rewrite) -> dict[str, dict[str, int]]:
    """Count the quotes of rewritten commits and tags by where they stand and what they quote."""
    commits = set(history.commits)
    kinds = {oid: "commit" if oid in commits else "tag" for oid in history.headers}
    pairs = Counter(
        ("blob" if item.path else kinds[item.oid], kinds[quote.target])
        for item in history.sightings
        for quote in rewrite.quotes.get(item.oid, ())
        if quote.target in kinds
    )
    found: dict[str, dict[str, int]] = {}
    for (holder, kind), count in sorted(pairs.items()):
        found.setdefault(holder, {})[kind] = count
    return found
