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
from itertools import islice
from os.path import relpath
from pathlib import Path
from typing import TYPE_CHECKING
from typing import Any
from typing import NamedTuple

from ethos.adapters.process import ProcessExecutionError
from ethos.adapters.repo.attestation_set import ATTESTATION_SET_REF
from ethos.adapters.repo.commit.rebuild.binding import bind
from ethos.adapters.repo.commit.rebuild.conservation import TextMapping
from ethos.adapters.repo.commit.rebuild.conservation import value_types_differ
from ethos.adapters.repo.commit.rebuild.discovery import discovered_gaps
from ethos.adapters.repo.commit.rebuild.entries import retained_totals
from ethos.adapters.repo.commit.rebuild.objects import planned_images
from ethos.adapters.repo.commit.rebuild.originals import GITLINK
from ethos.adapters.repo.commit.rebuild.originals import message_sighting
from ethos.adapters.repo.commit.rebuild.originals import number_files
from ethos.adapters.repo.commit.rebuild.originals import reached_objects
from ethos.adapters.repo.commit.rebuild.originals import reaching
from ethos.adapters.repo.commit.rebuild.originals import tree_paths
from ethos.adapters.repo.commit.rebuild.peers import peer_states
from ethos.adapters.repo.commit.rebuild.transform import names_original
from ethos.adapters.repo.commit.rebuild.transform import plan_rewrite
from ethos.adapters.repo.commit.rebuild.transform import quote_counts
from ethos.adapters.repo.commit.rebuild.transform import quoting
from ethos.adapters.repo.commit.rebuild.verification import private_places
from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.git_effect_attestation import declares_effect
from ethos.adapters.repo.peer_feed import local_feed
from ethos.adapters.repo.release import release_provenance
from ethos.adapters.repo.release import release_qualification
from ethos.adapters.repo.worktree_list import raw_worktree_records
from ethos.contracts.branch.roles import load_branch_role_policy
from ethos.contracts.codes.gaps import gap_code
from ethos.contracts.codes.gaps import names_registered_code
from ethos.contracts.digest import text_sha256
from ethos.contracts.outcome import OutcomeError
from ethos.contracts.outcome import outcome_of
from ethos.contracts.outcome import refused_gaps
from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.paradigm.message_items import scanned_lines
from ethos.repository.paradigm.message_items import trailer_line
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
    from collections.abc import Iterable
    from collections.abc import Iterator

    from ethos.adapters.repo.commit.rebuild.binding import Binding
    from ethos.adapters.repo.commit.rebuild.originals import History
    from ethos.adapters.repo.commit.rebuild.transform import Rewrite
    from ethos.contracts.branch.roles import BranchRolePolicy
    from ethos.repository.paradigm.peer_identity import Sighting

# The one gap that a recorded attempt passes.
EXPIRED = "rebuild_record_expired"
_REWRITTEN = frozenset({"rebuild", "retag"})
# The modes that Git writes; an older one is read but not written again.
_MODES = frozenset({"100644", "100755", "120000", "40000", GITLINK})
# How many places one gap names; more of them would say no more to its reader.
_NAMED = 5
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
        *_trailer_gaps(bound),
        *_left_gaps(root, bound, rewrite, path),
        *_change_gaps(bound, rewrite),
        *_retag_gaps(root, bound, rewrite),
        *_hidden_gaps(root),
    ]
    found = counts(bound.found)
    listed = {kind: [None] * len(getattr(bound.record.transform, kind)) for kind in ENTRY_KINDS}
    for item in bound.resolved:
        listed[item.kind][item.index] = sum(found.get(image, 0) for image in item.images)
    texts = [sighting.text for sighting in bound.history.sightings]
    return {
        "verdict": "block" if gaps else "pass",
        "state": "blocked" if gaps else "ready_to_rebuild",
        "head": old,
        "counts": {kind: values for kind, values in listed.items() if values},
        "retained": retained_totals(bound.record.transform.retain, bound.feed, texts),
        "quoted_ids": quote_counts(bound.history, rewrite),
        "accidental_quotes": len(rewrite.accidental),
        "decimal_ids": _decimal_ids(bound, rewrite),
        "merged_twins": _merged_twins(root, bound.history, rewrite),
        "discovered": dict(sorted(discovered.items())),
        "review_refs": reviews,
        "required_gaps": list(dict.fromkeys(gaps)),
        "next_action": "",
    }


