"""Rebuild readiness reports by count and fixed gap and refuses what an apply could not carry."""

import json
import os
import subprocess
from types import SimpleNamespace
from typing import TYPE_CHECKING

import pytest

import ethos.adapters.repo.commit.rebuild.readiness as readiness
from ethos.contracts.codes.gaps import gap_code
from ethos.contracts.codes.gaps import registered
from ethos.contracts.outcome import refusal
from ethos.repository.paradigm.peer_identity import marker_image
from ethos.repository.paradigm.peer_identity import rebuild_image
from tests.support.governed_repository import commit_fixture_file
from tests.support.governed_repository import git
from tests.support.private_addresses import ipv4
from tests.support.rebuild import F1
from tests.support.rebuild import H1
from tests.support.rebuild import KEY_TEXT
from tests.support.rebuild import MAIN
from tests.support.rebuild import RECORD
from tests.support.rebuild import decimal_commit
from tests.support.rebuild import digest
from tests.support.rebuild import entry
from tests.support.rebuild import land_record
from tests.support.rebuild import peer_history
from tests.support.rebuild import record
from tests.support.rebuild import twin_commit

if TYPE_CHECKING:
    from pathlib import Path

RETAINED = f"jobs https://{H1}/api/v4/projects/7/jobs\n"
NOTE = "openspec/changes/history-rebuild-map/notes.md"
EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"


def _keyed(oid: str) -> str:
    return f'{{ digest = "{digest(rebuild_image("oid", oid))}" }}'


def _quoted(oid: str) -> str:
    """A prefix of `oid` that holds a hex letter, so a quote is never read as a decimal number."""
    return next(oid[:at] for at in range(7, len(oid) + 1) if not oid[:at].isdigit())


def _commit_tree_probe(github: Path) -> str:
    """Commit an empty tree on the bare peer; name the ambient Git state when it refuses.

    Diagnostic: a proof run reports exit 128 here while the same call passes outside it.
    The failure prints the command's own stderr and every ambient GIT_ variable so the
    cause is read rather than guessed. Remove once the cause is understood.
    """
    try:
        return git(
            github,
            "-c",
            "commit.gpgsign=false",
            "-c",
            "user.name=P",
            "-c",
            "user.email=p@example.com",
            "commit-tree",
            EMPTY_TREE,
            "-m",
            "x",
        )
    except subprocess.CalledProcessError as refused:
        ambient = {key: value for key, value in os.environ.items() if key.startswith("GIT_")}
        pytest.fail(
            f"commit-tree refused with exit {refused.returncode}: "
            f"stdout={refused.stdout!r} stderr={refused.stderr!r} ambient={ambient!r}",
            pytrace=False,
        )
        raise


def _declared(ref: str, disposition: str, oid: str, gitlab: str = '"absent"') -> str:
    peers = f'{{ gitlab = {gitlab}, github = "absent" }}'
    return (
        f'\n[refs."{ref}"]\ndisposition = "{disposition}"\nold = {_keyed(oid)}\npeers = {peers}\n'
    )


def _land(repo: Path, origin: str, *, push: bool = True, refs: str = "", **edits: str) -> str:
    """Land the record over `origin`, hold main at the accepted head and publish both to gitlab."""
    fields = {
        "dev": '{ gitlab = "old", github = "absent" }',
        "hosts": entry(marker_image("host", H1), origin, count=2),
        "retain": '"api/v4/projects"',
        "refs": MAIN + refs,
    } | edits
    message = f"docs: declare the rebuild after {_quoted(origin)}"
    old = land_record(repo, record(origin, **fields), message)
    git(repo, "branch", "-f", "main", old)
    if push:
        git(repo, "push", "-q", "--no-verify", "gitlab", "dev", "main")
    return old


def _read(repo: Path) -> dict[str, object]:
    report = readiness.rebuild_readiness(repo, record=RECORD, key=KEY_TEXT)
    assert [gap for gap in report["required_gaps"] if not registered(gap_code(gap))] == []
    return report


