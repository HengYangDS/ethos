"""A whole history rebuild over a real repository with two local peers."""

import json
from typing import TYPE_CHECKING

import pytest

import ethos.adapters.mutation.accepted.rebuild as rebuild
import ethos.adapters.repo.commit.history as history_repair
import ethos.adapters.repo.commit.rebuild.readiness as readiness
import ethos.adapters.repo.commit.rebuild.verification as verification
from ethos.adapters.openspec.lifecycle.archive_provenance import resolve_archive_head
from ethos.adapters.repo.attestation_set import read_attestation_set
from ethos.adapters.repo.commit.provenance import accepted_provenance
from ethos.adapters.repo.commit.rebuild.side_store import side_repository
from ethos.adapters.repo.commit.rebuild.verification import verified_rebuild
from ethos.adapters.repo.commit.repaired import completed_signature_repair
from ethos.adapters.repo.commit.repaired import repaired_object_provenance
from ethos.adapters.repo.commit.repaired import superseded_history_gaps
from ethos.adapters.repo.git import current_tree
from ethos.contracts.outcome import OutcomeError
from ethos.contracts.semantic import Attestation
from ethos.repository.paradigm.peer_identity import rebuild_image
from tests.support.governed_repository import commit_fixture_file
from tests.support.governed_repository import git
from tests.support.rebuild import F1
from tests.support.rebuild import H1
from tests.support.rebuild import KEY_TEXT
from tests.support.rebuild import MAIN
from tests.support.rebuild import RECORD
from tests.support.rebuild import decimal_commit
from tests.support.rebuild import digest
from tests.support.rebuild import land_record
from tests.support.rebuild import peer_history
from tests.support.rebuild import record
from tests.support.rebuild import twin_commit
from tests.support.runtime_scenarios import install_fixture_hook_runtime
from tests.support.signature import resign

if TYPE_CHECKING:
    from pathlib import Path

NOTE = "openspec/changes/history-rebuild-map/notes.md"
IDENTITY = "fixture-rebuild"


def _declared(repo: Path, ref: str, disposition: str) -> str:
    keyed = digest(rebuild_image("oid", git(repo, "rev-parse", ref)))
    return (
        f'\n[refs."{ref}"]\ndisposition = "{disposition}"\nold = {{ digest = "{keyed}" }}\n'
        'peers = { gitlab = "absent", github = "absent" }\n'
    )


def _ready(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    *,
    twice: tuple[str, ...] = (),
    twin: bool = False,
) -> tuple[Path, str, Path]:
    """A repository whose record rebuilds dev and main, re-creates one tag and retires a branch.

    With `twice`, one file that holds a decimal ID has the first name on the branch, then on dev.
    With `twin`, an unsigned copy of dev's tip lives on a declared branch `twin`.
    """
    repo, base = peer_history(tmp_path, bare=True)
    git(repo, "tag", "-s", "v1", "-m", "release one", base)
    git(repo, "branch", "old-line", base)
    git(repo, "worktree", "add", "-q", "-b", "proposal/kept", str(tmp_path / "kept"), f"{base}~1")
    profile = 'profile_id = "rebuild-fixture"\n'
    start = commit_fixture_file(repo, ".ethos/profile.toml", profile, "chore: name the repository")
    commit_fixture_file(repo, NOTE, f"tag {git(repo, 'rev-parse', 'v1')}\n", "docs: quote the tag")
    if twice:
        row = f"{decimal_commit(repo)[:7]},1\n"
        git(repo, "checkout", "-q", "old-line")
        commit_fixture_file(repo, twice[0], row, "docs: list")
        git(repo, "checkout", "-q", "dev")
        commit_fixture_file(repo, twice[1], row, "docs: keep the list")
    refs = MAIN + _declared(repo, "refs/tags/v1", "retag")
    refs += _declared(repo, "refs/heads/old-line", "retire")
    refs += _declared(repo, "refs/heads/proposal/kept", "keep")
    if twin:
        git(repo, "branch", "twin", twin_commit(repo, monkeypatch))
        refs += _declared(repo, "refs/heads/twin", "rebuild")
    peers = '{ gitlab = "old", github = "absent" }'
    old = land_record(repo, record(base, base=f'"{start}"', refs=refs, dev=peers))
    git(repo, "branch", "-f", "main", old)
    git(repo, "push", "-q", "--no-verify", "gitlab", "dev", "main")
    backup = tmp_path / "originals.bundle"
    git(repo, "bundle", "create", str(backup), "--all")
    monkeypatch.setattr(readiness, "_released", lambda *_a: ())
    return repo, old, backup


