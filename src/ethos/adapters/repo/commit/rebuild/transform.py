"""Plan which originals a history rebuild rewrites, what each text becomes and in which order.

A message or a text file first loses its declared items and keeps every other byte. That content
needs no signature, so readiness computes all of it. Its quotes of rewritten commits and tags and
its digests of rewritten files change only once those objects have new names, so one order runs over
trees, parents, targets, quotes and digests, and the apply writes each object after all it names.

An object can quote only what existed before it: a token that prefixes the ID of an object which
depends on the quoting one is an accident of digits, and stays. A token of decimal digits alone is
an ID in a message or in prose, and a number that stays in a file with any other name; each one is
listed. The
record states the old history and is never rewritten. A binary file's bytes are never read as
quotes, and an item in one refuses.
"""

from bisect import bisect_left
from collections import Counter
from dataclasses import dataclass
from graphlib import CycleError
from graphlib import TopologicalSorter
from itertools import pairwise
from typing import TYPE_CHECKING
from typing import NamedTuple

from ethos.adapters.repo.commit.rebuild.conservation import QUOTE
from ethos.adapters.repo.commit.rebuild.originals import number_files
from ethos.adapters.repo.commit.rebuild.originals import reached_objects
from ethos.contracts.digest import text_sha256
from ethos.contracts.outcome import OutcomeError
from ethos.contracts.outcome import refuse
from ethos.repository.paradigm.peer_identity import numbering
from ethos.repository.paradigm.peer_identity import redact_text
from ethos.repository.paradigm.peer_identity import scanned_lines

if TYPE_CHECKING:
    import re
    from collections.abc import Collection
    from collections.abc import Iterable
    from collections.abc import Iterator
    from collections.abc import Mapping
    from collections.abc import Sequence

    from ethos.adapters.repo.commit.rebuild.originals import History
    from ethos.repository.paradigm.peer_identity import Feed
    from ethos.repository.paradigm.peer_identity import Sighting


class Quote(NamedTuple):
    """One token of a text that names another original: by the start of its ID, or by its digest."""

    start: int
    end: int
    target: str


class Decimal(NamedTuple):
    """A quoted ID of decimal digits alone, its text, and whether it stays as a number."""

    token: str
    text: str
    kept: bool


