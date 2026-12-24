"""What a rebuild rewrites and in which order, planned over synthetic originals."""

import pytest

from ethos.adapters.repo.commit.rebuild.originals import History
from ethos.adapters.repo.commit.rebuild.transform import Rewrite
from ethos.adapters.repo.commit.rebuild.transform import plan_rewrite
from ethos.adapters.repo.commit.rebuild.transform import quote_counts
from ethos.adapters.repo.commit.rebuild.transform import transformed
from ethos.contracts.digest import text_sha256
from ethos.contracts.outcome import OutcomeError
from ethos.repository.paradigm.peer_identity import Feed
from ethos.repository.paradigm.peer_identity import Sighting
from ethos.repository.paradigm.peer_identity import marker
from tests.support.rebuild import H1
from tests.support.rebuild import KEY
from tests.support.rebuild import RECORD

FEED = Feed.of(hosts=[H1])


def _oid(name: str) -> str:
    """A readable 40-character ID: the name in hexadecimal, then filler."""
    return name.encode().hex().ljust(40, "e")


def _path(name: str) -> str:
    """The record's own path, or a note's name unless it has a suffix of its own."""
    return RECORD if name == "record" else name if "." in name else f"{name}.md"


def _history(*objects: tuple[str, str, str, str]) -> History:
    """Build a history from (kind, name, text or tree entries, links), commits oldest first."""
    built = History([], [], {}, {}, {})
    for kind, name, text, links in objects:
        oid, targets = _oid(name), tuple(_oid(item) for item in links.split())
        if kind == "tree":
            built.entries[oid] = tuple(("100644", _path(at), _oid(at)) for at in links.split())
        else:
            built.sightings.append(Sighting(oid, oid, _path(name) if kind == "blob" else "", text))
        if kind in {"commit", "tag"}:
            built.headers[oid] = ""
        if kind == "commit":
            built.commits.append(oid)
        built.links[oid] = targets
    return built


def _plan(history: History, *starts: str) -> Rewrite:
    held = {item.oid for item in history.sightings if H1 in item.text}
    return plan_rewrite(
        history,
        FEED,
        KEY,
        starts=[_oid(name) for name in starts],
        held=held,
        record_path=RECORD,
    )


def _named(rewrite: Rewrite) -> set[str]:
    return {bytes.fromhex(oid.rstrip("e").ljust(2, "e")).decode() for oid in rewrite.changed}


def test_a_change_reaches_everything_that_depends_on_it_and_nothing_else() -> None:
    """A file's change reaches its tree, commits, tags and each text that quotes one of them."""
    history = _history(
        ("blob", "clean", "nothing\n", ""),
        ("tree", "t0", "", "clean"),
        ("commit", "c0", "docs: start\n", "t0"),
        ("blob", "host", f"see {H1}\n", ""),
        ("tree", "t1", "", "clean host"),
        ("commit", "c1", "docs: name the peer\n", "t1 c0"),
        ("tag", "v1", "release\n", "c1"),
        ("blob", "notes", f"tag {_oid('v1')} of {_oid('c1')[:9]} after {_oid('c0')}\n", ""),
        ("tree", "t2", "", "notes"),
        ("commit", "side", "docs: quote the other line\n", "t2 c0"),
    )

    rewrite = _plan(history, "v1", "side")

    assert _named(rewrite) == {"host", "t1", "c1", "v1", "notes", "t2", "side"}
    place = {oid: index for index, oid in enumerate(rewrite.order)}
    assert place[_oid("host")] < place[_oid("c1")] < place[_oid("v1")] < place[_oid("notes")]
    new = {_oid("v1"): "a" * 40, _oid("c1"): "b" * 40}
    texts = {item.oid: item for item in history.sightings}
    assert rewrite.text(texts[_oid("host")], new) == f"see {marker(KEY, 'host', H1)}\n"
    assert rewrite.text(texts[_oid("notes")], new) == (
        f"tag {'a' * 40} of {'b' * 9} after {_oid('c0')}\n"
    )
    assert quote_counts(history, rewrite) == {"blob": {"commit": 1, "tag": 1}}
    assert rewrite.gaps == ()


def test_a_digest_follows_its_file_and_the_record_keeps_the_old_history() -> None:
    """A manifest names the new bytes of a rewritten file; the record's old IDs stay."""
    peer = f"see {H1}\n"
    history = _history(
        ("blob", "host", peer, ""),
        ("blob", "sums", f"{text_sha256(peer)}  host.md\n", ""),
        ("blob", "record", f'base = "{_oid("c1")}"\n', ""),
        ("tree", "t1", "", "host"),
        ("commit", "c1", "docs: name the peer\n", "t1"),
        ("tree", "t2", "", "host sums record"),
        ("commit", "c2", "docs: sum it\n", "t2 c1"),
    )

    rewrite = _plan(history, "c2")

    assert _named(rewrite) == {"host", "sums", "t1", "c1", "t2", "c2"}
    sums = next(item for item in history.sightings if item.oid == _oid("sums"))
    assert rewrite.text(sums, {_oid("host"): "d" * 64}) == f"{'d' * 64}  host.md\n"


