"""Validate and materialize bounded Git history attribution/signature repairs."""

import hashlib
import tempfile
from collections.abc import Mapping
from pathlib import Path
from typing import TYPE_CHECKING
from typing import Literal
from typing import TypedDict

from ethos.adapters.repo.commit.creation import configured_signer_fingerprint
from ethos.adapters.repo.commit.creation import create_signed_payload
from ethos.adapters.repo.git import git_common_dir
from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.git_object import read_objects
from ethos.adapters.repo.git_object import tag_message
from ethos.adapters.repo.git_object import unsigned_commit_payload
from ethos.adapters.repo.trust_anchor.verification import verify_commit_trust
from ethos.adapters.repo.trust_anchor.verification import verify_git_object_trust
from ethos.contracts.outcome import instance
from ethos.contracts.outcome import require
from ethos.repository.paradigm.parameters import seconds

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ethos.adapters.repo.git_object import ObjectType


class PreparedHistoryRepair(TypedDict):
    """Verified replacement tip and exact original-to-replacement object relation."""

    replacement: str
    mapping: dict[str, str]


def _headers(payload: bytes) -> tuple[list[bytes], bytes]:
    header, separator, message = payload.partition(b"\n\n")
    require(separator, "history_repair_payload_unavailable")
    blocks: list[bytes] = []
    for line in header.split(b"\n"):
        if line.startswith(b" "):
            require(blocks, "history_repair_header_invalid")
            blocks[-1] += b"\n" + line
        else:
            blocks.append(line)
    for key in (b"tree", b"author", b"committer"):
        require(
            sum(block.startswith(key + b" ") for block in blocks) == 1,
            "history_repair_header_invalid",
        )
    return blocks, message


def _parents(payload: bytes) -> tuple[str, ...]:
    return tuple(
        block.split(b" ", 1)[1].decode("ascii")
        for block in _headers(payload)[0]
        if block.startswith(b"parent ")
    )


def _identity(block: bytes) -> tuple[dict[str, str], bytes]:
    identity, separator, timestamp = block.split(b" ", 1)[1].rpartition(b"> ")
    name, opening, email = identity.rpartition(b" <")
    require(separator and opening, "history_repair_identity_invalid")
    return {"name": name.decode("utf-8"), "email": email.decode("utf-8")}, timestamp


def _correction(value: object) -> Mapping[str, object]:
    correction = instance(value, Mapping, "history_repair_correction_invalid")
    require(
        correction
        and not set(correction) - {"author", "committer", "resign", "remove_attribution_trailers"},
        "history_repair_correction_invalid",
    )
    if "resign" in correction:
        require(correction["resign"] is True, "history_repair_correction_invalid")
    if "remove_attribution_trailers" in correction:
        trailers = correction["remove_attribution_trailers"]
        require(
            isinstance(trailers, list)
            and bool(trailers)
            and all(
                isinstance(trailer, str)
                and trailer.startswith("Co-authored-by: ")
                and trailer.strip() == trailer
                and not any(character in trailer for character in "\r\n\x00")
                for trailer in trailers
            )
            and len(set(trailers)) == len(trailers),
            "history_repair_attribution_selection_invalid",
        )
    for role in ("author", "committer"):
        if role not in correction:
            continue
        pair = instance(correction[role], Mapping, "history_repair_correction_invalid")
        require(set(pair) == {"expected", "replacement"}, "history_repair_correction_invalid")
        # An expected email may be empty, to match a recorded `Name <>`; a replacement never is.
        for side, item in pair.items():
            require(
                isinstance(item, Mapping)
                and set(item) == {"name", "email"}
                and all(
                    isinstance(text, str)
                    and text.strip() == text
                    and (text or (side == "expected" and key == "email"))
                    and not any(char in text for char in "\r\n\x00<>")
                    for key, text in item.items()
                ),
                "history_repair_correction_invalid",
            )
    return correction