def test_readiness_reports_by_count_and_index_and_writes_nothing(tmp_path: Path) -> None:
    """Counts by entry, retained totals, quotes by kind and review heads; keyed names resolve."""
    repo, base = peer_history(tmp_path, extra=RETAINED, bare=True)
    root = git(repo, "rev-list", "--max-parents=0", "HEAD")
    git(repo, "tag", "v0", root)
    git(repo, "push", "-q", "--no-verify", "gitlab", "v0", f"{base}:refs/merge-requests/1/head")
    github = tmp_path / "github.git"
    stray = _commit_tree_probe(github)
    git(github, "update-ref", "refs/pull/2/head", stray)
    tag = _declared("refs/tags/v0", "retire", root, gitlab=_keyed(root))
    _land(repo, base, refs=tag, base=_keyed(base))
    before = (git(repo, "for-each-ref"), git(repo, "status", "--porcelain"))

    report = _read(repo)

    assert (report["state"], report["required_gaps"]) == ("ready_to_rebuild", []), report
    assert report["counts"] == {"spans": [1], "hosts": [2], "paths": [1]}
    assert report["retained"] == [1]
    assert report["quoted_ids"] == {"commit": {"commit": 1}}
    assert (report["accidental_quotes"], report["decimal_ids"]) == (0, [])
    assert report["review_refs"] == {
        "gitlab": {"affected": 1, "unknown": 0},
        "github": {"affected": 0, "unknown": 1},
    }
    assert (git(repo, "for-each-ref"), git(repo, "status", "--porcelain")) == before
    assert not any(value in json.dumps(report) for value in (H1, F1, "api/v4"))


def test_a_base_whose_ten_leading_digits_are_decimal_is_still_quoted(tmp_path: Path) -> None:
    """A landing message quotes the base by a prefix with a hex letter, never as a decimal ID."""
    repo, _base = peer_history(tmp_path, extra=RETAINED, bare=True)
    base = decimal_commit(repo, digits=10, signed=True)
    _land(repo, base)

    report = _read(repo)

    assert (report["state"], report["required_gaps"]) == ("ready_to_rebuild", []), report
    assert report["quoted_ids"] == {"commit": {"commit": 1}}
    assert report["decimal_ids"] == []


