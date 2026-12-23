"""Verify a recorded rebuild without its key, and tell what became of each original.

A result record names the pair of every rewritten commit and tag and the old and new value of every
ref. The record in the accepted tree authorizes exactly those refs, each pair conserves every header
but its links and signature, each link follows the pairs, each tree and text changed only as a
rebuild may change it, each new object is signed by a trusted key, and no text, header or path of
what publishes names a private address. The originals are read from the side repository, so the
answer stays the same after the owner's garbage collection; without them it is unknown. A verdict is
kept beside them for the same result, trust anchor and rules, and the head's own signature is
verified every time.
"""

import json
from contextlib import suppress
from typing import TYPE_CHECKING
from typing import NamedTuple
from typing import cast

from ethos.adapters.repo.attestation_lifetime import REBUILD_KEY
from ethos.adapters.repo.commit.rebuild.conservation import require_conserved
from ethos.adapters.repo.commit.rebuild.objects import renamed_header
from ethos.adapters.repo.commit.rebuild.originals import History
from ethos.adapters.repo.commit.rebuild.originals import original_history
from ethos.adapters.repo.commit.rebuild.originals import reached_objects
from ethos.adapters.repo.commit.rebuild.originals import tree_paths
from ethos.adapters.repo.commit.rebuild.side_store import require_originals
from ethos.adapters.repo.commit.rebuild.side_store import side_repository
from ethos.adapters.repo.commit.signature import ATTEMPT
from ethos.adapters.repo.commit.signature import RESULT
from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.git_effect_observation import compile_observed_git_effect
from ethos.adapters.repo.git_object import object_types
from ethos.adapters.repo.git_object import read_objects
from ethos.adapters.repo.trust_anchor.verification import verify_git_object_trust
from ethos.adapters.store.durable import replace_durably
from ethos.contracts.outcome import require
from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.contracts.plan import GitEffect
from ethos.contracts.plan import GitRefUpdate
from ethos.contracts.plan import TransitionPlan
from ethos.contracts.semantic import canonical_json_digest
from ethos.contracts.value import mutable_json
from ethos.repository.rebuild_record import parse_record

if TYPE_CHECKING:
    from collections.abc import Iterable
    from collections.abc import Iterator
    from pathlib import Path

    from ethos.adapters.repo.git_object import ObjectType
    from ethos.contracts.semantic import Attestation

# A rollback's record stands beside the rebuild's, under the same lifetime.
UNDONE = "/rollback"
# Raise it when a rule below changes, so that no verdict of the older rules is taken.
_RULES = 2


class Rebuilt(NamedTuple):
    """One recorded rebuild: its coordinates, its pairs and each ref's old and new value."""

    coordinates: dict[str, object]
    pairs: dict[str, str]
    refs: dict[str, tuple[str, str]]

    @property
    def identity(self) -> str:
        """The record's own `id`."""
        return str(self.coordinates["rebuild"])

    @property
    def olds(self) -> dict[str, str]:
        """Each declared ref's old value, kept refs included."""
        return cast("dict[str, str]", self.coordinates["olds"])


def rebuild_coordinates(record: Attestation) -> dict[str, object]:
    """Return an attempt's or result's coordinates once the record binds them completely."""
    coordinates = mutable_json(record.payload.body.get("coordinates"))
    require(
        isinstance(coordinates, dict)
        and record.predicate in {ATTEMPT, RESULT}
        and record.payload.kind == record.predicate
        and record.verdict == "pass"
        and record.verifier == coordinates.get("actor")
        and record.subject.removesuffix(UNDONE) == f"{REBUILD_KEY}{coordinates.get('rebuild')}"
        and record.facts_digest == canonical_json_digest(coordinates),
        "rebuild_evidence_invalid",
    )
    return cast("dict[str, object]", coordinates)


def recorded_rebuild(result: Attestation) -> Rebuilt:
    """Read a result record; nothing in it is verified against the repository yet."""
    body = result.payload.body
    pairs, refs = mutable_json(body.get("pairs")), mutable_json(body.get("refs"))
    require(isinstance(pairs, dict) and isinstance(refs, dict), "rebuild_evidence_invalid")
    named = cast("dict[str, list[str]]", refs)
    values = {ref: (old, new) for ref, (old, new) in named.items()}
    return Rebuilt(rebuild_coordinates(result), cast("dict[str, str]", pairs), values)


def rebuild_plan(root: Path, rebuilt: Rebuilt, *, undo: bool = False) -> TransitionPlan:
    """Compile the one ref transaction that moves every declared ref, or its exact inverse."""
    coordinates = rebuilt.coordinates
    accepted = str(coordinates["accepted_ref"])
    moves = {
        ref: GitRefUpdate(expected=old, desired=new) for ref, (old, new) in rebuilt.refs.items()
    }
    updates = {ref: move.inverse() for ref, move in moves.items()} if undo else moves
    return compile_observed_git_effect(
        root,
        None,
        GitEffect(updates=updates),
        head=updates[accepted].expected,
        policy={
            "operation": "commit.identity-replace",
            "actor": coordinates["actor"],
            "subject": f"{REBUILD_KEY}{rebuilt.identity}{UNDONE if undo else ''}",
            "accepted_ref": accepted,
        },
        values={"rebuild": canonical_json_digest(coordinates)},
    )