def replacement_payload(
    root: Path,
    payload: bytes,
    *,
    parents: tuple[str, ...],
    correction: Mapping[str, object] | None,
) -> bytes:
    """Allow only explicit attribution fields and position-preserving parent replacement."""
    blocks, message = _headers(payload)
    require(len(parents) == len(_parents(payload)), "history_repair_parent_count_changed")
    parent_values = iter(parents)
    selected = _correction(correction) if correction is not None else {}
    output = []
    for original in blocks:
        block = original
        key = block.split(b" ", 1)[0].decode("ascii")
        if key == "parent":
            block = b"parent " + next(parent_values).encode("ascii")
        elif key in {"author", "committer"} and key in selected:
            actual, timestamp = _identity(block)
            pair = instance(selected[key], Mapping, "history_repair_correction_invalid")
            require(actual == pair["expected"], "history_repair_expected_identity_mismatch")
            new = instance(pair["replacement"], Mapping, "history_repair_correction_invalid")
            block = f"{key} {new['name']} <{new['email']}> ".encode() + timestamp
        output.append(block)
    trailers = selected.get("remove_attribution_trailers")
    if isinstance(trailers, list):
        message = _remove_attribution_trailers(root, message, trailers)
    return b"\n".join(output) + b"\n\n" + message


def _remove_attribution_trailers(root: Path, message: bytes, trailers: list[str]) -> bytes:
    """Select native trailer semantics, then remove only exact authorized original lines."""
    observed = run_git(
        root,
        "interpret-trailers",
        "--only-trailers",
        "--only-input",
        "--no-divider",
        stdin=message,
        text=False,
    ).stdout.splitlines()
    selected = tuple(trailer.encode("utf-8") for trailer in trailers)
    require(
        all(observed.count(trailer) == 1 for trailer in selected),
        "history_repair_attribution_trailer_mismatch",
    )
    lines = message.splitlines(keepends=True)
    require(
        all(sum(line.rstrip(b"\r\n") == trailer for line in lines) == 1 for trailer in selected),
        "history_repair_attribution_trailer_ambiguous",
    )
    return b"".join(line for line in lines if line.rstrip(b"\r\n") not in selected)


def history_repair_scope(
    root: Path, old: str, *, corrections: Mapping[str, object]
) -> tuple[str, ...]:
    """Derive an exact affected DAG from existing objects without creating any object."""
    require(corrections, "history_repair_selection_required")
    graph = tuple(
        tuple(line.split())
        for line in run_git(
            root, "rev-list", "--parents", "--reverse", "--topo-order", old
        ).stdout.splitlines()
    )
    ordered = tuple(row[0] for row in graph)
    require(set(corrections) <= set(ordered), "history_repair_selection_not_reachable")
    selected_objects = tuple(oid for oid in ordered if oid in corrections)
    payloads = dict(
        zip(selected_objects, read_objects(root, selected_objects, kind="commit"), strict=True)
    )
    affected: set[str] = set()
    for oid, *parent_edges in graph:
        parents = tuple(parent_edges)
        inherited = any(parent in affected for parent in parents)
        if oid in corrections:
            payload = unsigned_commit_payload(payloads[oid])
            require(_parents(payload) == parents, "history_repair_parent_count_changed")
            selected = _correction(corrections[oid])
            replacement = replacement_payload(root, payload, parents=parents, correction=selected)
            if replacement == payload and not inherited:
                require(selected.get("resign") is True, "history_repair_no_effect")
                trust = verify_git_object_trust(root, oid, "commit")
                require(
                    trust["verdict"] != "pass"
                    or trust.get("fingerprint") != configured_signer_fingerprint(root),
                    "history_repair_no_effect",
                )
        if oid in corrections or inherited:
            affected.add(oid)
    return tuple(oid for oid in ordered if oid in affected)


def prepare_history_repair(
    root: Path, old: str, *, corrections: Mapping[str, object], recover: bool = False
) -> PreparedHistoryRepair:
    """Create a verified replacement DAG without moving local or remote refs."""
    affected = history_repair_scope(root, old, corrections=corrections)
    mapping: dict[str, str] = {}
    payloads = read_objects(root, affected, kind="commit")
    existing = signed_payloads(root) if recover else {}
    for oid, raw in zip(affected, payloads, strict=True):
        payload = unsigned_commit_payload(raw)
        replacement = replacement_payload(
            root,
            payload,
            parents=tuple(mapping.get(parent, parent) for parent in _parents(payload)),
            correction=_correction(corrections[oid]) if oid in corrections else None,
        )
        mapping[oid] = signed_once(root, replacement, existing)
    replacement = mapping[old]
    observed = validate_history_repair(root, old, replacement, corrections=corrections)
    require(observed == mapping, "history_repair_mapping_mismatch")
    return {"replacement": replacement, "mapping": mapping}