def _case(repo: Path, base: str, case: str) -> dict[str, str]:
    """Change the repository or the record so that exactly one refusal applies."""
    root = git(repo, "rev-list", "--max-parents=0", "HEAD")
    note = {
        "span": f"clone https://{H1}:8443/{F1}\n",
        "after-host": f"ssh git@{H1}:other/x\n",
        "feed": "mirror old.example.invalid\n",
        "id": "CI_PROJECT_ID=123456789 and projects/123456789\n",
    }
    if case in note:
        noted = commit_fixture_file(repo, NOTE, note[case], "docs: note the peer")
    if case == "feed":
        git(repo, "config", "--add", "remote.gitlab.forgeFormer", "host=old.example.invalid")
    if case == "id":
        image = rebuild_image("id", "id.ci-project-id", "123456789")
        witness = f'{{ object = "{noted}", path = "{NOTE}", n = 1 }}'
        named = f'contexts = ["id.ci-project-id"], digests = ["{digest(image)}"], count = 1'
        ids = f"{{ {named}, witness = {witness} }}"
        return {"ids": ids}
    if case == "header":
        git(repo, "commit", "-q", "--allow-empty", "--author", f"Bot <bot@{H1}>", "-m", "chore: x")
    if case == "tagger":
        tagged = f"object {root}\ntype commit\ntag v0\ntagger Bot <bot@{H1}> 0 +0000\n\nrelease\n"
        made = subprocess.run(
            ("git", "mktag"), check=True, cwd=repo, input=tagged, capture_output=True, text=True
        )
        git(repo, "update-ref", "refs/tags/v0", made.stdout.strip())
    if case == "tree-name":
        commit_fixture_file(
            repo, f"openspec/changes/history-rebuild-map/{H1}/x.md", "x\n", "docs: x"
        )
    if case == "binary":
        commit_fixture_file(repo, NOTE, f"\0{H1}", "docs: hold bytes")
    if case in {"ref", "keep-unpublishable"}:
        git(repo, "branch", "topic", root)
    if case == "keep-quotes":
        quoted = git(
            repo, "commit-tree", EMPTY_TREE, "-p", root, "-m", f"docs: after {_quoted(base)}"
        )
        git(repo, "branch", "topic", quoted)
    if case in {"keep-affected", "private", "untransformable"}:
        message = {"private": f"release {ipv4(10, 0, 0, 1)}", "untransformable": note["after-host"]}
        git(repo, "tag", "-a", "v0", "-m", message.get(case, "release"), base)
    if case in {"keep-own-message", "retag-target"}:
        git(repo, "tag", "-a", "v0", "-m", f"release {F1}", root)
    if case == "retag-of-tag":
        git(repo, "tag", "-a", "v1", "-m", "release", base)
        git(repo, "tag", "-a", "v0", "-m", "again", "v1")
    if case in {"notes", "lightweight"}:
        git(repo, *("notes", "add", "-m", "x", base) if case == "notes" else ("tag", "v0", base))
    declared = {
        "tagger": ("refs/tags/v0", "retire"),
        "keep-unpublishable": ("refs/heads/topic", "keep"),
        "keep-quotes": ("refs/heads/topic", "keep"),
        "keep-affected": ("refs/tags/v0", "keep"),
        "keep-own-message": ("refs/tags/v0", "keep"),
        "retag-target": ("refs/tags/v0", "retag"),
        "private": ("refs/tags/v0", "retag"),
        "untransformable": ("refs/tags/v0", "retag"),
        "retag-of-tag": ("refs/tags/v0", "retag"),
        "notes": ("refs/notes/commits", "keep"),
        "lightweight": ("refs/tags/v0", "retag"),
    }
    if case not in declared:
        return {}
    ref, disposition = declared[case]
    extra = (
        _declared("refs/tags/v1", "retire", git(repo, "rev-parse", "v1"))
        if case == "retag-of-tag"
        else ""
    )
    return {"refs": _declared(ref, disposition, git(repo, "rev-parse", ref)) + extra}


@pytest.mark.parametrize(
    ("case", "gap"),
    [
        ("span", "rebuild_undeclared:span"),
        ("after-host", "rebuild_undeclared_after_host"),
        ("feed", "rebuild_feed_uncovered:host"),
        ("id", "rebuild_undeclared:id"),
        ("header", "rebuild_header_item"),
        ("tagger", "rebuild_header_item"),
        ("tree-name", "rebuild_tree_name_item"),
        ("binary", "rebuild_binary_item"),
        ("ref", "rebuild_ref_undeclared:refs/heads/topic"),
        ("peer", "rebuild_peer_state:refs/heads/dev:gitlab"),
        ("main", "rebuild_main_not_dev"),
        ("keep-affected", "rebuild_keep_affected:refs/tags/v0"),
        ("keep-own-message", "rebuild_keep_affected:refs/tags/v0"),
        ("keep-quotes", "rebuild_keep_affected:refs/heads/topic"),
        ("keep-unpublishable", "rebuild_keep_unpublishable:refs/heads/topic"),
        ("retag-target", "rebuild_retag_target_unaffected:refs/tags/v0:retire"),
        ("retag-of-tag", "rebuild_retag_of_tag:refs/tags/v0:retire"),
        ("notes", "rebuild_disposition_refused:refs/notes/commits"),
        ("lightweight", "rebuild_disposition_refused:refs/tags/v0"),
        ("private", "rebuild_tag_message_private:refs/tags/v0"),
        ("untransformable", "rebuild_undeclared_after_host"),
    ],
)
def test_readiness_refuses_what_an_apply_could_not_carry(
    tmp_path: Path, case: str, gap: str
) -> None:
    """Each refusal is a fixed gap that names a ref or a form, never a value."""
    repo, base = peer_history(tmp_path, extra=RETAINED, bare=True)
    edits = _case(repo, base, case)
    old = _land(repo, base, push=case != "peer", **edits)
    if case == "main":
        git(repo, "branch", "-f", "main", base)

    report = _read(repo)

    assert gap in report["required_gaps"], report["required_gaps"]
    assert report["state"] == "blocked"
    assert old in str(report["head"])
    assert not any(value in json.dumps(report) for value in (H1, F1, "123456789"))