def _merged_twins(root: Path, history: History, rewrite: Rewrite) -> int:
    """Count rebuilt objects that more than one original maps to."""
    seen: set[str] = set()
    shared: set[str] = set()
    for image in planned_images(root, history, rewrite).values():
        (shared if image in seen else seen).add(image)
    return len(shared)


def _decimal_ids(bound: Binding, rewrite: Rewrite) -> list[dict[str, object]]:
    """Name each ID of decimal digits alone, a commit or tag that holds it and in how many texts.

    A person can tell such an ID from a number, so the owner reads them before the apply:
    `git grep <id> <object>` finds the line. A path could itself hold a declared item.
    """
    places = {item.oid: item for item in bound.history.sightings}
    found: dict[tuple[str, bool], list[Sighting]] = {}
    for token, text, stays in rewrite.decimals:
        found.setdefault((token, stays), []).append(places[text])
    return [
        {"id": token, "kept": stays, "texts": len(texts), "object": texts[0].object}
        for (token, stays), texts in found.items()
    ]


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
        bound.olds[ref]
        for ref, item in bound.record.refs.items()
        if item.disposition == "keep" and ref in bound.olds
    ]
    contents = rewrite.contents
    planned = [
        replace(item, text=contents.get(item.oid, item.text)) for item in bound.history.sightings
    ]
    places = private_places(replace(bound.history, sightings=planned), (*rewrite.order, *kept))
    yield from (f"rebuild_private_address:{place}" for place in islice(places, _NAMED))


def _unwritable_gaps(bound: Binding, rewrite: Rewrite) -> Iterator[str]:
    """What the writer keeps as it stands may name no original and must be what Git writes today.

    A path, a tag's name, a gitlink and a merge that embeds a signed tag are never mapped. Git
    writes no tree with an old mode, no message with a zero byte and no tag without a tagger.
    """
    history, changed = bound.history, rewrite.changed
    names, planned = sorted(changed & history.headers.keys()), set(rewrite.order)
    paths = tree_paths(history, [oid for oid in history.commits if oid in planned])
    if any(names_original(path, names, numbers=True) for path in paths):
        yield "rebuild_path_quote"
    for oid in names:
        yield from _header_gaps(oid, history.headers[oid], names)
    messages = (item for item in history.sightings if item.oid in changed and not item.path)
    yield from (f"rebuild_object_unwritable:{item.oid}" for item in messages if "\0" in item.text)
    for oid in rewrite.order:
        yield from _tree_gaps(history.entries.get(oid, ()), changed, rewritten=oid in changed)


def _header_gaps(oid: str, header: str, names: list[str]) -> Iterator[str]:
    tag = header.partition("\ntag ")[2].partition("\n")[0]
    if names_original(tag, names, numbers=False):
        yield f"rebuild_tag_name_quote:{tag}"
    if "\nmergetag " in header:
        yield f"rebuild_mergetag_embedded:{oid}"
    if tag and "\ntagger " not in header:
        yield f"rebuild_object_unwritable:{oid}"


def _tree_gaps(
    rows: Iterable[tuple[str, str, str]], changed: Collection[str], *, rewritten: bool
) -> Iterator[str]:
    if any(mode == GITLINK and oid in changed for mode, _name, oid in rows):
        yield "rebuild_gitlink_original"
    if rewritten and any(mode not in _MODES for mode, _name, _oid in rows):
        yield "rebuild_tree_mode"