def signed_once(
    root: Path,
    payload: bytes,
    existing: Mapping[bytes, Sequence[str]],
    *,
    kind: Literal["commit", "tag"] = "commit",
) -> str:
    """Return the trusted object already signed over these bytes, or sign them now."""
    trusted = "annotated-tag" if kind == "tag" else "commit"
    matches = [
        oid
        for oid in existing.get(payload, ())
        if verify_git_object_trust(root, oid, trusted)["verdict"] == "pass"
    ]
    require(len(matches) <= 1, "history_repair_recovery_ambiguous")
    return matches[0] if matches else create_signed_payload(root, payload, kind=kind)


def signed_payloads(root: Path) -> dict[bytes, list[str]]:
    """Find every signed commit and tag by its unsigned bytes, those of a lost ACK included."""
    inventory = run_git(
        root,
        "cat-file",
        "--batch-all-objects",
        "--unordered",
        "--batch-check=%(objectname) %(objecttype)",
        timeout=seconds("git_history"),
    )
    kinds: dict[str, ObjectType] = {
        oid: kind
        for oid, kind in (line.split() for line in inventory.stdout.splitlines())
        if kind in {"commit", "tag"}
    }
    existing: dict[bytes, list[str]] = {}
    raws = read_objects(root, tuple(kinds), kind=tuple(kinds.values()))
    for (oid, kind), raw in zip(kinds.items(), raws, strict=True):
        header = raw.partition(b"\n\n")[0]
        payload = (
            unsigned_commit_payload(raw)
            if kind == "commit"
            else b"%b\n\n%b" % (header, tag_message(raw))
        )
        if payload and payload != raw:
            existing.setdefault(payload, []).append(oid)
    return existing


def validate_history_repair(
    root: Path, old: str, new: str, *, corrections: Mapping[str, object]
) -> dict[str, str]:
    """Reconstruct and verify the replacement relation from actual DAGs, not a claimed map."""
    mapping = observe_history_repair_mapping(root, old, new, corrections=corrections)
    trust = verify_commit_trust(root, tuple(mapping.values()))
    require(trust["verdict"] == "pass", "history_repair_signature_untrusted")
    return mapping


def observe_history_repair_mapping(
    root: Path, old: str, new: str, *, corrections: Mapping[str, object]
) -> dict[str, str]:
    """Observe exact payload conservation for selection, without asserting signature trust."""
    affected = set(history_repair_scope(root, old, corrections=corrections))
    ordered = (*affected, *run_git(root, "rev-list", new, f"^{old}").stdout.splitlines())
    payloads = {
        oid: unsigned_commit_payload(raw)
        for oid, raw in zip(ordered, read_objects(root, ordered, kind="commit"), strict=True)
    }
    mapping: dict[str, str] = {}
    inverse: dict[str, str] = {}
    pending = [(old, new)]
    while pending:
        previous, current = pending.pop()
        if previous not in affected:
            require(previous == current, "history_repair_unselected_object_changed")
            continue
        require(previous != current, "history_repair_selected_object_unchanged")
        if previous in mapping:
            require(mapping[previous] == current, "history_repair_mapping_ambiguous")
            continue
        require(
            current not in inverse or inverse[current] == previous,
            "history_repair_mapping_not_bijective",
        )
        if current not in payloads:
            # A corrected object shared with earlier repair lineage can already be an ancestor of
            # old, outside `rev-list new ^old`; read only that object on demand.
            payloads[current] = unsigned_commit_payload(
                read_objects(root, (current,), kind="commit")[0]
            )
        payload, actual = payloads[previous], payloads[current]
        parents, replacements = _parents(payload), _parents(actual)
        require(len(parents) == len(replacements), "history_repair_parent_count_changed")
        expected = replacement_payload(
            root,
            payload,
            parents=replacements,
            correction=_correction(corrections[previous]) if previous in corrections else None,
        )
        require(actual == expected, "history_repair_payload_changed")
        mapping[previous], inverse[current] = current, previous
        pending.extend(zip(parents, replacements, strict=True))
    require(set(mapping) == affected, "history_repair_mapping_incomplete")
    return mapping


