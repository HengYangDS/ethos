"""Compile one explicit repository-native publication topology."""

import re
from collections.abc import Callable
from collections.abc import Mapping
from fnmatch import fnmatchcase
from functools import partial
from pathlib import Path
from typing import Any
from typing import cast

from ethos.contracts.branch.roles import ISSUE_DATA_REF
from ethos.contracts.branch.roles import ROLE_ACCEPTED_ROOT
from ethos.contracts.branch.roles import ROLE_ISSUE_DATA
from ethos.contracts.branch.roles import ROLE_OTHER
from ethos.contracts.branch.roles import ROLE_RELEASE_ROOT
from ethos.contracts.branch.roles import BranchRolePolicy

_REMOTE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
_IDENTIFIER = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
# Retired fields refuse by name until `lane repair-paradigm` removes them: a peer's web
# repository is local connection metadata, and publish admits the proof Attestation itself.
RETIRED_PUBLICATION_FIELDS = ("local_verification_command", "local_installation_command")
RETIRED_PEER_FIELDS = ("forge_repository",)
_DECLARATION_FIELDS = frozenset(("peers", "transport_tags", *RETIRED_PUBLICATION_FIELDS))
_PEER_FIELDS = frozenset(
    ("id", "provider", "role", "git_remote", "capabilities", "ci_surface", *RETIRED_PEER_FIELDS)
)
_REQUIRED_CAPABILITIES = frozenset(("repository", "publication"))
_ALLOWED_CAPABILITIES = frozenset((*_REQUIRED_CAPABILITIES, "ci_cd"))
PROPOSAL_REF = "proposal_ref"
LEGACY_ROLE_REF = "legacy_role_ref"
_BRANCH_PUBLICATION_ROLES = frozenset((ROLE_ACCEPTED_ROOT, PROPOSAL_REF, ROLE_RELEASE_ROOT))
ROLE_RELEASE_PUBLICATION = "release_publication"
_TRANSPORT_PUBLICATION = "object_transport"
_REVIEW_OBJECT_ROLES = frozenset((PROPOSAL_REF, LEGACY_ROLE_REF, _TRANSPORT_PUBLICATION))
# The roles of a release ref: the release branch and a release tag.
RELEASE_REF_ROLES = frozenset((ROLE_RELEASE_ROOT, ROLE_RELEASE_PUBLICATION))
_REPOSITORY_PROOF_ROLES = frozenset(
    (ROLE_ACCEPTED_ROOT, ROLE_RELEASE_ROOT, ROLE_RELEASE_PUBLICATION)
)


def publication_proof_selection(role: str) -> str:
    """Return the sole proof selection mode for one publication lifecycle role."""
    if role in _REVIEW_OBJECT_ROLES:
        return "review_object"
    return "repository_transition" if role in _REPOSITORY_PROOF_ROLES else "current_commitment"


def publication_ref_role(
    policy: BranchRolePolicy,
    target_ref: str,
    release_tags: tuple[str, ...],
    transport_tags: tuple[str, ...] = (),
) -> tuple[str, str, bool]:
    """Resolve destination meaning with exact roles ahead of prefix projections."""
    if target_ref.startswith("refs/heads/"):
        branch = target_ref.removeprefix("refs/heads/")
        role = policy.role_for_branch(branch)
        if (
            role == ROLE_OTHER
            and policy.proposal_branch_prefix
            and branch.startswith(policy.proposal_branch_prefix)
        ):
            role = PROPOSAL_REF
        return "branch", role, role in _BRANCH_PUBLICATION_ROLES
    if target_ref.startswith("refs/tags/"):
        tag = target_ref.removeprefix("refs/tags/")
        if any(fnmatchcase(tag, pattern) for pattern in release_tags):
            return "tag", ROLE_RELEASE_PUBLICATION, True
        allowed = any(fnmatchcase(tag, pattern) for pattern in transport_tags)
        return "tag", _TRANSPORT_PUBLICATION if allowed else ROLE_OTHER, allowed
    if ISSUE_DATA_REF.fullmatch(target_ref):
        return "issue_data", ROLE_ISSUE_DATA, False
    return "unknown", ROLE_OTHER, False


