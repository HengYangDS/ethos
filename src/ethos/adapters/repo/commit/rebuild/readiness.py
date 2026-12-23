"""Report whether a history rebuild could apply, by count and fixed gap, writing nothing.

Readiness and the apply are the only readers of the key. Readiness binds the record to its
originals, walking every declared ref once, reads every declared peer through the one namespace
listing and plans in memory what the apply would write, up to the names that need a signature. It
reports each entry's discovered count and each retained prefix's occurrence total by index, the
quotes of rewritten objects by kind and each peer's review heads, and it refuses what an apply could
not carry: an undeclared span, feed value or local ref, an item in a header, a tree entry name or a
binary file, a quote that names two objects, a ref or a peer in another state, a disposition the ref
cannot take, a `keep` or a `retag` that could not publish, and history that the walk cannot see.
It records nothing, not even an observed absence, and its report names refs, lists and indices,
never a value; a Git failure reports its fixed code alone.
"""

from dataclasses import replace
from datetime import UTC
from datetime import datetime
from os.path import relpath
from pathlib import Path
from typing import TYPE_CHECKING
from typing import Any
from typing import NamedTuple

from ethos.adapters.process import ProcessExecutionError
from ethos.adapters.repo.attestation_set import ATTESTATION_SET_REF
from ethos.adapters.repo.commit.rebuild.binding import bind
from ethos.adapters.repo.commit.rebuild.conservation import value_types_differ
from ethos.adapters.repo.commit.rebuild.discovery import discovered_gaps
from ethos.adapters.repo.commit.rebuild.entries import retained_totals
from ethos.adapters.repo.commit.rebuild.originals import GITLINK
from ethos.adapters.repo.commit.rebuild.originals import message_sighting
from ethos.adapters.repo.commit.rebuild.originals import reaching
from ethos.adapters.repo.commit.rebuild.originals import tree_paths
from ethos.adapters.repo.commit.rebuild.peers import peer_states
from ethos.adapters.repo.commit.rebuild.transform import names_original
from ethos.adapters.repo.commit.rebuild.transform import plan_rewrite
from ethos.adapters.repo.commit.rebuild.transform import quote_counts
from ethos.adapters.repo.commit.rebuild.transform import quoting
from ethos.adapters.repo.commit.rebuild.verification import names_private
from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.peer_feed import local_feed
from ethos.adapters.repo.release import release_provenance
from ethos.adapters.repo.release import release_qualification
from ethos.adapters.repo.worktree_list import raw_worktree_records
from ethos.contracts.branch.roles import load_branch_role_policy
from ethos.contracts.outcome import outcome_of
from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.paradigm.peer_identity import counts
from ethos.repository.paradigm.peer_identity import occurrences
from ethos.repository.paradigm.peer_identity import read_key
from ethos.repository.rebuild_record import ENTRY_KINDS
from ethos.repository.release.configuration import release_config
from ethos.repository.release.publication import publication_ref_role
from ethos.repository.release.publication import publication_topology
from ethos.repository.release.publication import publication_transport_tags
from ethos.repository.release.publication import topology_remotes

if TYPE_CHECKING:
    from collections.abc import Collection
    from collections.abc import Iterator

    from ethos.adapters.repo.commit.rebuild.binding import Binding
    from ethos.adapters.repo.commit.rebuild.transform import Rewrite
    from ethos.contracts.branch.roles import BranchRolePolicy
    from ethos.repository.paradigm.peer_identity import Sighting

# The one gap that a recorded attempt passes.
EXPIRED = "rebuild_record_expired"
_REWRITTEN = frozenset({"rebuild", "retag"})
# The modes that Git writes; an older one is read but not written again.
_MODES = frozenset({"100644", "100755", "120000", "40000", GITLINK})
# The dispositions each kind of ref admits; any other ref can only retire.
_ADMITTED = (
    ("refs/heads/", {"rebuild", "retire", "keep"}),
    ("refs/tags/", {"retag", "retire", "keep"}),
)
# The refs a linked worktree holds alone, which the main worktree's ref listing never shows.
_PRIVATE = ("refs/worktree/", "refs/bisect/", "refs/rewritten/")


class Judged(NamedTuple):
    """A readiness report with what the apply needs of it: the binding and the planned rewrite."""

    report: dict[str, object]
    path: str
    bound: Binding
    rewrite: Rewrite


def rebuild_readiness(root: Path, *, record: str, key: str) -> dict[str, object]:
    """Report the readiness of the rebuild that the record at `record` authorizes."""
    try:
        return judged_rebuild(root, record=record, key=key).report
    except ProcessExecutionError as error:
        gaps: tuple[str, ...] = (error.code,)
    except ValueError as error:
        gaps = outcome_of(error).gaps
    return {"verdict": "block", "state": "blocked", "required_gaps": list(gaps), "next_action": ""}


