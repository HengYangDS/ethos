"""Observe one head's hosted runs on every CI peer: an observation, which mints no authority.

A CI peer is a declared publication peer with the `ci_cd` capability. Each peer is read on its
own, so two peers that disagree stay two facts, and a repository that declares no CI peer has no
hosted plane to observe. The observation is read each time and stored nowhere. With `rehearsal`,
the binding's rehearsal peer is read too, and the observation carries its member; the member is
no entry of `observation_gaps`, so no verdict, gap or next action moves with it.
"""

from collections.abc import Mapping
from typing import TYPE_CHECKING
from typing import cast

from ethos.adapters.mutation.publication.hosted_runs import observe_hosted_runs
from ethos.adapters.mutation.publication.rehearsal import observe_release_rehearsal
from ethos.contracts.branch.roles import RELEASE_REHEARSAL_KEY
from ethos.contracts.codes.gaps import repair_for
from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.normalization.coercion import string_sequence
from ethos.repository.release.configuration import release_config
from ethos.repository.release.publication import publication_topology

if TYPE_CHECKING:
    from pathlib import Path

    from ethos.result import EthosResult

# The gap that names each peer state other than a pass, in the order that decides the whole
# observation: a peer that failed or holds no run decides it, and one that is not readable, holds
# a job that no runner took or still runs leaves it open.
HOSTED_GAPS = {
    "failed": "hosted_run_failed",
    "no_run": "hosted_run_missing",
    "unknown": "hosted_run_unknown",
    "unacquired": "hosted_run_unacquired",
    "running": "hosted_run_running",
}
OPEN_HOSTED_GAPS = frozenset({"hosted_run_unknown", "hosted_run_unacquired", "hosted_run_running"})
# The step for a publication declaration that cannot be observed and names no repair.
_DECLARATION = "repair the publication declaration, then observe again"
# The rule that names a rehearsal whose state is not a pass, and the obligation that arms it.
REHEARSAL_GAP = "release_rehearsal_unproven"
REHEARSAL_OBLIGATION = "release-rehearsal"


def _state(observed: Mapping[str, object]) -> str:
    """Read one peer's state; one that no gap names is unknown, never left out as a pass."""
    state = str(observed["state"])
    return state if state == "passed" or state in HOSTED_GAPS else "unknown"


def hosted_observation(root: Path, head: str, *, rehearsal: bool = False) -> dict[str, object]:
    """Read each CI peer's runs of one exact commit and name every peer that did not pass.

    With `rehearsal`, the rehearsal member is read from the peer the binding names, when it
    names one; the member states its own gap and leaves the observation's facts untouched.
    """
    try:
        declared = release_config(root)
        topology = publication_topology(root, declared)
    except ValueError as error:
        topology, declared = {"required_gaps": [str(error)]}, {}
    invalid = string_sequence(topology["required_gaps"])
    if invalid:
        # The topology's own repair comes first, then the first repair that the registry holds
        # for one of the gaps, which come as they were found, then a general step. The
        # observation carries it, so each of its readers has a step.
        registered = next(filter(None, map(repair_for, invalid)), "")
        step = str(topology.get("next_action") or "") or registered or _DECLARATION
        observed = {"head": head, "state": "topology_invalid", "peers": {}}
        return {**observed, "observation_gaps": invalid, "next_action": step}
    remotes = cast("list[dict[str, object]]", topology["remotes"])
    peers = {
        str(peer["id"]): observe_hosted_runs(
            root, str(peer["git_remote"]), str(peer["provider"]), head
        )
        for peer in remotes
        if "ci_cd" in string_sequence(peer["capabilities"])
    }
    states = {peer: _state(observed) for peer, observed in peers.items()}
    found = set(states.values())
    observation: dict[str, object] = {
        "head": head,
        "state": next((state for state in HOSTED_GAPS if state in found), "passed")
        if peers
        else "no_ci_peer",
        "peers": peers,
        # The gaps come in the order that decides, so the first names the deciding peer.
        "observation_gaps": [
            f"{gap}:{peer}"
            for state, gap in HOSTED_GAPS.items()
            for peer, read in states.items()
            if read == state
        ],
    }
    member = _rehearsal_member(root, head, declared, remotes) if rehearsal else None
    return observation if member is None else {**observation, "rehearsal": member}


def _rehearsal_member(
    root: Path,
    head: str,
    declared: Mapping[str, object],
    remotes: list[dict[str, object]],
) -> dict[str, object] | None:
    """Read the named peer's rehearsal; a table whose peer does not resolve states `unknown`."""
    release = declared.get("release")
    if not isinstance(release, Mapping) or RELEASE_REHEARSAL_KEY not in release:
        return None
    entry = release[RELEASE_REHEARSAL_KEY]
    peer_id = entry.get("peer") if isinstance(entry, Mapping) else None
    peer = next(
        (peer for peer in remotes if isinstance(peer_id, str) and peer.get("id") == peer_id),
        None,
    )
    if peer is None:
        return {
            "peer": peer_id if isinstance(peer_id, str) else None,
            "state": "unknown",
            "run": None,
            "attempt": None,
            "gap": f"{REHEARSAL_GAP}:unknown",
        }
    read = observe_release_rehearsal(root, str(peer["git_remote"]), str(peer["provider"]), head)
    # The member is the reader's answer under the peer's name: an unknown rehearsal keeps its
    # reason and the step a person can take, as an unknown peer does.
    member = {"peer": peer_id} | {
        key: value for key, value in read.items() if key not in {"provider", "head"}
    }
    if read["state"] != "passed":
        member["gap"] = f"{REHEARSAL_GAP}:{read['state']}"
    return member


def refuse_unproven_rehearsal(result: EthosResult, observed: Mapping[str, object]) -> EthosResult:
    """Refuse a non-passing rehearsal only while the rule is armed; listed, it reports."""
    member = observed.get("rehearsal")
    if not isinstance(member, Mapping) or member.get("state") == "passed":
        return result
    if not load_repository_paradigm().armed(REHEARSAL_OBLIGATION):
        return result
    return result.replace(
        verdict="block",
        required_gaps=(*result.required_gaps, str(member.get("gap") or "")),
        next_action=repair_for(REHEARSAL_GAP),
    )