def conserved_payload_commits(
    root: Path, *, baseline: str, proposed: str, introduced: tuple[str, ...]
) -> frozenset[str]:
    """Return introduced commits whose unsigned payload equals one reachable from `baseline`.

    A commit's identity is the digest of its unsigned payload with each parent line replaced by
    the parent's identity; equal identities are the conservation `observe_history_repair_mapping`
    proves pairwise with no correction.
    """
    if not introduced:
        return frozenset()
    known = set(_payload_identities(root, baseline).values())
    proposed_identities = _payload_identities(root, proposed)
    return frozenset(commit for commit in introduced if proposed_identities.get(commit) in known)


def _payload_identities(root: Path, tip: str) -> dict[str, str]:
    """Map every commit reachable from `tip` to its parent-relative unsigned payload digest."""
    ordered = tuple(run_git(root, "rev-list", "--reverse", "--topo-order", tip).stdout.splitlines())
    identities: dict[str, str] = {}
    for oid, raw in zip(ordered, read_objects(root, ordered, kind="commit"), strict=True):
        payload = unsigned_commit_payload(raw)
        observed = _parents(payload)
        if any(parent not in identities for parent in observed):
            continue
        parents = tuple(identities[parent] for parent in observed)
        identities[oid] = hashlib.sha256(
            replacement_payload(root, payload, parents=parents, correction=None)
        ).hexdigest()
    return identities


def history_repair_coordinates(
    root: Path, old: str, *, corrections: Mapping[str, object], reason: str, backup: Path
) -> dict[str, object]:
    """Bind explicit repair intent to a native verified original-object bundle."""
    require(reason.strip(), "history_repair_reason_required")
    require(
        backup.is_absolute() and backup.is_file() and not backup.is_symlink(),
        "history_repair_backup_required",
    )
    require(backup.resolve() == backup, "history_repair_backup_path_invalid")
    data = backup.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    header, separator, _pack = data.partition(b"\n\n")
    require(
        separator and not any(line.startswith(b"-") for line in header.splitlines()),
        "history_repair_backup_not_self_contained",
    )
    verified = run_git(root, "bundle", "verify", str(backup), check=False)
    require(verified.returncode == 0, "history_repair_backup_invalid")
    heads = run_git(root, "bundle", "list-heads", str(backup)).stdout.splitlines()
    require(
        any(line.split(" ", 1)[0] == old for line in heads), "history_repair_backup_missing_head"
    )
    with tempfile.TemporaryDirectory(
        prefix="ethos-history-restore-", dir=git_common_dir(root)
    ) as temporary:
        restore_backup(root, backup, Path(temporary), (old,))
    require(
        hashlib.sha256(backup.read_bytes()).hexdigest() == digest, "history_repair_backup_changed"
    )
    affected = history_repair_scope(root, old, corrections=corrections)
    return {
        "corrections": dict(corrections),
        "reason": reason,
        "backup": {"path": str(backup), "sha256": digest},
        "affected_count": len(affected),
    }


def restore_backup(root: Path, backup: Path, target: Path, revisions: tuple[str, ...]) -> None:
    """Restore a bundle into a bare repository and check each revision's whole closure there.

    The target has no alternates, so an object that only the source repository holds is missing.
    """
    object_format = run_git(root, "rev-parse", "--show-object-format").stdout.strip()
    for command in (
        ("init", "--bare", "--template=", f"--object-format={object_format}"),
        ("bundle", "unbundle", str(backup)),
        ("fsck", "--full", "--no-dangling", *revisions),
    ):
        restored = run_git(target, *command, check=False, timeout=seconds("git_history"))
        require(restored.returncode == 0, "history_repair_backup_not_recoverable")