def test_a_token_that_matches_a_later_dependent_is_an_accident_and_stays() -> None:
    """No text can quote what was made from it, so such digits name nothing."""
    history = _history(
        ("blob", "host", f"see {H1}\n", ""),
        ("tree", "t1", "", "host"),
        ("commit", "c1", f"docs: build {_oid('c2')[:7]}\n", "t1"),
        ("commit", "c2", "docs: follow\n", "t1 c1"),
    )

    rewrite = _plan(history, "c2")

    assert len(rewrite.accidental) == 1
    assert rewrite.quotes == {}
    assert _named(rewrite) == {"host", "t1", "c1", "c2"}


def test_a_tree_that_quotes_its_own_past_settles_which_quote_is_the_accident() -> None:
    """The later commit was made from the earlier one, so only its own quote can be meant."""
    history = _history(
        ("blob", "host", f"see {H1}\n", ""),
        ("tree", "t1", "", "host"),
        ("commit", "c1", f"docs: build {_oid('c2')[:7]}\n", "t1"),
        ("blob", "notes", f"after {_oid('c1')[:9]}\n", ""),
        ("tree", "t2", "", "host notes"),
        ("commit", "c2", "docs: follow\n", "t2 c1"),
    )

    rewrite = _plan(history, "c2")

    assert rewrite.accidental == {_oid("c1")}
    assert [quote.target for quote in rewrite.quotes[_oid("notes")]] == [_oid("c1")]


def test_every_spelling_of_an_id_is_mapped_and_a_number_outside_prose_stays() -> None:
    """Case, an encoded byte and decimal digits hide no ID in prose; elsewhere digits stay."""
    decimal, plain = _oid("twin")[:7], _oid("c1")[:9]
    files = {
        "notes": f"built at `{decimal}`\n{plain.upper()} a%2F{plain} a%252f{plain}\n"
        f"\\u002f{plain} \\x2F{plain}\n",
        "sizes.toml": f'size = {decimal}\nat = "{plain}"\n',
        "named.toml": f'at = "{decimal}"\n',
    }
    history = _history(
        ("blob", "host", f"see {H1}\n", ""),
        ("tree", "t1", "", "host"),
        ("commit", "twin", "docs: one\n", "t1"),
        ("commit", "c1", "docs: two\n", "t1 twin"),
        *(("blob", name, text, "") for name, text in files.items()),
        ("tree", "t2", "", "host notes sizes.toml named.toml"),
        ("commit", "c2", "docs: note\n", "t2 c1"),
    )

    rewrite = _plan(history, "c2")

    assert decimal.isdigit()
    assert {(item.text, item.kept) for item in rewrite.decimals} == {
        (_oid("notes"), False),
        (_oid("sizes.toml"), True),
        (_oid("named.toml"), True),
    }
    named = {_oid("c1"): "abcdef0123" * 4, _oid("twin"): "fedcba9876" * 4}
    made = {
        item.path: rewrite.text(item, named)
        for item in history.sightings
        if item.oid in rewrite.quotes
    }
    assert made["notes.md"] == (
        "built at `fedcba9`\nABCDEF012 a%2Fabcdef012 a%252fabcdef012\n"
        "\\u002fabcdef012 \\x2Fabcdef012\n"
    )
    assert made["sizes.toml"] == f'size = {decimal}\nat = "abcdef012"\n'


def test_a_quote_that_a_retired_object_shares_is_ambiguous() -> None:
    """The second object need not be rewritten itself."""
    history = _history(
        ("blob", "host", f"see {H1} and {_oid('twin')[:8]}\n", ""),
        ("tree", "t1", "", "host"),
        ("commit", "twin", "docs: one\n", "t1"),
        ("commit", "twin2", "docs: retired\n", "t1"),
        ("blob", "notes", f"after {_oid('twin')[:8]}\n", ""),
        ("tree", "t2", "", "notes"),
        ("commit", "c1", "docs: note\n", "t2 twin"),
    )

    assert "rebuild_quote_ambiguous" in _plan(history, "c1").gaps


def test_two_quotes_in_one_cycle_refuse() -> None:
    """Which of the two is the accident cannot be told."""
    history = _history(
        ("commit", "c1", f"docs: {_oid('c2')[:9]} {H1}\n", ""),
        ("commit", "c2", f"docs: {_oid('c1')[:9]}\n", ""),
    )

    with pytest.raises(OutcomeError, match="rebuild_quote_cycle"):
        _plan(history, "c1", "c2")