def publication_target_ref_for_source(policy: BranchRolePolicy, branch: str) -> str:
    """Project a local source branch onto an admitted remote branch role."""
    target = policy.proposal_branch_for_source(branch) or branch
    ref = f"refs/heads/{target}"
    return ref if publication_ref_role(policy, ref, ())[2] else ""


def publication_topology(
    root: Path, config: Mapping[str, Any], *, path_state: Callable[[str], str] | None = None
) -> dict[str, object]:
    """Compile and validate the repository's sole publication declaration; absence is no peers.

    A path that the declaration names is judged under the root, or by `path_state` when the
    caller judges another tree.
    """
    path_state = path_state or partial(_repository_path_state, root)
    raw = config.get("publication", {})
    if not isinstance(raw, Mapping) or set(raw) - _DECLARATION_FIELDS:
        return _topology(peers=(), gaps=("publication_topology_declaration_invalid",))
    try:
        transport_tags = publication_transport_tags(config)
    except ValueError as error:
        return _topology(peers=(), gaps=(str(error),))
    raw_peers = raw.get("peers", [])
    if not isinstance(raw_peers, list):
        return _topology(peers=(), gaps=("publication_topology_declaration_invalid",))
    retired = [field for field in RETIRED_PUBLICATION_FIELDS if field in raw]
    retired.extend(
        field
        for raw_peer in raw_peers
        if isinstance(raw_peer, Mapping)
        for field in RETIRED_PEER_FIELDS
        if field in raw_peer
    )
    gaps = [f"publication_declaration_field_retired:{field}" for field in retired]
    peers: list[dict[str, object]] = []
    for index, raw_peer in enumerate(raw_peers):
        peer, peer_gaps = _compile_peer(path_state, raw_peer, index=index)
        peers.append(peer)
        gaps.extend(peer_gaps)
    gaps.extend(_duplicate_peer_gaps(peers))
    return _topology(
        peers=tuple(peers), gaps=tuple(dict.fromkeys(gaps)), transport_tags=transport_tags
    )


def publication_transport_tags(config: Mapping[str, object]) -> tuple[str, ...]:
    """Read declared object-transport scopes without treating invalid input as absence."""
    publication = config.get("publication", {})
    entries = publication.get("transport_tags", []) if isinstance(publication, Mapping) else []
    if (
        not isinstance(entries, list)
        or any(
            not isinstance(entry, str) or not entry or entry != entry.strip() for entry in entries
        )
        or len(entries) != len(set(entries))
    ):
        message = "publication_transport_tags_invalid"
        raise ValueError(message)
    return tuple(entries)


def publication_ref_admission(
    topology: Mapping[str, object],
    *,
    policy: BranchRolePolicy,
    target_ref: str,
    release_tags: tuple[str, ...],
    remote_name: str,
    retire: bool = False,
) -> dict[str, object]:
    """Resolve and admit one complete remote ref through the positive topology.

    A retirement may name a branch with no current role. Each peer's retirement admission
    deletes it only as a legacy role ref, so it binds no content proof here.
    """
    gaps = _strings(topology.get("required_gaps"))
    ref_kind, role, allowed = publication_ref_role(
        policy, target_ref, release_tags, tuple(_strings(topology.get("transport_tags")))
    )
    if retire and ref_kind == "branch" and role == ROLE_OTHER:
        role, allowed = LEGACY_ROLE_REF, True
    if not allowed:
        gaps.append(f"publication_ref_unavailable:{ref_kind}:{role}:{target_ref}")
    elif not remote_name:
        gaps.append("publication_remote_name_missing")
    elif not gaps and remote_name not in topology_remotes(topology).values():
        gaps.append(f"publication_remote_target_unknown:{remote_name}")
    gaps = list(dict.fromkeys(gaps))
    return {
        "target_ref": target_ref,
        "ref_kind": ref_kind,
        "role": role,
        "proof_selection": publication_proof_selection(role),
        "allowed_effect": "git.ref.compare-and-swap" if allowed else "",
        "remote_name": remote_name,
        "declared_remote_names": sorted(set(topology_remotes(topology).values())),
        "remote_mutation_allowed": not gaps,
        "state": "eligible" if not gaps else "unavailable",
        "enforcement_gaps": gaps,
    }