def test_a_one_segment_path_binds_only_after_its_declared_host(tmp_path: Path) -> None:
    """A typed span of a host, its port and one segment covers that prefix and no other word."""
    repo, base = peer_history(
        tmp_path, extra=RETAINED + f"clone https://{H1}:8443/v1 and v1 alone\n", bare=True
    )
    trail = entry(marker_image("prefix", H1, "8443", "v1"), base)
    spans = f"{entry(marker_image('prefix', H1, '', F1), base)}, {trail}"
    _land(repo, base, spans=spans)

    report = _read(repo)

    assert (report["state"], report["required_gaps"]) == ("ready_to_rebuild", []), report
    assert report["counts"]["spans"] == [1, 1]


def test_a_retain_prefix_that_starts_with_a_declared_trail_refuses(tmp_path: Path) -> None:
    """A host-bound one-segment path is replaced first, so no retain prefix may start with it."""
    repo, base = peer_history(tmp_path, extra=f"clone https://{H1}:8443/v1/api/x\n", bare=True)
    trail = entry(marker_image("prefix", H1, "8443", "v1"), base)
    spans = f"{entry(marker_image('prefix', H1, '', F1), base)}, {trail}"
    hosts = entry(marker_image("host", H1), base, count=1)
    _land(repo, base, spans=spans, hosts=hosts, retain='"v1/api"')

    report = _read(repo)

    assert (report["state"], report["required_gaps"]) == ("blocked", ["rebuild_retain_declared:0"])


def test_readiness_passes_what_only_resembles_a_hindrance(tmp_path: Path) -> None:
    """Nothing is refused, or named by its path, for a likeness.

    A file keyed by two original IDs keeps both keys; a line may hold a number beside the whole ID;
    a kept lock file's number is no quote; two strings of a binary file are no address; and a
    trailer that goes with its retired branch needs no removal.
    """
    repo, base = peer_history(tmp_path, extra=RETAINED, bare=True)
    named = decimal_commit(repo)
    root, short = git(repo, "rev-list", "--max-parents=0", "HEAD"), named[:7]
    change, trailer = NOTE.rpartition("/")[0], "Co-authored-by: Bot <bot@example.com>"
    commit_fixture_file(repo, f"{change}/ids.json", json.dumps({base: 1, named: 2}), "docs: map")
    held = commit_fixture_file(repo, f"{change}/sizes.csv", f"{short},{named}\n", "docs: list")
    commit_fixture_file(repo, f"{change}/program", "ELF user@\0cache." + "local\0", "docs: build")
    git(repo, "commit", "-q", "--allow-empty", "-m", f"docs: x\n\n{trailer}")
    trailers = entry(rebuild_image("trailer", trailer), git(repo, "rev-parse", "HEAD"), path="")
    git(repo, "checkout", "-q", "-b", "proposal/kept", root)
    kept = commit_fixture_file(repo, "uv.lock", f"size = {short}\n", "chore: lock")
    early = f"docs: y\n\n{trailer}\n\nSigned-off-by: One <o@example.org>"
    retired = git(repo, "commit-tree", "-S", f"{root}^{{tree}}", "-p", root, "-m", early)
    git(repo, "branch", "topic", retired)
    git(repo, "checkout", "-q", "dev")
    refs = _declared("refs/heads/proposal/kept", "keep", kept)
    refs += _declared("refs/heads/topic", "retire", retired)
    _land(repo, base, refs=refs, trailers=trailers)

    report = _read(repo)

    assert (report["state"], report["required_gaps"]) == ("ready_to_rebuild", [])
    assert report["decimal_ids"] == [{"id": short, "kept": True, "texts": 1, "object": held}]


