"""A keyless reader pairs a marker line with the removed line it reproduces."""

import hashlib

import pytest

from ethos.repository.paradigm.peer_identity import VERSION
from ethos.repository.paradigm.peer_identity import Feed
from ethos.repository.paradigm.peer_identity import alignment
from ethos.repository.paradigm.peer_identity import malformed_markers
from ethos.repository.paradigm.peer_identity import marker
from ethos.repository.paradigm.peer_identity import numbering
from ethos.repository.paradigm.peer_identity import read_key
from ethos.repository.paradigm.peer_identity import redact_text
from ethos.repository.paradigm.peer_identity import unkeyed

KEY = read_key("ab" * 32)
H1 = "forge.example.invalid"
F1 = "team/infra/tools"
FEED = Feed.of(hosts=[H1], ports=[8443, 2222], paths=[F1], ids=[123456789])
LINES = [
    f"clone https://user@{H1}:8443/{F1}.git into place",
    f"origin git@{H1}:{F1}.git",
    f"see {H1} and project 123456789 on port 2222",
    f"cache under projects/123456789/jobs and {F1}",
    f"see {H1} on port \uff12\uff12\uff12\uff12",
]


@pytest.mark.parametrize("original", LINES)
def test_every_redacted_line_pairs_with_its_original(original: str) -> None:
    """What the verb writes, the keyless reader pairs, span for span."""
    redacted = redact_text(original, FEED, KEY, numbering(KEY, FEED, original))
    spans = alignment(original, redacted)
    assert spans is not None
    assert all(H1 in span or F1 in span for span in spans)


@pytest.mark.parametrize(
    ("removed", "added"),
    [
        (f"clone https://{H1}/{F1}", f"fetch https://{marker(KEY, 'prefix', H1, '', F1)}"),
        (f"see {H1} now", f"see {marker(KEY, 'host', H1)} later"),
        ("see a host name here", f"see {marker(KEY, 'host', H1)} here"),
        ("at 12:34:56 now", f"at {marker(KEY, 'host', H1)} now"),
        ("project 123456789 x", f"project 12 x {marker(KEY, 'host', H1)}"),
        ("no marker here", "no marker here"),
        (f"{H1}/{F1}|" * 60, f"{marker(KEY, 'prefix', H1, '', F1)}|" * 59 + "other"),
        (f"{H1}/x/" * 30, f"{marker(KEY, 'host', H1)}/x/" * 29 + "other"),
    ],
)
def test_a_line_that_is_not_a_reproduction_does_not_pair(removed: str, added: str) -> None:
    """Changed literals, a span with spaces, an out-of-range number or no marker do not pair.

    A long row that almost pairs is refused at once, however many ways its spans could split.
    """
    assert alignment(removed, added) is None


@pytest.mark.parametrize("port", ["", "8443"])
@pytest.mark.parametrize("host", [H1, "2001:db8::12"])
def test_a_marker_without_a_key_is_unkeyed_and_a_broken_one_is_malformed(
    host: str, port: str
) -> None:
    """A plain digest of the pre-image is unkeyed; a token that ends like a marker is malformed."""
    fields, span = (VERSION, "host", host, port, ""), f"{host}:{port}" if port else host
    image = "\0".join(fields).encode()
    digest = hashlib.sha256(image).hexdigest()
    plain = f"{digest[:32]}.{digest[32:]}.private-peer.invalid"
    assert alignment(f"at {span} now", f"at {plain} now") == (span,)
    assert unkeyed(plain, span)
    assert not unkeyed(marker(KEY, "host", host, port), span)
    assert malformed_markers(f"x {digest[:31]}.{digest[32:]}.private-peer.invalid y") == 1
    assert malformed_markers(f"x {plain} y") == 0


@pytest.mark.parametrize(
    ("line", "count"),
    [
        ("the marker `<hex32>.<hex32>.private-peer.invalid` names its form", 0),
        ("`<32 lowercase hex>.<32 lowercase hex>.private-peer.invalid`", 0),
        ("every marker ends in .private-peer.invalid, a reserved name", 0),
        (marker(KEY, "host", H1)[:65].upper() + ".private-peer.invalid", 1),
        ("0" + marker(KEY, "host", H1), 1),
    ],
)
def test_only_a_run_of_hexadecimal_labels_can_be_a_malformed_marker(line: str, count: int) -> None:
    """A placeholder or a bare suffix describes a marker; an uppercase or long label breaks one."""
    assert malformed_markers(line) == count


@pytest.mark.parametrize("span", ["team%2Finfra%2Ftools", "team%2finfra%2ftools.git", f"{F1}!42"])
def test_a_marker_pairs_over_an_encoded_path_or_a_citation(span: str) -> None:
    """A marker may stand over a percent-encoded path or a merge-request citation, keyed or not."""
    path = span.replace("%2F", "/").replace("%2f", "/")
    keyed = marker(KEY, "path", path=path)
    assert alignment(f"see {span} here", f"see {keyed} here") == (span,)
    image = "\0".join((VERSION, "path", "", "", path.removesuffix(".git").lower())).encode()
    digest = hashlib.sha256(image).hexdigest()
    assert unkeyed(f"{digest[:32]}.{digest[32:]}.private-peer.invalid", span)
    assert not unkeyed(keyed, span)