def record_path(root: Path, record: str) -> str:
    """Return the record's path from the repository root, whether it was given so or absolutely."""
    path = Path(record)
    if path.is_absolute():
        path = Path(relpath(path.resolve(), root.resolve()))
    return path.as_posix()


def judged_rebuild(root: Path, *, record: str, key: str) -> Judged:
    """Judge a rebuild; the record is read at the accepted head, by its path from the root.

    An absolute path is taken as well. What cannot be read at all raises its fixed gap.
    """
    path = record_path(root, record)
    secret = read_key(key)
    policy = load_branch_role_policy(root)
    accepted = f"refs/heads/{policy.accepted_branch}"
    old = run_git(root, "rev-parse", "--verify", accepted).stdout.strip()
    bound = bind(root, path=path, old=old, key=secret)
    rewrite = _planned(bound, secret, path)
    report = _report(root, path, secret, bound, rewrite, policy=policy, old=old)
    return Judged(report, path, bound, rewrite)


def _report(
    root: Path,
    path: str,
    key: bytes,
    bound: Binding,
    rewrite: Rewrite,
    *,
    policy: BranchRolePolicy,
    old: str,
) -> dict[str, object]:
    config = release_config(root)
    known = local_feed(root)
    remotes = topology_remotes(publication_topology(root, config))
    peer_gaps, reviews = peer_states(
        root, bound.record, olds=bound.olds, key=key, remotes=remotes, affected=bound.affected
    )
    declared = {image for item in bound.resolved for image in item.images}
    discovered = discovered_gaps(bound.history, bound.feed, declared, known.feed)
    gaps = [
        *bound.gaps,
        *known.gaps,
        *_ref_gaps(root, bound, policy, remotes),
        *_disposition_gaps(bound, policy, config, _reached(bound, rewrite, path)),
        *peer_gaps,
        *sorted(discovered),
        *rewrite.gaps,
        *_expiry_gaps(bound),
        *_private_gaps(bound, rewrite),
        *_unwritable_gaps(bound, rewrite),
        *_left_gaps(root, bound, rewrite, path),
        *_retag_gaps(root, bound, rewrite),
        *_hidden_gaps(root),
    ]
    found = counts(bound.found)
    listed = {kind: [None] * len(getattr(bound.record.transform, kind)) for kind in ENTRY_KINDS}
    for item in bound.resolved:
        listed[item.kind][item.index] = sum(found.get(image, 0) for image in item.images)
    texts = [sighting.text for sighting in bound.history.sightings]
    kept = {"dependent": len(rewrite.accidental), "decimal": len(rewrite.decimal)}
    return {
        "verdict": "block" if gaps else "pass",
        "state": "blocked" if gaps else "ready_to_rebuild",
        "head": old,
        "counts": {kind: values for kind, values in listed.items() if values},
        "retained": retained_totals(bound.record.transform.retain, bound.feed, texts),
        "quoted_ids": quote_counts(bound.history, rewrite),
        "kept_matches": {kind: count for kind, count in kept.items() if count},
        "discovered": dict(sorted(discovered.items())),
        "review_refs": reviews,
        "required_gaps": list(dict.fromkeys(gaps)),
        "next_action": "",
    }


def _planned(bound: Binding, key: bytes, path: str) -> Rewrite:
    """Plan what the apply would write for every `rebuild` and `retag` ref."""
    starts = [
        bound.olds[ref]
        for ref, item in bound.record.refs.items()
        if item.disposition in _REWRITTEN and ref in bound.olds
    ]
    held = {item.oid for item in bound.found}
    return plan_rewrite(bound.history, bound.feed, key, starts=starts, held=held, record_path=path)


def _expiry_gaps(bound: Binding) -> Iterator[str]:
    """An expired record starts no apply; a recorded attempt still goes on."""
    if bound.record.expires <= datetime.now(UTC):
        yield EXPIRED


def _private_gaps(bound: Binding, rewrite: Rewrite) -> Iterator[str]:
    """Nothing that publishes may name a private address, declared by an entry or not."""
    kept = [
        bound.olds[ref] for ref, item in bound.record.refs.items() if item.disposition == "keep"
    ]
    contents = rewrite.contents
    planned = [
        replace(item, text=contents.get(item.oid, item.text)) for item in bound.history.sightings
    ]
    if names_private(replace(bound.history, sightings=planned), (*rewrite.order, *kept)):
        yield "rebuild_private_address"