def _gaps(repo: Path) -> list[str]:
    found = _read(repo)["required_gaps"]
    assert isinstance(found, list)
    return found


def _raw_object(repo: Path, base: str, case: str) -> dict[str, str]:
    """Write a tag or a commit that Git reads and no command of today makes."""
    name = f"build-{base[:10]}" if case == "tag-name" else "v0"
    tagger = "tagger One <one@example.com> 0 +0000\n" if case == "tag-name" else ""
    kind, raw = "tag", f"object {base}\ntype commit\ntag {name}\n{tagger}\nrelease\n".encode()
    if case == "zero-byte":
        tree = git(repo, "rev-parse", "HEAD^{tree}")
        by = "One <one@example.com> 0 +0000"
        header = f"tree {tree}\nparent {base}\nauthor {by}\ncommitter {by}"
        kind, raw = "commit", f"{header}\n\ndocs: a\0b\n".encode()
    literal = ("git", "hash-object", "-t", kind, "--literally", "-w", "--stdin")
    made = subprocess.run(literal, check=True, cwd=repo, input=raw, capture_output=True)
    oid = made.stdout.decode().strip()
    if kind == "commit":
        git(repo, "reset", "-q", "--soft", oid)
        return {}
    git(repo, "update-ref", f"refs/tags/{name}", oid)
    return {"refs": _declared(f"refs/tags/{name}", "retag", oid)}


def _left(repo: Path, base: str, case: str) -> dict[str, str]:
    """Add one thing that the rewrite would leave in what publishes, or could not write."""
    change = "openspec/changes/history-rebuild-map"
    address = ipv4(10, 0, 0, 7)
    root = git(repo, "rev-list", "--max-parents=0", "HEAD")
    named = {
        "private-path": f"{change}/{address}.spec.md",
        "path-over-directories": f"{change}/{F1}/x.md",
        "path-quote": f"{change}/{base}.md",
    }
    if case in named:
        commit_fixture_file(repo, named[case], "x\n", "docs: x")
    if case == "private-author":
        author = f"Bot <bot@{address}>"
        git(repo, "commit", "-q", "--allow-empty", "--author", author, "-m", "chore: x")
    if case == "private-kept":
        kept = git(repo, "commit-tree", f"{root}^{{tree}}", "-p", root, "-m", f"docs: {address}")
        git(repo, "branch", "proposal/kept", kept)
        return {"refs": _declared("refs/heads/proposal/kept", "keep", kept)}
    if case == "gitlink":
        git(repo, "update-index", "--add", "--cacheinfo", f"160000,{base},{change}/nested")
        git(repo, "commit", "-q", "-m", "chore: nest")
    if case == "mode":
        rows = git(repo, "cat-file", "-p", "HEAD:docs").split()
        raw = f"100664 {rows[3]}\0".encode() + bytes.fromhex(rows[2])
        literal = ("git", "hash-object", "-t", "tree", "--literally", "-w", "--stdin")
        made = subprocess.run(literal, check=True, cwd=repo, input=raw, capture_output=True)
        tree = made.stdout.decode().strip()
        git(repo, "reset", "-q", "--soft", git(repo, "commit-tree", tree, "-p", "HEAD", "-m", "x"))
    if case == "utf-16":
        (repo / change).mkdir(parents=True)
        (repo / change / "notes.md").write_bytes(f"see {H1}\n".encode("utf-16-le"))
        git(repo, "add", change)
        git(repo, "commit", "-q", "-m", "docs: encode")
    if case == "alternates":
        (repo / ".git/objects/info").mkdir(exist_ok=True)
        other = repo.parent / "github.git/objects"
        (repo / ".git/objects/info/alternates").write_text(f"{other}\n")
    if case in {"folded-trailer", "early-trailer"}:
        named = "Co-authored-by: Bot <bot@example.com>"
        body = f"chore: x\n\n{named}\n"
        if case == "folded-trailer":
            git(repo, "commit", "-q", "--allow-empty", "-m", body.replace(" <", "\n <"))
        else:
            git(
                repo, "commit", "-q", "--allow-empty", "-m", f"{body}\nSigned-off-by: One <o@x.org>"
            )
            git(repo, "commit", "-q", "--allow-empty", "-m", body)
        image = rebuild_image("trailer", named)
        return {"trailers": entry(image, git(repo, "rev-parse", "HEAD"), path="")}
    if case in {"tag-name", "tag-without-tagger", "zero-byte"}:
        return _raw_object(repo, base, case)
    if case == "kept-unresolved":
        return {"refs": _declared("refs/heads/proposal/gone", "keep", base)}
    return {"expires": "2020-01-01T00:00:00Z"} if case == "expired" else {}