def publication_ref_transition(
    admission: Mapping[str, object],
    *,
    observed: str,
    desired: str,
    zero: str,
    fast_forward: bool,
    repaired: bool = False,
) -> dict[str, object]:
    """Resolve one observed ref into the sole admitted exact-CAS transition."""
    ref_kind = str(admission.get("ref_kind") or "unknown")
    admitted = admission.get("remote_mutation_allowed") is True
    current = observed == desired
    create = observed == zero
    advance = ref_kind == "branch" and fast_forward
    replace = ref_kind == "branch" and repaired
    eligible = admitted and (current or create or advance or replace)
    state = (
        "current"
        if admitted and current
        else "create"
        if admitted and create
        else "advance"
        if admitted and advance
        else "repair"
        if admitted and replace
        else "divergent"
        if admitted
        else "unavailable"
    )
    return {
        "target_ref": str(admission.get("target_ref") or ""),
        "ref_kind": ref_kind,
        "role": str(admission.get("role") or ROLE_OTHER),
        "observed": observed,
        "desired": desired,
        "state": state,
        "effect_allowed": eligible,
    }


def topology_remotes(topology: Mapping[str, object]) -> dict[str, str]:
    """Return peer IDs and their explicitly declared Git remote names."""
    remotes = topology.get("remotes")
    rows = remotes if isinstance(remotes, list) else []
    return {
        str(peer.get("id") or ""): str(peer.get("git_remote") or "")
        for peer in rows
        if isinstance(peer, Mapping) and peer.get("id") and peer.get("git_remote")
    }


def select_publication_peers(
    remotes: Mapping[str, str], requested: tuple[str, ...]
) -> tuple[dict[str, str], list[str]]:
    """Select declared IDs without treating peer availability as authorization."""
    if not requested:
        return dict(remotes), []
    seen: set[str] = set()
    gaps: list[str] = []
    for peer_id in requested:
        if peer_id in seen:
            gaps.append(f"publication_peer_duplicate:{peer_id}")
        elif peer_id not in remotes:
            gaps.append(f"publication_peer_unknown:{peer_id}")
        seen.add(peer_id)
    selected = {peer_id: remote for peer_id, remote in remotes.items() if peer_id in seen}
    return selected, gaps


def _compile_peer(
    path_state: Callable[[str], str], raw: object, *, index: int
) -> tuple[dict[str, object], list[str]]:
    if not isinstance(raw, Mapping) or set(raw) - _PEER_FIELDS:
        return {}, [f"publication_topology_peer_declaration_invalid:{index}"]
    if (
        any(not isinstance(raw.get(field), str) for field in ("provider", "role"))
        or any(field in raw and not isinstance(raw[field], str) for field in ("id", "git_remote"))
        or not isinstance(raw.get("capabilities"), list)
    ):
        return {}, [f"publication_topology_peer_declaration_invalid:{index}"]
    provider = str(raw["provider"])
    peer_id = str(raw.get("id", provider))
    role = str(raw["role"])
    remote = str(raw.get("git_remote", peer_id))
    raw_capabilities = cast("list[object]", raw.get("capabilities"))
    if any(not isinstance(item, str) for item in raw_capabilities):
        return {}, [f"publication_topology_peer_declaration_invalid:{index}"]
    capabilities = list(dict.fromkeys(str(item) for item in raw_capabilities))
    ci_surface = raw.get("ci_surface", "")
    if not isinstance(ci_surface, str):
        return {}, [f"publication_topology_peer_declaration_invalid:{index}"]
    peer = {
        "id": peer_id,
        "provider": provider,
        "role": role,
        "git_remote": remote,
        "ci_surface": ci_surface,
        "capabilities": capabilities,
    }
    return peer, _peer_gaps(path_state, peer)