def _unwritable_gaps(bound: Binding, rewrite: Rewrite) -> Iterator[str]:
    """What the writer keeps as it stands may name no original and must be what Git writes today.

    A path, a gitlink and a merge that embeds a signed tag are never mapped, and Git refuses to
    write a tree with an old mode again.
    """
    history, changed = bound.history, rewrite.changed
    names = sorted(oid for oid in changed if oid in history.headers)
    rows = [row for oid in rewrite.order for row in history.entries.get(oid, ())]
    rewritten = [row for oid in changed for row in history.entries.get(oid, ())]
    commits = [oid for oid in history.commits if oid in set(rewrite.order)]
    checks = {
        "rebuild_path_quote": any(
            names_original(path, names) for path in tree_paths(history, commits)
        ),
        "rebuild_gitlink_original": any(
            mode == GITLINK and oid in changed for mode, _, oid in rows
        ),
        "rebuild_tree_mode": any(mode not in _MODES for mode, _name, _oid in rewritten),
        "rebuild_mergetag_embedded": any(
            "\nmergetag " in history.headers.get(oid, "") for oid in changed
        ),
    }
    yield from (gap for gap, found in checks.items() if found)


def _left_gaps(root: Path, bound: Binding, rewrite: Rewrite, path: str) -> Iterator[str]:
    """No planned text may still hold an item, or take other value types than its original.

    A final ID or digest is not known yet, so letters stand for it here; the apply asks again.
    """
    held, planned = {item.oid for item in bound.found}, set(rewrite.order)
    texts = [item for item in bound.history.sightings if item.oid in planned]
    left = (_planned_text(root, item, rewrite, path) for item in texts if item.oid in held)
    if occurrences(left, bound.feed):
        yield "rebuild_item_left"
    named = dict.fromkeys(rewrite.changed, "f" * 64)
    files = (item for item in texts if item.path and item.oid in rewrite.changed)
    if any(value_types_differ(item.path, item.text, rewrite.text(item, named)) for item in files):
        yield "rebuild_value_type_changed"


def _planned_text(root: Path, item: Sighting, rewrite: Rewrite, path: str) -> Sighting:
    """Return a text as the rewrite leaves it, a message with the trailers that Git finds then.

    The record keeps its bytes at every commit, and a binary file has a refusal of its own.
    """
    text = item.text if item.path == path else rewrite.contents.get(item.oid, item.text)
    if item.path:
        return replace(item, text="" if "\0" in text else text)
    return message_sighting(root, item.oid, text.encode("utf-8", "surrogateescape"))


def _reached(bound: Binding, rewrite: Rewrite, path: str) -> frozenset[str]:
    """Every commit and tag that holds a declared item, a rewritten object or a quote of one."""
    planned = set(rewrite.order)
    named = [oid for oid in rewrite.changed if oid in bound.history.headers]
    others = (
        item for item in bound.history.sightings if item.oid not in planned and item.path != path
    )
    return bound.affected | reaching(bound.history, rewrite.changed | quoting(others, named))


def _ref_gaps(
    root: Path, bound: Binding, policy: BranchRolePolicy, remotes: dict[str, str]
) -> Iterator[str]:
    """Every local ref is declared or allowlisted, holds its declared value, and main is dev."""
    record = bound.record
    rows = run_git(root, "for-each-ref", "--format=%(refname) %(objectname) %(symref)").stdout
    local = {
        ref: (oid, target) for ref, oid, *target in (row.split(" ") for row in rows.splitlines())
    }
    tracked = {
        f"refs/remotes/{remote}/{ref.removeprefix('refs/heads/')}"
        for remote in remotes.values()
        for ref in record.refs
        if ref.startswith("refs/heads/")
    } | {
        f"refs/remotes/{remotes[peer]}/tags/{ref.removeprefix('refs/tags/')}"
        for ref, item in record.refs.items()
        for peer, state in item.peers.items()
        if ref.startswith("refs/tags/") and peer in remotes and state not in {"old", "absent"}
    }
    rebuilt = f"refs/ethos/rebuild/{record.id}/rebuilt/"
    for ref, (_oid, target) in local.items():
        head = (
            ref.startswith("refs/remotes/")
            and ref.endswith("/HEAD")
            and target[:1]
            and target[0] in tracked
        )
        if (
            ref not in record.refs
            and ref not in tracked
            and ref != ATTESTATION_SET_REF
            and not ref.startswith(rebuilt)
            and not head
        ):
            yield f"rebuild_ref_undeclared:{ref}"
    yield from (
        f"rebuild_ref_state:{ref}"
        for ref in record.refs
        if ref in bound.olds and local.get(ref, ("", ()))[0] != bound.olds[ref]
    )
    accepted, released = (
        local.get(f"refs/heads/{name}", ("", ()))[0]
        for name in (policy.accepted_branch, policy.release_branch)
    )
    if accepted != released:
        yield "rebuild_main_not_dev"