@pytest.mark.parametrize(
    ("case", "gap"),
    [
        ("expired", "rebuild_record_expired"),
        ("kept-unresolved", "rebuild_original_unresolved:refs/heads/proposal/gone"),
        ("private-path", "rebuild_private_address"),
        ("private-author", "rebuild_private_address"),
        ("private-kept", "rebuild_private_address"),
        ("path-over-directories", "rebuild_tree_name_item"),
        ("path-quote", "rebuild_path_quote"),
        ("gitlink", "rebuild_gitlink_original"),
        ("mode", "rebuild_tree_mode"),
        ("utf-16", "rebuild_binary_item"),
        ("alternates", "rebuild_history_hidden:alternates"),
        ("folded-trailer", "rebuild_item_left"),
        ("early-trailer", "rebuild_trailer_outside_block"),
        ("tag-name", "rebuild_tag_name_quote:build-"),
        ("tag-without-tagger", "rebuild_object_unwritable"),
        ("zero-byte", "rebuild_object_unwritable"),
    ],
)
def test_readiness_refuses_what_a_rebuild_would_leave_behind(
    tmp_path: Path, case: str, gap: str
) -> None:
    """Nothing that a rewrite passes over may keep an item, an address or an original's ID."""
    repo, base = peer_history(tmp_path, extra=RETAINED, bare=True)
    edits = _left(repo, base, case)
    _land(repo, base, **edits)

    assert any(found.startswith(gap) for found in _gaps(repo)), _gaps(repo)


@pytest.mark.parametrize(
    "case", ["shallow", "grafts", "worktree", "private", "unread", "stray", "ethos", "embedded"]
)
def test_readiness_refuses_history_and_peers_it_cannot_see_whole(tmp_path: Path, case: str) -> None:
    """Hidden history, an unread peer, its undeclared refs and a tag inside a merge refuse."""
    repo, base = peer_history(tmp_path, extra=RETAINED, bare=True)
    if case == "embedded":
        side = git(repo, "commit-tree", "-S", "HEAD^{tree}", "-p", base, "-m", "docs: aside")
        git(repo, "tag", "-s", "part", "-m", "one part", side)
        git(repo, "merge", "-q", "--no-ff", "-m", "docs: take the part", "part")
        assert "\nmergetag " in git(repo, "cat-file", "commit", "HEAD")
    old = _land(repo, base)
    common = tmp_path / "repo/.git"
    if case in {"shallow", "grafts"}:
        (common / "info").mkdir(exist_ok=True)
        (common / ("shallow" if case == "shallow" else "info/grafts")).write_text(f"{old}\n")
    if case == "worktree":
        git(repo, "worktree", "add", "-q", "--detach", str(tmp_path / "detached"), old)
    if case == "private":
        git(repo, "worktree", "add", "-q", "-b", "side", str(tmp_path / "side"), old)
        git(tmp_path / "side", "update-ref", "refs/worktree/held", old)
    if case == "unread":
        git(repo, "remote", "set-url", "gitlab", str(tmp_path / "absent.git"))
    if case in {"stray", "ethos"}:
        ref = "refs/heads/stray" if case == "stray" else "refs/ethos/attestations-set"
        git(repo, "push", "-q", "--no-verify", "gitlab", f"{base}:{ref}")

    gap = {
        "shallow": "rebuild_history_hidden:shallow",
        "grafts": "rebuild_history_hidden:grafts",
        "worktree": "rebuild_history_hidden:worktree",
        "private": "rebuild_history_hidden:worktree",
        "unread": "rebuild_peer_unread:gitlab",
        "stray": "rebuild_peer_ref_undeclared:gitlab:refs/heads/stray",
        "ethos": "rebuild_peer_ethos_ref:gitlab",
        "embedded": "rebuild_mergetag_embedded",
    }[case]
    assert any(found.startswith(gap) for found in _gaps(repo)), _gaps(repo)