def verified_rebuild(root: Path, result: Attestation) -> Rebuilt:
    """Verify one result record against the repository and its originals, or take its verdict."""
    rebuilt = recorded_rebuild(result)
    require_originals(root, rebuilt.identity, rebuilt.olds)
    head = rebuilt.refs[str(rebuilt.coordinates["accepted_ref"])][1]
    trust = verify_git_object_trust(root, head, "commit")
    require(trust["verdict"] == "pass", "rebuild_signature_untrusted")
    anchors = (trust["trust_anchor_sha256"], trust["revocation_sha256"])
    stamp = canonical_json_digest({"result": result.id, "anchors": anchors, "rules": _RULES})
    verdict = side_repository(root, rebuilt.identity).with_name("verified.json")
    # A verdict that cannot be read is none, and the check runs again.
    with suppress(OSError, ValueError):
        if json.loads(verdict.read_text(encoding="utf-8")) == stamp:
            return rebuilt
    _require_authorized(root, rebuilt, head)
    _require_conserved(root, rebuilt)
    originals = side_repository(root, rebuilt.identity)
    before = original_history(originals, tuple(dict.fromkeys(rebuilt.olds.values())))
    after = original_history(root, tuple(dict.fromkeys(_heads(rebuilt))))
    require_conserved(before, after, rebuilt.pairs)
    kept = [old for ref, old in rebuilt.olds.items() if ref not in rebuilt.refs]
    private = (*private_places(after, after.headers), *private_places(before, kept))
    require(not private, "rebuild_private_address")
    with suppress(OSError):
        replace_durably(verdict, json.dumps(stamp).encode())
    return rebuilt


def private_places(history: History, starts: Iterable[str]) -> Iterator[str]:
    """Name each commit or tag whose text or header names a private address, then `path` for a path.

    Everything that the starts reach is read; a path itself is not repeated.
    """
    private = load_repository_paradigm().names_private_address
    live = reached_objects(history.links, starts)
    yield from (
        item.object for item in history.sightings if item.oid in live and private(item.text)
    )
    yield from (oid for oid, text in history.headers.items() if oid in live and private(text))
    for path in tree_paths(history, [oid for oid in history.commits if oid in live]):
        # What follows a dot would join the address before it, as in `<address>.tar.gz`.
        if any(private(path[:at]) for at, letter in enumerate(f"{path}.") if letter == "."):
            yield "path"


def admitted_rebuild_plan(root: Path, result: Attestation, actor: str) -> TransitionPlan:
    """Return a verified result's plan, compiled again rather than trusted, for its own actor."""
    rebuilt = verified_rebuild(root, result)
    require(rebuilt.coordinates["actor"] == actor, "signature_repair_actor_mismatch")
    plan = TransitionPlan.model_validate(mutable_json(result.payload.body.get("plan")))
    require(
        result.predicate == RESULT
        and result.plan_digest
        == plan.digest
        == rebuild_plan(root, rebuilt, undo=result.subject.endswith(UNDONE)).digest,
        "signature_repair_plan_mismatch",
    )
    return plan


def _heads(rebuilt: Rebuilt) -> list[str]:
    return [new for _old, new in rebuilt.refs.values() if set(new) != {"0"}]


def _require_authorized(root: Path, rebuilt: Rebuilt, head: str) -> None:
    """The record is the same blob before and after, and the refs are what it declares."""
    path, blob = str(rebuilt.coordinates["record"]), rebuilt.coordinates["record_blob"]
    originals = side_repository(root, rebuilt.identity)
    places = ((originals, str(rebuilt.coordinates["old"])), (root, head))
    found = {
        run_git(at, "rev-parse", f"{oid}:{path}", check=False).stdout.strip() for at, oid in places
    }
    require(found == {blob}, "rebuild_record_changed_in_image")
    record = parse_record(run_git(root, "cat-file", "blob", str(blob)).stdout)
    removed = "0" * len(head)
    declared = {
        ref: removed if item.disposition == "retire" else rebuilt.pairs.get(rebuilt.olds[ref])
        for ref, item in record.refs.items()
        if item.disposition != "keep"
    }
    require(
        record.id == rebuilt.identity
        and rebuilt.refs == {ref: (rebuilt.olds[ref], new) for ref, new in declared.items()},
        "rebuild_ref_set_mismatch",
    )


def _require_conserved(root: Path, rebuilt: Rebuilt) -> None:
    """Each pair keeps every header but its tree, links and signature, and is signed today."""
    originals, pairs = side_repository(root, rebuilt.identity), rebuilt.pairs
    order = tuple(pairs)
    kinds = object_types(originals, order)
    types = cast("tuple[ObjectType, ...]", tuple(kinds[oid] for oid in order))
    before = read_objects(originals, order, kind=types)
    after = read_objects(root, tuple(pairs.values()), kind=types)
    require(
        len(set(pairs.values())) == len(pairs)
        and all(
            _lines(old, pairs) == _lines(new, {}) for old, new in zip(before, after, strict=True)
        ),
        "rebuild_pair_not_conserved",
    )
    for kind, name in (("commit", "commit"), ("tag", "annotated-tag")):
        signed = tuple(new for old, new in pairs.items() if kinds[old] == kind)
        trust = verify_git_object_trust(root, signed, name) if signed else {"verdict": "pass"}
        require(trust["verdict"] == "pass", "rebuild_signature_untrusted")


def _lines(raw: bytes, pairs: dict[str, str]) -> list[bytes]:
    header = renamed_header(raw, pairs)
    return [line for line in header.split(b"\n") if not line.startswith(b"tree ")]