def _disposition_gaps(
    bound: Binding, policy: BranchRolePolicy, config: dict[str, Any], reached: Collection[str]
) -> Iterator[str]:
    """A ref takes only the dispositions its kind admits; a kept ref is unaffected and published.

    A branch rebuilds, an annotated tag re-tags and any ref retires; a ref outside branches and
    tags can only retire, and ETHOS publishes no lightweight tag.
    """
    tags = tuple(config.get("protected_refs", {}).get("tags", ()))
    transport = publication_transport_tags(config)
    commits = set(bound.history.commits)
    for ref, item in bound.record.refs.items():
        oid = bound.olds.get(ref, "")
        annotated = oid in bound.history.headers and oid not in commits
        if not _admits(ref, item.disposition, annotated=annotated):
            yield f"rebuild_disposition_refused:{ref}"
        if item.disposition == "keep":
            lightweight = ref.startswith("refs/tags/") and not annotated
            published = publication_ref_role(policy, ref, tags, transport)[2] and not lightweight
            yield from _kept(ref, affected=oid in reached, published=published)
        if item.disposition == "retag" and annotated:
            yield from _retagged(ref, bound.history.links[oid][0], bound.affected, commits)


def _admits(ref: str, disposition: str, *, annotated: bool) -> bool:
    """Whether the ref's kind admits the disposition; a re-tag needs an annotated tag."""
    admitted = next((kinds for head, kinds in _ADMITTED if ref.startswith(head)), {"retire"})
    return disposition in admitted and (disposition != "retag" or annotated)


def _kept(ref: str, *, affected: bool, published: bool) -> Iterator[str]:
    """A kept ref reaches nothing that the rebuild rewrites or removes, and ETHOS can publish it."""
    if affected:
        yield f"rebuild_keep_affected:{ref}"
    if not published:
        yield f"rebuild_keep_unpublishable:{ref}"


def _retagged(
    ref: str, target: str, affected: Collection[str], commits: Collection[str]
) -> Iterator[str]:
    """A re-tag re-creates one level on an affected commit, so it points to `retire` otherwise."""
    if target not in commits:
        yield f"rebuild_retag_of_tag:{ref}:retire"
    elif target not in affected:
        yield f"rebuild_retag_target_unaffected:{ref}:retire"


def _retag_gaps(root: Path, bound: Binding, rewrite: Rewrite) -> Iterator[str]:
    """A re-tag publishes on its original release record and qualification, never re-judged.

    The message the rebuild prepares for it may name no private address.
    """
    paradigm = load_repository_paradigm()
    messages = {sighting.oid: sighting for sighting in bound.history.sightings if not sighting.path}
    commits, planned = set(bound.history.commits), set(rewrite.order)
    for ref, item in bound.record.refs.items():
        oid = bound.olds.get(ref, "")
        if item.disposition != "retag" or oid in commits or oid not in messages:
            continue
        target = oid
        while target in bound.history.headers and target not in commits:
            target = bound.history.links[target][0]
        yield from _released(root, ref, oid, target, planned)
        if paradigm.names_private_address(rewrite.contents.get(oid, messages[oid].text)):
            yield f"rebuild_tag_message_private:{ref}"


def _released(root: Path, ref: str, oid: str, target: str, walked: set[str]) -> Iterator[str]:
    """The original tag's release record qualifies its target, and maps a maintenance base.

    Its qualification is the proof that record embeds for its own commit; today's CHANGELOG grammar
    is never read.
    """
    try:
        plan = release_provenance(root, ref=ref, oid=oid)
    except ValueError:
        plan = None
    if plan is None:
        yield f"rebuild_retag_unreleased:{ref}"
        return
    base = str(plan.facts.get("values", {}).get("release_request", {}).get("base") or "")
    if base and base not in walked:
        yield f"rebuild_retag_base_unmapped:{ref}"
    proof = release_qualification(plan)["proof_attestation_id"]
    if plan.facts.get("head") != target or not proof:
        yield f"rebuild_retag_unqualified:{ref}"


def _hidden_gaps(root: Path) -> Iterator[str]:
    """History the walk cannot see, or objects that another store holds for this one."""
    if run_git(root, "rev-parse", "--is-shallow-repository").stdout.strip() == "true":
        yield "rebuild_history_hidden:shallow"
    common = run_git(root, "rev-parse", "--path-format=absolute", "--git-common-dir").stdout
    if (Path(common.strip()) / "info" / "grafts").exists():
        yield "rebuild_history_hidden:grafts"
    if (Path(common.strip()) / "objects" / "info" / "alternates").exists():
        yield "rebuild_history_hidden:alternates"
    for record in raw_worktree_records(root)[1:]:
        tree = Path(record["worktree"])
        private = (
            run_git(tree, "for-each-ref", "--format=%(refname)", *_PRIVATE, check=False)
            if tree.is_dir()
            else None
        )
        if "detached" in record or private is None or private.returncode or private.stdout.strip():
            yield "rebuild_history_hidden:worktree"