def test_a_retag_without_a_release_record_is_admitted_on_its_record(tmp_path: Path) -> None:
    """A record's own retag declaration authorizes re-creating a tag that has no release record."""
    repo, base = peer_history(tmp_path, extra=RETAINED, bare=True)
    git(repo, "tag", "-a", "v0", "-m", "release", base)
    _land(repo, base, refs=_declared("refs/tags/v0", "retag", git(repo, "rev-parse", "v0")))

    report = _read(repo)

    assert (report["state"], report["required_gaps"]) == ("ready_to_rebuild", []), report


@pytest.mark.parametrize(
    ("case", "gaps"),
    [
        ("qualified", []),
        ("moved", ["rebuild_retag_unqualified:refs/tags/v0"]),
        ("maintenance", ["rebuild_retag_maintenance:refs/tags/v0:retire"]),
        ("refused", ["rebuild_retag_record_refused:refs/tags/v0:release_tag_source_untrusted"]),
        (
            "unverifiable",
            ["rebuild_retag_record_refused:refs/tags/v0:git_effect_recovery_unproven"],
        ),
        ("defect", ["rebuild_retag_record_refused:refs/tags/v0:ValueError"]),
    ],
)
def test_a_retag_maps_its_original_release_record_to_its_qualification(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, case: str, gaps: list[str]
) -> None:
    """Readiness reads the head, proof and base of the record that `release_provenance` returns.

    The record here is a stand-in, not validated: `release_provenance` validates a real one, and the
    release tests cover it. It admits a record without a maintenance base only on its tag's commit,
    so a moved head is a defensive branch that a stand-in alone reaches. A record the reader refuses
    is not an absent one: its own refusal is the gap, under this tag's ref.
    """
    repo, base = peer_history(tmp_path, extra=RETAINED, bare=True)
    git(repo, "tag", "-a", "v0", "-m", "release", base)
    _land(repo, base, refs=_declared("refs/tags/v0", "retag", git(repo, "rev-parse", "v0")))
    request = {"release_request": {"base": "f" * 40 if case == "maintenance" else ""}}
    facts = {"head": base if case != "moved" else "e" * 40, "values": request}
    plan = SimpleNamespace(facts=facts, prior_attestations={"proof": {"id": "proof-1"}})

    def answer(*_args: object, **_kwargs: object) -> SimpleNamespace | None:
        if case == "refused":
            cause = "release_tag_source_untrusted"
            raise refusal(cause)
        if case == "defect":
            message = "a message that names v0-secret"
            raise ValueError(message)
        return None if case == "unverifiable" else plan

    monkeypatch.setattr(readiness, "release_provenance", answer)
    monkeypatch.setattr(
        readiness, "declares_effect", lambda *_args, **_kwargs: case == "unverifiable"
    )

    report = _read(repo)

    assert report["required_gaps"] == gaps
    assert "v0-secret" not in json.dumps(report)


def test_readiness_reports_merged_twins_and_writes_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Two originals that rebuild to one object are counted before any write."""
    repo, base = peer_history(tmp_path, extra=RETAINED, bare=True)
    twin = twin_commit(repo, monkeypatch)
    git(repo, "branch", "twin", twin)
    _land(repo, base, refs=_declared("refs/heads/twin", "rebuild", twin), base=_keyed(base))
    before = (git(repo, "for-each-ref"), git(repo, "status", "--porcelain"))

    report = _read(repo)

    assert (report["state"], report["required_gaps"]) == ("ready_to_rebuild", []), report
    assert report["merged_twins"] == 1
    assert (git(repo, "for-each-ref"), git(repo, "status", "--porcelain")) == before