def _apply(repo: Path, old: str, backup: Path | None, **edits: str | bool) -> dict[str, object]:
    key, authorized = str(edits.get("key", KEY_TEXT)), bool(edits.get("authorized", True))
    return rebuild.rebuild_history(
        repo, record=RECORD, key=key, expect_head=old, backup=backup, authorized=authorized
    )


def _lose(scope: pytest.MonkeyPatch, step: str) -> None:
    """Let one step take effect and lose its acknowledgement."""
    native = getattr(rebuild, step)

    def lost(*args: object, **kwargs: object) -> None:
        native(*args, **kwargs)
        message = "acknowledgement lost"
        raise OSError(message)

    scope.setattr(rebuild, step, lost)


def test_twins_mapping_to_one_rebuilt_object_are_accepted(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Two originals whose rebuilt payloads are equal map to one object and stay conserved."""
    repo, old, backup = _ready(tmp_path, monkeypatch, twin=True)
    twin, note = git(repo, "rev-parse", "twin"), git(repo, "rev-parse", f"{old}~1")

    ready = readiness.rebuild_readiness(repo, record=RECORD, key=KEY_TEXT)
    assert ready["merged_twins"] == 1, ready

    report = _apply(repo, old, backup)

    assert (report["verdict"], report["state"]) == ("pass", "rebuilt"), report
    new, image = git(repo, "rev-parse", "dev"), git(repo, "rev-parse", "twin")
    assert image == git(repo, "rev-parse", f"{new}~1") != twin
    _set, members = read_attestation_set(repo)
    result = next(item for item in members if item.payload.body.get("pairs"))
    pairs = result.payload.body["pairs"]
    assert pairs[twin] == pairs[note] == image
    relation = repaired_object_provenance(repo, old=twin, new=new)
    assert relation is not None
    assert relation["old"] == old
    mapping = relation["mapping"]
    assert isinstance(mapping, dict)
    assert (mapping[old], mapping[twin], mapping[note]) == (new, image, image)
    chosen = completed_signature_repair(repo, new=image)
    assert chosen is not None
    assert chosen["old"] == min(note, twin)


def test_a_rebuild_moves_every_ref_at_once_and_verifies_after_collection(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Branches, a quoted tag and a retired branch move under the installed hook."""
    repo, old, backup = _ready(tmp_path, monkeypatch)
    install_fixture_hook_runtime(repo)
    tag = git(repo, "rev-parse", "v1")

    report = _apply(repo, old, backup)

    assert (report["verdict"], report["state"]) == ("pass", "rebuilt"), report
    new, renamed = git(repo, "rev-parse", "dev"), git(repo, "rev-parse", "v1")
    assert new == report["head"] == git(repo, "rev-parse", "main") != old
    assert git(repo, "status", "--porcelain") == ""
    branches = git(repo, "for-each-ref", "--format=%(refname:short)", "refs/heads").split()
    assert branches == ["dev", "main", "proposal/kept"]
    assert (repo / NOTE).read_text(encoding="utf-8") == f"tag {renamed}\n" != f"tag {tag}\n"
    assert H1 not in git(repo, "log", "-p", "dev", "v1", "--", "docs")
    assert not any(value in json.dumps(report) for value in (H1, F1))

    kept = side_repository(repo, IDENTITY)
    for side in (repo, kept):
        git(side, "reflog", "expire", "--expire=now", "--all")
        git(side, "gc", "-q", "--prune=now")
    _set, members = read_attestation_set(repo)
    result = next(item for item in members if item.payload.body.get("pairs"))
    assert verified_rebuild(repo, result).pairs[tag] == renamed
    kept.with_name("verified.json").unlink()
    assert verified_rebuild(repo, result).refs["refs/heads/dev"] == (old, new)


@pytest.mark.parametrize("names", [("sizes.csv", NOTE), ("sizes.md", f"{NOTE}.csv")])
def test_digits_stay_in_a_file_that_is_a_table_under_one_of_its_names(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, names: tuple[str, str]
) -> None:
    """The name on the retired branch counts as much as the one on dev, whichever comes first."""
    repo, old, backup = _ready(tmp_path, monkeypatch, twice=names)
    before = (repo / names[1]).read_text(encoding="utf-8")

    report = _apply(repo, old, backup)

    assert (report["verdict"], report["state"]) == ("pass", "rebuilt"), report
    assert (repo / names[1]).read_text(encoding="utf-8") == before


@pytest.mark.parametrize(
    "step",
    ["write_rewrite", "admitted_rebuild_plan", "execute_git_effect", "sync_ref_worktrees", ""],
)
def test_an_interrupted_rebuild_continues_without_signing_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, step: str
) -> None:
    """A lost acknowledgement after each step leaves a run that finishes the same rebuild."""
    repo, old, backup = _ready(tmp_path, monkeypatch)
    with monkeypatch.context() as scope:
        if step:
            _lose(scope, step)
        else:
            stale = {"worktree_sync": "blocked"}
            scope.setattr(rebuild, "sync_ref_worktrees", lambda *_a: stale)
        first = _apply(repo, old, backup)
        gaps = str(first["required_gaps"])
        assert ("signature_repair_worktree_sync_failed" in gaps) == (not step), first
    assert (first["verdict"], first["state"]) == ("unknown", "partial_transition"), first
    monkeypatch.setattr(
        history_repair, "create_signed_payload", lambda *_a, **_k: pytest.fail("signed again")
    )
    monkeypatch.setattr(readiness, "_expiry_gaps", lambda _bound: (readiness.EXPIRED,))

    report = _apply(repo, old, backup)

    assert report["state"] == "rebuilt", report
    assert git(repo, "rev-parse", "dev") == report["head"]
    assert git(repo, "status", "--porcelain") == ""