@pytest.mark.parametrize(
    ("text", "gap"),
    [
        (f"\0{H1}", "rebuild_binary_item"),
        (f"see {H1} and {_oid('twin')[:8]}\n", "rebuild_quote_ambiguous"),
    ],
)
def test_what_a_rewrite_cannot_tell_refuses(text: str, gap: str) -> None:
    """An item in a binary file, and a token that two objects share when one is rewritten."""
    history = _history(
        ("blob", "host", text, ""),
        ("blob", "other", f"see {H1}\n", ""),
        ("tree", "t1", "", "other"),
        ("commit", "twin", "docs: one\n", "t1"),
        ("commit", "twin2", "docs: two\n", "t1"),
        ("tree", "t2", "", "host"),
        ("commit", "c1", "docs: hold it\n", "t2 twin twin2"),
    )

    assert _plan(history, "c1").gaps == (gap,)


def test_the_transform_keeps_a_retained_prefix_and_drops_declared_message_items() -> None:
    """The host before a retained prefix is replaced; the prefix's bytes and the rest stay."""
    trailer, closing = f"Co-Authored-By: Bot <bot@{H1}>", "Generated with a tool"
    text = f"jobs https://{H1}/api/v4/projects/7/jobs\n\n{closing}\n\n{trailer}\n"
    feed = Feed.of(hosts=[H1], retain=["api/v4/projects"], trailers=[trailer], paragraphs=[closing])

    rebuilt = transformed(Sighting("c1", "c1", "", text, (trailer,), closing), feed, KEY, {})

    assert rebuilt == f"jobs https://{marker(KEY, 'host', H1)}/api/v4/projects/7/jobs\n"
    assert transformed(Sighting("c2", "c2", "", f"ssh git@{H1}:x/y\n"), feed, KEY, {}) is None


BOT, KEPT, TOOL = (
    "Co-Authored-By: Bot <bot@example.com>",
    "Signed-off-by: A <a@x.example>",
    "By a tool",
)
CITED = f"Note: {TOOL}, reviewed"


@pytest.mark.parametrize(
    ("text", "trailers", "closing", "rebuilt"),
    [
        (f"fix: a\n\nBody\n\n{TOOL}\n", (), TOOL, "fix: a\n\nBody\n"),
        (f"fix: a\n\n{TOOL}\nmore\n \n\n", (), f"{TOOL}\nmore", "fix: a\n"),
        (f"fix: a\n\nBody\n\n{BOT}\n", (BOT,), "Body", "fix: a\n\nBody\n"),
        (f"fix: a\n\n\n{TOOL}\n\n{BOT}", (BOT,), TOOL, "fix: a\n"),
        (f"fix: a\n\n{TOOL}\n\n{KEPT}\n", (KEPT,), TOOL, f"fix: a\n\n{KEPT}\n"),
        (f"fix: a\n\n{BOT}\n{KEPT}\n", (BOT, KEPT), "fix: a", f"fix: a\n\n{KEPT}\n"),
        (f"fix: a\n\n{BOT}\n{BOT}\n{KEPT}\n", (BOT, KEPT), "fix: a", f"fix: a\n\n{KEPT}\n"),
        (f"fix: a\n\n{KEPT}\n{BOT}\n", (KEPT, BOT), "fix: a", f"fix: a\n\n{KEPT}\n"),
        (f"fix: a\n\n{TOOL}\n\n{CITED}\n", (CITED,), TOOL, f"fix: a\n\n{CITED}\n"),
        (
            f"fix: a\n\n{TOOL}\n\n{TOOL}\n{KEPT}\n",
            (TOOL, KEPT),
            TOOL,
            f"fix: a\n\n{TOOL}\n{KEPT}\n",
        ),
        ("fix: a\n\nBody\n\n\n", (), "Body", "fix: a\n\nBody\n\n\n"),
        (f"{TOOL}\n", (), TOOL, ""),
    ],
    ids=[
        "paragraph-last",
        "blanks-after-it",
        "trailer-last",
        "both-last",
        "paragraph-before-kept",
        "trailer-before-kept",
        "two-before-kept",
        "trailer-after-kept",
        "kept-trailer-cites-it",
        "kept-trailer-equals-it",
        "nothing-declared",
        "nothing-else",
    ],
)
def test_a_removed_item_takes_the_blank_lines_that_only_it_needed(
    text: str, trailers: tuple[str, ...], closing: str, rebuilt: str
) -> None:
    """The space above an item goes unless a kept line directly below still needs it."""
    feed = Feed.of(trailers=[BOT], paragraphs=[TOOL, f"{TOOL}\nmore"])

    sighting = Sighting("c1", "c1", "", text, trailers, closing)
    assert transformed(sighting, feed, KEY, {}) == rebuilt