def _trailer_gaps(bound: Binding) -> Iterator[str]:
    """Git reads trailers in a message's last block alone, so a declared one above it would stay."""
    trailers = bound.feed.trailers
    refs = bound.record.refs.items()
    starts = [
        bound.olds[ref] for ref, item in refs if item.disposition != "retire" and ref in bound.olds
    ]
    stays = reached_objects(bound.history.links, starts) if trailers else set()
    messages = (item for item in bound.history.sightings if not item.path and item.oid in stays)
    places = (
        item.oid
        for item in messages
        if any(trailer_line(line) in trailers for line in scanned_lines(item, bound.feed))
    )
    yield from (f"rebuild_trailer_outside_block:{place}" for place in islice(places, _NAMED))


def _left_gaps(root: Path, bound: Binding, rewrite: Rewrite, path: str) -> Iterator[str]:
    """No planned text may still hold a declared item, such as a trailer that Git unfolds."""
    held = {item.oid for item in bound.found} & set(rewrite.order)
    texts = [item for item in bound.history.sightings if item.oid in held]
    objects = {item.oid: item.object for item in texts}
    left = occurrences((_planned_text(root, item, rewrite, path) for item in texts), bound.feed)
    places = dict.fromkeys(objects[item.oid] for item in left)
    yield from (f"rebuild_item_left:{place}" for place in islice(places, _NAMED))


def _change_gaps(bound: Binding, rewrite: Rewrite) -> Iterator[str]:
    """Judge each planned change as the apply and every later reader will judge the written one.

    A final ID or digest is not known yet. A name of its own stands for each one here, which begins
    with a letter and differs from the others in its first 7 characters, the shortest quote.
    """
    texts = [item for item in bound.history.sightings if item.oid in rewrite.changed]
    named = {oid: f"f{at:06x}".ljust(64, "f") for at, oid in enumerate(sorted(rewrite.changed))}
    digests = {text_sha256(item.text): named[item.oid] for item in texts if item.path}
    pairs = {oid: name for oid, name in named.items() if oid in bound.history.headers}
    mapping = TextMapping(pairs, digests, number_files(bound.history))
    for item in texts:
        text = rewrite.text(item, named)
        if not mapping.keeps(item, text):
            yield f"rebuild_text_not_conserved:{item.object}"
        if value_types_differ(item.path, item.text, text):
            yield f"rebuild_value_type_changed:{item.object}"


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
    quotes = quoting(others, named, number_files(bound.history))
    return bound.affected | reaching(bound.history, rewrite.changed | quotes)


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
    commits = set(bound.history.commits)
    for ref, item in bound.record.refs.items():
        oid = bound.olds.get(ref, "")
        if item.disposition != "retag" or oid in commits or oid not in messages:
            continue
        target = oid
        while target in bound.history.headers and target not in commits:
            target = bound.history.links[target][0]
        yield from _released(root, ref, oid, target)
        if paradigm.names_private_address(rewrite.contents.get(oid, messages[oid].text)):
            yield f"rebuild_tag_message_private:{ref}"


def _released(root: Path, ref: str, oid: str, target: str) -> Iterator[str]:
    """The original tag's release record qualifies its target, on the accepted line.

    Its qualification is the proof that record embeds for its own commit; today's CHANGELOG grammar
    is never read. A maintenance release stands on its base's acceptance, which no reader maps. A
    tag without a record is re-created on the record's own declaration.
    """
    try:
        plan = release_provenance(root, ref=ref, oid=oid)
        declared = plan is None and declares_effect(
            root, operation="release.promote", desired=oid, ref_name=ref
        )
    except ValueError as error:
        # A record that does not verify is not an absent one: publication would refuse it after.
        text = str(error)
        causes = (
            refused_gaps(error)
            if isinstance(error, OutcomeError)
            else ((gap_code(text),) if names_registered_code(text) else (type(error).__name__,))
        )
        yield from (f"rebuild_retag_record_refused:{ref}:{cause}" for cause in causes)
        return
    if plan is None:
        if declared:
            # recover_plan drops a record it cannot verify, so a declared one here is not absent.
            yield f"rebuild_retag_record_refused:{ref}:git_effect_recovery_unproven"
        return
    if plan.facts.get("values", {}).get("release_request", {}).get("base"):
        yield f"rebuild_retag_maintenance:{ref}:retire"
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
