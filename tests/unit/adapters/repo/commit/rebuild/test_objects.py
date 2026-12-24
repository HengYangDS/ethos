"""The objects that a planned rewrite writes, over a real repository."""

from typing import TYPE_CHECKING

import pytest

import ethos.adapters.repo.commit.history as history_repair
from ethos.adapters.repo.commit.rebuild.objects import write_rewrite
from ethos.adapters.repo.commit.rebuild.originals import original_history
from ethos.adapters.repo.commit.rebuild.transform import plan_rewrite
from ethos.adapters.repo.trust_anchor.verification import verify_git_object_trust
from ethos.contracts.digest import text_sha256
from ethos.repository.paradigm.peer_identity import Feed
from ethos.repository.paradigm.peer_identity import marker
from ethos.repository.paradigm.peer_identity import occurrences
from ethos.repository.paradigm.peer_identity import redact_text
from tests.support.governed_repository import commit_fixture_file
from tests.support.governed_repository import git
from tests.support.rebuild import F1
from tests.support.rebuild import H1
from tests.support.rebuild import KEY
from tests.support.rebuild import PEER
from tests.support.rebuild import RECORD
from tests.support.rebuild import peer_history

if TYPE_CHECKING:
    from pathlib import Path

BOT = "Co-Authored-By: Bot <bot@example.com>"
FEED = Feed.of(hosts=[H1], paths=[F1], trailers=[BOT])


def _header(repo: Path, oid: str) -> dict[str, list[str]]:
    fields: dict[str, list[str]] = {}
    for line in git(repo, "cat-file", "-p", oid).split("\n\n")[0].splitlines():
        name, _space, value = line.partition(" ")
        if name:
            fields.setdefault(name, []).append(value)
    return fields


def test_every_link_quote_and_signature_is_final_and_a_second_run_signs_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A tag, a digest and a quote on a parallel line name new objects; identities stay."""
    repo, named = peer_history(tmp_path)
    root = git(repo, "rev-list", "--max-parents=0", "HEAD")
    git(repo, "tag", "-s", "v1", "-m", f"release of {H1}")
    tag = git(repo, "rev-parse", "v1")
    git(repo, "checkout", "-q", "-b", "side", root)
    quotes = f"{tag} is {named[:9]}, with {text_sha256(PEER)}\n"
    side = commit_fixture_file(repo, "docs/quotes.md", quotes, "docs: quote the other line")
    git(repo, "checkout", "-q", "dev")
    git(repo, "merge", "-q", "--no-ff", "-m", f"chore: merge the line\n\n{BOT}", "side")
    tip = git(repo, "rev-parse", "HEAD")
    refs = git(repo, "for-each-ref")

    history = original_history(repo, (tip, tag))
    held = {item.oid for item in occurrences(history.sightings, FEED)}
    rewrite = plan_rewrite(history, FEED, KEY, starts=[tip, tag], held=held, record_path=RECORD)
    names = write_rewrite(repo, history, rewrite)

    assert {tip, tag, named, side} <= set(names)
    assert root not in names
    assert git(repo, "for-each-ref") == refs
    for old in (tip, named, side):
        before, after = _header(repo, old), _header(repo, names[old])
        assert after["parent"] == [names.get(oid, oid) for oid in before["parent"]]
        assert after["tree"] == [names[before["tree"][0]]]
        assert (after["author"], after["committer"]) == (before["author"], before["committer"])
        assert verify_git_object_trust(repo, names[old], "commit")["verdict"] == "pass"
    before, after = _header(repo, tag), _header(repo, names[tag])
    assert after == before | {"object": [names[named]]}
    assert verify_git_object_trust(repo, names[tag], "annotated-tag")["verdict"] == "pass"
    text = marker(KEY, "host", H1)
    assert git(repo, "tag", "-l", "--format=%(contents:subject)", "v1") == f"release of {H1}"
    assert f"release of {text}" in git(repo, "cat-file", "-p", names[tag])
    peer = git(repo, "show", f"{names[tip]}:docs/peer.md") + "\n"
    assert peer == redact_text(PEER, FEED, KEY, {}) != PEER
    assert git(repo, "show", f"{names[tip]}:docs/quotes.md") == (
        f"{names[tag]} is {names[named][:9]}, with {text_sha256(peer)}"
    )
    assert git(repo, "log", "-1", "--format=%B", names[tip]) == "chore: merge the line"
    git(repo, "fsck", "--full", "--no-dangling", names[tip], names[tag])

    monkeypatch.setattr(
        history_repair, "create_signed_payload", lambda *_a, **_k: pytest.fail("signed again")
    )
    assert write_rewrite(repo, history, rewrite, recover=True) == names