@dataclass(frozen=True, slots=True)
class Rewrite:
    """What a rebuild rewrites, computed without a signature.

    `order` lists every object that the rewritten refs reach after all that it depends on;
    `changed` holds those that get a new name; `contents` maps each text that loses an item to
    what is left of it; `quotes` holds the tokens of each text that names a changed object;
    `accidental` holds each text whose quote names an object made from it, which stays; `decimals`
    lists each quote of a changed object that is made of decimal digits alone.
    """

    order: tuple[str, ...]
    changed: frozenset[str]
    contents: Mapping[str, str]
    quotes: Mapping[str, tuple[Quote, ...]]
    accidental: frozenset[str]
    decimals: tuple[Decimal, ...]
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
    found, ambiguous, decimals = _quotes(history, texts, contents, reached)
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
    return Rewrite(
        order,
        frozenset(changed),
        contents,
        quotes,
        frozenset(accidental),
        _of_changed(decimals, sorted(changed & history.headers.keys())),
        tuple(gaps),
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


def _of_changed(decimals: Iterable[Decimal], named: list[str]) -> tuple[Decimal, ...]:
    return tuple(item for item in decimals if any(_prefixed(named, item.token)))


def _quotes(
    history: History,
    texts: Mapping[str, Sighting],
    contents: Mapping[str, str],
    reached: Collection[str],
) -> tuple[dict[str, list[Quote]], list[tuple[str, ...]], list[Decimal]]:
    """Find every token that names one reached commit, tag or file, and those that name two.

    A retired or kept object counts as the second one, though no quote of it alone is mapped. The
    third answer lists the tokens of decimal digits alone, with those that stay as numbers.
    """
    names = sorted(history.headers)
    files = {text_sha256(item.text): oid for oid, item in texts.items() if item.path}
    numbers = number_files(history)
    found: dict[str, list[Quote]] = {}
    ambiguous: list[tuple[str, ...]] = []
    decimals: list[Decimal] = []
    for oid, sighting in texts.items():
        text = "" if _binary(sighting) else contents.get(oid, sighting.text)
        tokens, written = _judged_tokens(oid, text, names, files, stays=oid in numbers)
        decimals += written
        ambiguous += [hits for _match, hits in tokens if len(hits) > 1]
        quotes = [
            Quote(match.start(), match.end(), hits[0])
            for match, hits in tokens
            if len(hits) == 1 and hits[0] in reached
        ]
        if quotes:
            found[oid] = quotes
    return found, ambiguous, decimals


def _judged_tokens(
    oid: str, text: str, names: list[str], files: Mapping[str, str], *, stays: bool
) -> tuple[list[tuple[re.Match[str], tuple[str, ...]]], list[Decimal]]:
    """Return a text's tokens that name something, without decimal digits where they stay."""
    tokens = [(match, hits) for match, hits in _tokens(text, names, files) if hits]
    written = [match.group() for match, _hits in tokens if match.group().isdigit()]
    decimals = dict.fromkeys(Decimal(token, oid, stays) for token in written)
    kept = [pair for pair in tokens if not (stays and pair[0].group().isdigit())]
    return kept, list(decimals)


def _tokens(
    text: str, names: list[str], files: Mapping[str, str]
) -> Iterator[tuple[re.Match[str], tuple[str, ...]]]:
    """Yield each hex token with the file that it digests, or the objects that it prefixes."""
    for match in QUOTE.finditer(text):
        token = match.group().lower()
        yield match, (files[token],) if token in files else tuple(_prefixed(names, token))


def _prefixed(ordered: list[str], token: str) -> Iterator[str]:
    """Yield the IDs that start with the token."""
    at = bisect_left(ordered, token)
    while at < len(ordered) and ordered[at].startswith(token):
        yield ordered[at]
        at += 1


def names_original(text: str, ordered: list[str], *, numbers: bool) -> bool:
    """Whether a text quotes one of these sorted IDs; with `numbers`, digits alone are none."""
    tokens = (match.group().lower() for match in QUOTE.finditer(text))
    return any(any(_prefixed(ordered, item)) for item in tokens if not (numbers and item.isdigit()))


def quoting(
    texts: Iterable[Sighting], named: Collection[str], numbers: Collection[str]
) -> set[str]:
    """Return each text that quotes one of the named commits and tags.

    In the files of `numbers`, decimal digits alone are no quote.
    """
    names = sorted(named)
    return {
        item.oid
        for item in texts
        if not _binary(item) and names_original(item.text, names, numbers=item.oid in numbers)
    }


def _acyclic(
    hard: Mapping[str, tuple[str, ...]], soft: Mapping[str, set[str]]
) -> tuple[dict[str, tuple[str, ...]], set[str]]:
    """Return what each object depends on, and the texts whose accidental quote is dropped.

    Git's own links settle most accidents: what was made from a text cannot be quoted by it. Of the
    quotes that close a cycle otherwise, which one is the accident cannot be told.
    """
    accidental: set[str] = set()
    while True:
        graph = {oid: (*links, *sorted(soft.get(oid, ()))) for oid, links in hard.items()}
        try:
            TopologicalSorter(graph).prepare()
        except CycleError as error:
            made = _made_later(error.args[1], hard, soft)
            if not made:
                refuse("rebuild_quote_cycle", cause=error)
            for quoting, quoted in made:
                soft[quoting].discard(quoted)
                accidental.add(quoting)
        else:
            return graph, accidental


def _made_later(
    cycle: Sequence[str], hard: Mapping[str, tuple[str, ...]], soft: Mapping[str, set[str]]
) -> list[tuple[str, str]]:
    """Return each quote in a cycle whose quoted object Git's own links make from the quoting."""
    return [
        (quoting, quoted)
        for quoted, quoting in pairwise(cycle)
        if quoted in soft.get(quoting, ()) and quoting in reached_objects(hard, (quoted,))
    ]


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