@pytest.mark.parametrize(
    ("case", "gap"),
    [
        ("unauthorized", "authorization_required"),
        ("wrong-key", "rebuild_key_generation_mismatch"),
        ("no-backup", "history_repair_backup_required"),
        ("lost-backup", "history_repair_backup_required"),
    ],
)
def test_a_refused_rebuild_leaves_nothing_behind(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, case: str, gap: str
) -> None:
    """No record, side repository or moved ref exists before readiness and the request pass."""
    repo, old, backup = _ready(tmp_path, monkeypatch)
    before = git(repo, "for-each-ref"), read_attestation_set(repo)

    report = _apply(
        repo,
        old,
        {"no-backup": None, "lost-backup": tmp_path / "none"}.get(case, backup),
        key="cd" * 32 + "\n" if case == "wrong-key" else KEY_TEXT,
        authorized=case != "unauthorized",
    )

    assert report["required_gaps"] == [gap]
    assert (git(repo, "for-each-ref"), read_attestation_set(repo)) == before
    assert not side_repository(repo, IDENTITY).exists()


@pytest.mark.parametrize(
    ("case", "gap"),
    [
        ("author", "rebuild_pair_not_conserved"),
        ("parent", "rebuild_pair_not_conserved"),
        ("unsigned", "rebuild_signature_untrusted"),
        ("tree", "rebuild_tree_not_conserved"),
        ("message", "rebuild_text_not_conserved"),
        ("refs", "rebuild_ref_set_mismatch"),
        ("originals", "rebuild_originals_missing"),
    ],
)
def test_verification_takes_no_result_on_its_word(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, case: str, gap: str
) -> None:
    """A result whose pairs, signatures, refs or originals do not hold refuses without the key."""
    repo, old, backup = _ready(tmp_path, monkeypatch)
    assert _apply(repo, old, backup)["state"] == "rebuilt"
    _set, members = read_attestation_set(repo)
    result = next(item for item in members if item.payload.body.get("pairs"))
    value = result.model_dump(mode="json", exclude={"id"})
    body = value["payload"]["body"]
    tip = body["pairs"][old]
    fields = git(repo, "log", "-1", "--format=%T%n%P%n%an%n%ae%n%ad%n%cd", "--date=raw", tip)
    tree, parent, name, email, authored, committed = fields.splitlines()
    if case == "tree":
        git(repo, "rm", "-q", "--cached", "docs/peer.md")
        tree = git(repo, "write-tree")
    message = "feat: another message" if case == "message" else "docs: declare the rebuild"
    if case in {"author", "parent", "unsigned", "tree", "message"}:
        author = {"GIT_AUTHOR_NAME": "Else" if case == "author" else name}
        author |= {"GIT_AUTHOR_EMAIL": email, "GIT_AUTHOR_DATE": authored}
        for variable, text in (author | {"GIT_COMMITTER_DATE": committed}).items():
            monkeypatch.setenv(variable, text)
        above = git(repo, "rev-parse", f"{parent}~1") if case == "parent" else parent
        sign = "--no-gpg-sign" if case == "unsigned" else "-S"
        made = git(repo, "commit-tree", sign, tree, "-p", above, "-m", message)
        body["pairs"][old] = made
        body["refs"] = {
            ref: [before, made if after == tip else after]
            for ref, (before, after) in body["refs"].items()
        }
    if case == "refs":
        del body["refs"]["refs/heads/old-line"]
    if case == "originals":
        git(side_repository(repo, IDENTITY), "update-ref", "-d", "refs/heads/dev")

    with pytest.raises(OutcomeError, match=gap) as refused:
        verified_rebuild(repo, Attestation.issue(value))

    unknown = case == "originals"
    assert refused.value.outcome.verdict == ("unknown" if unknown else "block")


