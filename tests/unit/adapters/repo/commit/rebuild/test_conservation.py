"""What a rebuild may change in a tree or a text, judged without its key."""

import pytest

from ethos.adapters.repo.commit.rebuild.conservation import require_conserved
from ethos.adapters.repo.commit.rebuild.conservation import value_types_differ
from ethos.adapters.repo.commit.rebuild.originals import History
from ethos.contracts.digest import text_sha256
from ethos.contracts.outcome import OutcomeError
from ethos.repository.paradigm.peer_identity import Sighting
from ethos.repository.paradigm.peer_identity import marker
from tests.support.rebuild import H1
from tests.support.rebuild import KEY

OLD, NEW = "c1" * 20, "d2" * 20
NAMED = marker(KEY, "host", H1)
TRAILER = "Co-authored-by: Bot <bot@example.com>"
MESSAGE = f"docs: start\n\nWhy.\n\n{TRAILER}\n"
NOTES = "port 2222 stays\nsee {} at tree%2F{}\nof {}\n"
BEFORE = {
    "message": MESSAGE,
    "peer.md": f"see {H1}\n",
    "notes.md": NOTES.format(H1, OLD[:9], text_sha256(f"see {H1}\n")),
}
AFTER = {
    "message": "docs: start\n\nWhy.\n\n",
    "peer.md": f"see {NAMED}\n",
    "notes.md": NOTES.format(NAMED, NEW[:9], text_sha256(f"see {NAMED}\n")),
}


def _history(commit: str, texts: dict[str, str], prefix: str, mode: str = "100644") -> History:
    """One commit whose tree holds each named text."""
    files = [name for name in texts if name != "message"]
    oids = {name: (prefix + str(at)) * 20 for at, name in enumerate(files)}
    tree = f"{prefix}f" * 20
    return History(
        [
            Sighting(commit, commit, "", texts["message"], (TRAILER,)),
            *(Sighting(oids[name], commit, name, texts[name]) for name in files),
        ],
        [commit],
        {commit: (tree,), tree: tuple(oids.values())},
        {commit: ""},
        {tree: tuple((mode, name, oids[name]) for name in files)},
    )


def _judge(after: dict[str, str], mode: str = "100644") -> None:
    made = _history(NEW, after, "b", mode)
    require_conserved(_history(OLD, BEFORE, "a"), made, {OLD: NEW})


def test_a_marker_a_mapped_id_a_followed_digest_and_a_dropped_trailer_conserve() -> None:
    """Everything a rebuild does to a text passes, and a number may take its keyed one."""
    _judge(AFTER)
    _judge(AFTER | {"notes.md": AFTER["notes.md"].replace("2222", "40022")})


@pytest.mark.parametrize(
    ("change", "gap"),
    [
        ({"message": "feat: another message\n"}, "rebuild_text_not_conserved"),
        ({"message": "docs: start\n\nWhy not.\n"}, "rebuild_text_not_conserved"),
        ({"message": f"docs: start\n\n{TRAILER}\n"}, "rebuild_text_not_conserved"),
        ({"message": "\n"}, "rebuild_text_not_conserved"),
        ({"notes.md": AFTER["notes.md"].replace("see", "saw")}, "rebuild_text_not_conserved"),
        ({"notes.md": AFTER["notes.md"] + "more\n"}, "rebuild_text_not_conserved"),
        ({"notes.md": AFTER["notes.md"].rstrip()}, "rebuild_text_not_conserved"),
        ({"planted.txt": "x\n"}, "rebuild_tree_not_conserved"),
        ({"mode": "100755"}, "rebuild_tree_not_conserved"),
    ],
)
def test_any_other_change_refuses(change: dict[str, str], gap: str) -> None:
    """A message, a line, an end of file, an entry or a mode that nothing declared."""
    texts = {name: text for name, text in change.items() if name != "mode"}
    with pytest.raises(OutcomeError, match=gap):
        _judge(AFTER | texts, change.get("mode", "100644"))


@pytest.mark.parametrize(
    ("before", "after"),
    [
        ("cache/{path}/{host}\n", "cache/{p}/{h}\n"),
        ("git@{host}:2222:{path}\n", "git@{a}:{p}\n"),
        ("open http://[{six}]/ now\n", "open http://[{x}]/ now\n"),
        ("rev: {old}\n", "rev: {new}\n"),
    ],
)
def test_items_that_touch_each_other_and_an_id_of_digits_conserve(before: str, after: str) -> None:
    """Which part of a line each marker covers is tried until the whole line fits."""
    six, digits = "2001:db8::12", "12" * 20
    host, path = "forge.example.invalid", "team/infra/tools"
    held = before.format(host=host, path=path, six=six, old=OLD[:9])
    keyed = {
        "h": marker(KEY, "host", host),
        "a": marker(KEY, "host", host, "2222"),
        "p": marker(KEY, "path", path=path),
        "x": marker(KEY, "host", six),
        "new": digits[:9],
    }
    made = _history(digits, {"message": "docs: x\n", "a.yaml": after.format(**keyed)}, "b")
    require_conserved(
        _history(OLD, {"message": "docs: x\n", "a.yaml": held}, "a"), made, {OLD: digits}
    )


@pytest.mark.parametrize(
    ("path", "before", "after", "differs"),
    [
        ("a.toml", "size = 12e45678\n", "size = ab345678\n", True),
        ("a.json", '{"at": 12e45}', '{"at": "x"}', True),
        ("a.yaml", "at: 12ab345\n", "at: 1234567\n", True),
        ("a.json", '{"12ab345": [1, "x"]}', '{"98cd765": [2, "y"]}', False),
        ("a.toml", "broken = \n", "also broken = \n", False),
        ("a.md", "size = 1\n", "size = x\n", False),
        ("a.yaml", "at: !!bool maybe\n", "at: x\n", False),
        ("a.YML", "at: x\n", "at: !!int ''\n", True),
    ],
)
def test_a_file_that_parsed_keeps_its_value_types(
    path: str, before: str, after: str, *, differs: bool
) -> None:
    """A mapped key is a name; a value that changes its type, or stops the parse, is not kept."""
    assert value_types_differ(path, before, after) is differs
