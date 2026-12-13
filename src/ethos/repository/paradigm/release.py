"""Release binding conformance: the `[release]` table declares only what its readers consult.

The branch role reader consults `[release]` for its mirror, and the release owner for
`upgrade_from`, the releases that a release upgrades from. The rehearsal reader consults
`[release.rehearsal]` for the CI peer that runs release rehearsals; the peer must be a declared
publication peer with the `ci_cd` capability. The license reader consults `license` when no root
manifest declares the license. The version comes from `VERSION` and the tag rule
from `[protected_refs] tags`. Every other key of `[release]` is a declaration that no reader
consults, whether or not the binding protects release tags. A record of predecessors that its
reader refuses is reported under the same obligation, as the key was before it had a reader.

The `[publication]` table names each peer's remote after the peer and holds no retired field.
"""

from typing import TYPE_CHECKING

from ethos.contracts.branch.roles import RELEASE_KEYS
from ethos.contracts.branch.roles import RELEASE_REHEARSAL_KEY
from ethos.contracts.branch.roles import RELEASE_UPGRADE_FROM_KEY
from ethos.normalization.coercion import string_sequence
from ethos.repository.paradigm.gap import ParadigmGap
from ethos.repository.release.predecessors import recorded
from ethos.repository.release.publication import RETIRED_PEER_FIELDS
from ethos.repository.release.publication import RETIRED_PUBLICATION_FIELDS

if TYPE_CHECKING:
    from collections.abc import Iterator
    from collections.abc import Mapping

    from ethos.contracts.paradigm.declaration import RepositoryParadigm


def _ci_peer_ids(declared: Mapping[str, object]) -> frozenset[str]:
    """Return the ids of publication peers whose capabilities declare `ci_cd`."""
    publication = declared.get("publication")
    if not isinstance(publication, dict):
        return frozenset()
    peers = publication.get("peers")
    if not isinstance(peers, list):
        return frozenset()
    return frozenset(
        str(peer["id"])
        for peer in peers
        if isinstance(peer, dict)
        and isinstance(peer.get("id"), str)
        and "ci_cd" in string_sequence(peer.get("capabilities"))
    )


def _rehearsal_gaps(
    carrier: str, rehearsal: object, ci_peer_ids: frozenset[str]
) -> Iterator[ParadigmGap]:
    """Report gaps for `[release.rehearsal]`: must be a table with a ci_cd-capable peer."""
    if not isinstance(rehearsal, dict):
        yield ParadigmGap(
            "release-binding",
            f"{carrier}:release.{RELEASE_REHEARSAL_KEY}",
            f"replace rehearsal with a table: [release.{RELEASE_REHEARSAL_KEY}]",
        )
        return
    unread = sorted(key for key in rehearsal if key != "peer")
    if unread:
        yield ParadigmGap(
            "release-binding",
            f"{carrier}:release.{RELEASE_REHEARSAL_KEY}",
            f"remove {', '.join(unread)}; [release.{RELEASE_REHEARSAL_KEY}] reads only peer",
        )
        return
    peer = rehearsal.get("peer")
    if not isinstance(peer, str):
        yield ParadigmGap(
            "release-binding",
            f"{carrier}:release.{RELEASE_REHEARSAL_KEY}",
            f'add peer = "<peer-id>" to [release.{RELEASE_REHEARSAL_KEY}]',
        )
        return
    if peer not in ci_peer_ids:
        yield ParadigmGap(
            "release-binding",
            f"{carrier}:release.{RELEASE_REHEARSAL_KEY}",
            f'set peer to a publication peer that declares ci_cd; "{peer}" does not',
        )


def release_binding_gaps(
    paradigm: RepositoryParadigm, declared: Mapping[str, object]
) -> Iterator[ParadigmGap]:
    """Report every `[release]` key that no reader consults, and a record its reader refuses."""
    release = declared.get("release")
    if not isinstance(release, dict):
        return  # The branch role reader refuses a `[release]` that is not a table.
    carrier = paradigm.binding.path("release")
    for key in release:
        if key not in RELEASE_KEYS:
            repair = f"remove {key}; no reader consults it"
            yield ParadigmGap("release-binding", f"{carrier}:release.{key}", repair)
    if RELEASE_REHEARSAL_KEY in release:
        yield from _rehearsal_gaps(carrier, release[RELEASE_REHEARSAL_KEY], _ci_peer_ids(declared))
    try:
        recorded(declared)
    except ValueError:
        repair = (
            f"record each release under [release.{RELEASE_UPGRADE_FROM_KEY}] as "
            '"<version>" = "<class>", with the class that ethos lane upgrade-from --json names'
        )
        key = f"{carrier}:release.{RELEASE_UPGRADE_FROM_KEY}"
        yield ParadigmGap("release-binding", key, repair)


def peer_remote_gaps(
    paradigm: RepositoryParadigm, declared: Mapping[str, object]
) -> Iterator[ParadigmGap]:
    """Name each peer's remote after the peer; only a sole peer may keep its clone's name."""
    publication = declared.get("publication", {})
    peers = publication.get("peers", []) if isinstance(publication, dict) else []
    named = [
        peer
        for peer in (peers if isinstance(peers, list) else ())
        if isinstance(peer, dict) and isinstance(peer.get("id"), str)
    ]
    for peer in named:
        identity, remote = peer["id"], peer.get("git_remote")
        if remote != identity and (len(named) > 1 or remote != paradigm.release.clone_remote):
            yield ParadigmGap(
                "peer-remote",
                f"{paradigm.binding.path('release')}:publication.peers.{identity}",
                f'set git_remote = "{identity}" and run git remote rename {remote} {identity}',
            )


def publication_declaration_gaps(
    paradigm: RepositoryParadigm, declared: Mapping[str, object]
) -> Iterator[ParadigmGap]:
    """Name each retired publication field by its carrier; a gap never repeats a value."""
    publication = declared.get("publication", {})
    if not isinstance(publication, dict):
        return
    carrier = paradigm.binding.path("release")
    for field in RETIRED_PUBLICATION_FIELDS:
        if field in publication:
            yield ParadigmGap(
                "publication-declaration",
                f"{carrier}:publication.{field}",
                f"remove {field} with ethos lane repair-paradigm --apply; "
                "publish admits the proof Attestation instead",
            )
    peers = publication.get("peers", [])
    for peer in peers if isinstance(peers, list) else ():
        identity = peer.get("id", peer.get("provider")) if isinstance(peer, dict) else None
        for field in RETIRED_PEER_FIELDS if isinstance(identity, str) else ():
            if field in peer:
                yield ParadigmGap(
                    "publication-declaration",
                    f"{carrier}:publication.peers.{identity}.{field}",
                    f"remove {field} with ethos lane repair-paradigm --apply; review "
                    "observation reads the peer's web repository from local Git metadata",
                )