def test_a_kept_verdict_stands_only_for_a_trusted_head_and_whole_originals(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A cut-off verdict is made again; a signer no longer trusted and lost objects are seen."""
    repo, old, backup = _ready(tmp_path, monkeypatch)
    new = str(_apply(repo, old, backup)["head"])
    result = next(i for i in read_attestation_set(repo)[1] if i.payload.body.get("pairs"))
    kept = side_repository(repo, IDENTITY)
    verdict = kept.with_name("verified.json")
    whole = verdict.read_bytes()
    verdict.write_bytes(b"")
    assert verified_rebuild(repo, result).identity == IDENTITY
    assert verdict.read_bytes() == whole

    with monkeypatch.context() as scope:
        revoked = {"verdict": "block", "trust_anchor_sha256": ""}
        scope.setattr(verification, "verify_git_object_trust", lambda *_a: revoked)
        with pytest.raises(OutcomeError, match="rebuild_signature_untrusted"):
            verified_rebuild(repo, result)
    for pack in kept.glob("objects/pack/*"):
        pack.chmod(0o600)
        pack.unlink()
    assert _undo(repo, new, apply=False)["required_gaps"] == ["rebuild_originals_missing"]


def test_a_signers_own_words_stay_out_of_the_report(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A signer may print an address or a name that the rebuild removes."""
    repo, old, backup = _ready(tmp_path, monkeypatch)

    def fails(*_args: object, **_kwargs: object) -> None:
        message = "signature_repair_signing_failed:agent of someone at some.host refused"
        raise ValueError(message)

    monkeypatch.setattr(rebuild, "write_rewrite", fails)
    assert _apply(repo, old, backup)["required_gaps"] == ["signature_repair_signing_failed"]


def _undo(repo: Path, head: str, *, apply: bool = True) -> dict[str, object]:
    return rebuild.undo_rebuild(
        repo, record=RECORD, expect_head=head, apply=apply, authorized=apply
    )


@pytest.mark.parametrize("lost", ["", "record_attestation_once", "execute_git_effect"])
def test_a_rollback_restores_every_ref_and_is_final(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, lost: str
) -> None:
    """The originals come back after a collection, and an undone rebuild is not applied again."""
    repo, old, backup = _ready(tmp_path, monkeypatch)
    install_fixture_hook_runtime(repo)
    listing = ("for-each-ref", "--format=%(refname) %(objectname)", "refs/heads", "refs/tags")
    before = git(repo, *listing)
    new = str(_apply(repo, old, backup)["head"])
    git(repo, "reflog", "expire", "--expire=now", "--all")
    git(repo, "gc", "-q", "--prune=now")
    assert _undo(repo, new, apply=False)["state"] == "ready_to_undo"
    if lost:
        with monkeypatch.context() as scope:
            _lose(scope, lost)
            assert _undo(repo, new)["verdict"] == "unknown"

    report = _undo(repo, new)

    assert (report["verdict"], report["state"], report["head"]) == ("pass", "undone", old), report
    assert git(repo, *listing) == before
    assert git(repo, "status", "--porcelain") == ""
    assert _apply(repo, old, backup)["required_gaps"] == ["rebuild_undone"]


@pytest.mark.parametrize(
    ("case", "gap"),
    [
        ("work", "rebuild_ref_left:refs/heads/dev"),
        ("peer", "rebuild_peer_state:refs/heads/dev:gitlab"),
        ("new-peer", "rebuild_peer_state:refs/heads/dev:mirror"),
        ("dirty", "signature_repair_worktree"),
        ("unrecorded", "rebuild_not_recorded"),
    ],
)
def test_a_rollback_refuses_once_its_way_back_is_closed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, case: str, gap: str
) -> None:
    """New work, a peer in another state or an unclean worktree refuses, and no ref moves."""
    repo, old, backup = _ready(tmp_path, monkeypatch)
    new = old if case == "unrecorded" else str(_apply(repo, old, backup)["head"])
    if case == "work":
        commit_fixture_file(repo, NOTE, "later\n", "docs: go on")
    if case == "peer":
        git(tmp_path / "gitlab.git", "update-ref", "-d", "refs/heads/dev")
    if case == "new-peer":
        monkeypatch.setattr(rebuild, "topology_remotes", lambda _topology: {"mirror": "gitlab"})
    if case == "dirty":
        (repo / NOTE).write_text("unaccepted\n", encoding="utf-8")
    refs = git(repo, "for-each-ref", "refs/heads", "refs/tags")

    report = _undo(repo, new)

    gaps = report["required_gaps"]
    assert isinstance(gaps, list)
    assert str(gaps[0]).startswith(gap), report
    assert git(repo, "for-each-ref", "refs/heads", "refs/tags") == refs