def _peer_gaps(path_state: Callable[[str], str], peer: Mapping[str, object]) -> list[str]:
    peer_id = str(peer["id"])
    gaps = [
        f"publication_topology_peer_{field}_invalid:{value}"
        for field in ("id", "provider", "role")
        if not (value := str(peer[field])) or _IDENTIFIER.fullmatch(value) is None
    ]
    remote = str(peer["git_remote"])
    if not remote or _REMOTE.fullmatch(remote) is None:
        gaps.append(f"publication_topology_peer_git_remote_invalid:{remote}")
    capabilities = set(cast("list[str]", peer["capabilities"]))
    if not _REQUIRED_CAPABILITIES.issubset(capabilities) or capabilities - _ALLOWED_CAPABILITIES:
        gaps.append(f"publication_topology_peer_capabilities_invalid:{peer_id}")
    ci_surface = str(peer["ci_surface"])
    if "ci_cd" in capabilities:
        gap = _peer_ci_surface_gap(path_state, peer_id, ci_surface)
        if gap:
            gaps.append(gap)
    elif ci_surface:
        gaps.append(f"publication_topology_peer_ci_surface_without_capability:{peer_id}")
    return gaps


def _peer_ci_surface_gap(path_state: Callable[[str], str], peer_id: str, ci_surface: str) -> str:
    if not ci_surface:
        return f"publication_topology_peer_ci_surface_missing:{peer_id}"
    state = path_state(ci_surface)
    return state and f"publication_topology_peer_ci_surface:{peer_id}_{state}:{ci_surface}"


def _duplicate_peer_gaps(peers: list[dict[str, object]]) -> list[str]:
    gaps: list[str] = []
    for field in ("id", "git_remote"):
        values = [str(peer.get(field) or "") for peer in peers if peer.get(field)]
        gaps.extend(
            f"publication_topology_peer_{field}_duplicate:{value}"
            for value in dict.fromkeys(values)
            if values.count(value) > 1
        )
    return gaps


def _repository_path_state(root: Path, value: str) -> str:
    """Return '' for one regular file at a relative path inside the root, else what is wrong."""
    relative, resolved_root = Path(value), root.resolve()
    resolved = (resolved_root / relative).resolve()
    if relative.is_absolute() or not resolved.is_relative_to(resolved_root):
        return "path_escape"
    if not resolved.exists():
        return "missing"
    return "" if resolved.is_file() else "not_regular"


def _topology(
    *,
    peers: tuple[dict[str, object], ...],
    gaps: tuple[str, ...],
    transport_tags: tuple[str, ...] = (),
) -> dict[str, object]:
    retired = any(gap.startswith("publication_declaration_field_retired:") for gap in gaps)
    return {
        "kind": "ethos_publication_topology",
        "state": "ready" if not gaps else "invalid",
        "next_action": "ethos lane repair-paradigm --apply --json" if retired else "",
        "ref_admission": {
            "branch_roles": sorted(_BRANCH_PUBLICATION_ROLES),
            "tag_role": ROLE_RELEASE_PUBLICATION,
            "allowed_effect": "git.ref.compare-and-swap",
        },
        "remotes": list(peers),
        "transport_tags": list(transport_tags),
        "required_gaps": list(gaps),
    }


def _strings(value: object) -> list[str]:
    return [str(item) for item in value] if isinstance(value, (list, tuple)) else []