def test_every_reader_of_a_repair_follows_a_rebuild_until_it_is_undone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A commit below the tip, a tag and an archive whose own text changed find their images."""
    repo, old, backup = _ready(tmp_path, monkeypatch)
    below, tag = git(repo, "rev-parse", "v1^{commit}"), git(repo, "rev-parse", "v1")
    new = str(_apply(repo, old, backup)["head"])
    image, renamed = git(repo, "rev-parse", "v1^{commit}"), git(repo, "rev-parse", "v1")
    git(repo, "commit", "-q", "--allow-empty", "-m", "docs: go on")
    later = git(repo, "rev-parse", "HEAD")

    relation = repaired_object_provenance(repo, old=below, new=later)
    assert relation is not None
    mapping = relation["mapping"]
    assert isinstance(mapping, dict)
    assert (mapping[below], mapping[tag], mapping[old]) == (image, renamed, new)
    assert relation["new"] == new
    line = {"accepted_ref": "refs/heads/dev", "candidate_ref": "refs/heads/candidate/dev"}
    assert accepted_provenance(repo, **line, head=image) is None
    made = completed_signature_repair(repo, new=image)
    assert made is not None
    assert (made["old"], made["new"]) == (below, image)
    assert made["refs"] == dict.fromkeys(("refs/heads/dev", "refs/heads/main"), old) | {
        "refs/heads/old-line": below
    }
    refused = [f"commit_range_superseded_history:{below}"]
    assert superseded_history_gaps(repo, later, introduced=(below, later)) == refused
    _set, members = read_attestation_set(repo)
    for collected in (False, True):
        if collected:
            for branch in ("dev", "main"):
                git(repo, "update-ref", "-d", f"refs/remotes/gitlab/{branch}")
            git(repo, "reflog", "expire", "--expire=now", "--all")
            git(repo, "gc", "-q", "--prune=now")
            assert not current_tree(repo, below)
        resolved = resolve_archive_head(
            repo,
            archived_head=below,
            current_head=later,
            branch="dev",
            archive_path="docs",
            attestations=members,
            repairs={},
        )
        assert resolved is not None
        assert (resolved[0], [edge.kind for edge in resolved[2]]) == (image, ["rebuild"])
    assert resign(repo, later)["required_gaps"] == ["history_repair_no_effect"]

    git(repo, "reset", "-q", "--hard", new)
    assert _undo(repo, new)["state"] == "undone"
    assert repaired_object_provenance(repo, old=below, new=new) is None
    assert completed_signature_repair(repo, new=image) is None
    assert superseded_history_gaps(repo, old, introduced=(below,)) == []
